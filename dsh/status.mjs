#!/usr/bin/env node
// Explicit user command, never a model tool. The official provider's parser is
// pure; instantiating its service could migrate an old file and is avoided.
import { readFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { DEFAULT_SERVICE_URL, installationStatus, recordKeyFor, serviceAddress } from './identity.mjs';

async function loadParserFrom(entry) {
  try {
    const parser = (await import(pathToFileURL(entry).href)).parseCredentialsDocument;
    return typeof parser === 'function' ? parser : null;
  } catch { return null; }
}

async function officialParser() {
  try {
    const parser = (await import('@deepseek-ai/dsh-credentials-local')).parseCredentialsDocument;
    if (typeof parser === 'function') return parser;
  } catch { /* fall through to bundled Desktop runtime */ }
  // Official Desktop CLI supplies this executable to pnpm and its launcher.
  // A local linked checkout or peer-only install may not carry its own copy.
  // Reuse the parser shipped with that host; never copy or reimplement YAML.
  const executable = process.env.DSH_DESKTOP_NODE_EXECUTABLE;
  if (executable) {
    const exeDir = dirname(executable);
    const candidates = [
      // Windows Desktop layout: <install>/DeepSeek Harness.exe -> resources/app.asar/dsh/node_modules/...
      join(exeDir, 'resources', 'app.asar', 'dsh', 'node_modules', '@deepseek-ai', 'dsh-credentials-local', 'lib', 'index.js'),
      // macOS Desktop layout: <app>/Contents/MacOS/DeepSeek Harness -> ../Resources/app.asar/dsh/node_modules/...
      join(exeDir, '..', 'Resources', 'app.asar', 'dsh', 'node_modules', '@deepseek-ai', 'dsh-credentials-local', 'lib', 'index.js'),
    ];
    for (const entry of candidates) {
      const parser = await loadParserFrom(entry);
      if (parser) return parser;
    }
  }
  throw new Error('official_credential_parser_unavailable');
}

async function main() {
  const args = process.argv.slice(2);
  let target = process.env.DAFEIYU_SERVICE_URL || DEFAULT_SERVICE_URL;
  let filename = join(process.env.DSH_HOME || join(homedir(), '.dsh'), '.credentials.yaml');
  let allowLoopbackHttp = false;
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--service-url' && args[i + 1]) target = args[++i];
    else if (args[i] === '--credentials-file' && args[i + 1]) filename = args[++i];
    else if (args[i] === '--allow-loopback-http') allowLoopbackHttp = true;
    else throw new Error('invalid_arguments');
  }
  const serviceUrl = serviceAddress(target, allowLoopbackHttp);
  let text;
  try { text = await readFile(filename, 'utf8'); }
  catch (error) {
    if (error.code !== 'ENOENT') throw new Error('private_storage_unavailable');
    console.log(JSON.stringify(installationStatus(undefined, serviceUrl)));
    return;
  }
  const parseCredentialsDocument = await officialParser();
  let document;
  try { document = parseCredentialsDocument(text, filename); }
  catch { throw new Error('private_storage_invalid'); }
  console.log(JSON.stringify(installationStatus(document.records.get(recordKeyFor(serviceUrl)), serviceUrl)));
}

try { await main(); }
catch (error) {
  const allowed = new Set(['invalid_arguments', 'private_storage_unavailable', 'private_storage_invalid', 'official_credential_parser_unavailable']);
  const code = allowed.has(error.message) ? error.message : ['invalid_service_url', 'https_service_required', 'installation_record_invalid'].includes(error.code) ? error.code : 'status_unavailable';
  console.error(JSON.stringify({ success: false, error: code }));
  process.exitCode = 1;
}
