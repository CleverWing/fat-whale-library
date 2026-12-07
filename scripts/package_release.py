"""Build the public DSH plugin ZIP and npm-compatible TGZ using only explicit distribution files."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import tarfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

FILES = (
    "LICENSE",
    "README.md",
    "cordis.patch.yml",
    "icon.png",
    "identity.mjs",
    "index.js",
    "locale/en.json",
    "locale/zh.json",
    "package.json",
    "status.mjs",
)


def _build_zip(target: Path, files: list[tuple[str, bytes]]) -> str:
    with ZipFile(target, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in files:
            entry = ZipInfo(f"dafeiyu-dsh/{name}", date_time=(2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (0o100755 if name == "status.mjs" else 0o100644) << 16
            entry.compress_type = ZIP_DEFLATED
            archive.writestr(entry, content, compresslevel=9)
    return hashlib.sha256(target.read_bytes()).hexdigest()


def _build_tgz(target: Path, files: list[tuple[str, bytes]]) -> str:
    tar_buf = io.BytesIO()
    with tarfile.open(fileobj=tar_buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name, content in files:
            info = tarfile.TarInfo(name=f"package/{name}")
            info.size = len(content)
            info.mtime = 1767225600  # 2026-01-01T00:00:00Z
            info.mode = 0o755 if name == "status.mjs" else 0o644
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            tf.addfile(info, io.BytesIO(content))
    with target.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as gz:
            gz.write(tar_buf.getvalue())
    return hashlib.sha256(target.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / "dsh"
    manifest = json.loads((source / "package.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    pkg_name = manifest["name"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?", version):
        raise ValueError("Invalid package version")
    if manifest.get("scripts"):
        raise ValueError("This distribution must not require installation scripts")
    if manifest.get("private") is True:
        raise ValueError("Public DSH plugin bundle must not set private: true")
    icon_path = source / "icon.png"
    if not icon_path.is_file() or icon_path.stat().st_size > 256 * 1024:
        raise ValueError("icon.png must exist and stay within 256 KiB")

    files = [(name, (source / name).read_bytes()) for name in FILES]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    zip_target = args.output_dir / f"dafeiyu-dsh-{version}.zip"
    tgz_target = args.output_dir / f"{pkg_name}-{version}.tgz"
    sums_target = args.output_dir / "SHA256SUMS"
    if zip_target.exists() or tgz_target.exists() or sums_target.exists():
        raise FileExistsError("Use a fresh output directory to preserve prior release evidence")

    zip_sha = _build_zip(zip_target, files)
    tgz_sha = _build_tgz(tgz_target, files)
    sums_target.write_text(
        f"{zip_sha}  {zip_target.name}\n{tgz_sha}  {tgz_target.name}\n",
        encoding="ascii",
    )
    print(
        json.dumps(
            {
                "zip": {"path": str(zip_target), "sha256": zip_sha, "bytes": zip_target.stat().st_size},
                "tgz": {"path": str(tgz_target), "sha256": tgz_sha, "bytes": tgz_target.stat().st_size},
                "files": list(FILES),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
