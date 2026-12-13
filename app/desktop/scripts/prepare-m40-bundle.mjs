/**
 * M40 desktop build preflight. Unlike the upstream prepare-harness-bundle.mjs, this build intentionally skips the
 * DeepSeek Harness (agent sessions are not part of the M40 desktop offer); the chat/code UI and the sm_52 engine are.
 * It only verifies the pieces this installer must carry before Tauri stages resources into the NSIS bundle:
 *   - resources/node/node.exe        the private Node runtime the App Host runs on
 *   - resources/control/             Strata Control (bundled Python), staged by stage-control.py
 *   - resources/host UI (../host/dist) is built by `npm run build` before `tauri build`
 *   - resources/engine-bundle/<pkg>  the sm_52 engine component (schema 2 manifest), installed on first start
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const res = fileURLToPath(new URL('../src-tauri/resources/', import.meta.url));
const fail = m => { console.error(`prepare-m40: ${m}`); process.exit(1); };

if (!existsSync(join(res, 'node', 'node.exe'))) fail('resources/node/node.exe is missing (run fetch-node.ps1)');
if (!existsSync(join(res, 'control', 'strata.py'))) fail('resources/control is missing (run stage-control.py)');
if (!existsSync(join(res, 'control', 'BUNDLE.json'))) fail('resources/control/BUNDLE.json is missing');

const eb = join(res, 'engine-bundle');
let pkg = null;
try {
  for (const name of readdirSync(eb, { withFileTypes: true })) {
    if (!name.isDirectory() || name.name.startsWith('.')) continue;
    const mf = join(eb, name.name, 'engine-component.json');
    if (!existsSync(mf)) continue;
    const m = JSON.parse(readFileSync(mf, 'utf8'));
    if (m.id === 'strata-engine' && (m.archs || []).includes('sm_52')) { pkg = { name: name.name, m }; break; }
  }
} catch { /* handled below */ }
if (!pkg) fail('no sm_52 engine component in resources/engine-bundle (run package_engine.py --arch sm_52)');
if (!existsSync(join(eb, pkg.name, pkg.m.entrypoint || 'strata.exe'))) fail(`engine entrypoint missing in ${pkg.name}`);

// Qwen4-35B-A3B runs on the q4_lite shape engine; Swift / Flash-Next models run on the main one. Both must ship.
const shapeDir = join(eb, 'shapes', 'q4_lite');
let shapePkg = null;
try {
  for (const name of readdirSync(shapeDir, { withFileTypes: true })) {
    if (!name.isDirectory() || name.name.startsWith('.')) continue;
    const mf = join(shapeDir, name.name, 'engine-component.json');
    if (!existsSync(mf)) continue;
    const m = JSON.parse(readFileSync(mf, 'utf8'));
    if (m.id === 'strata-q4-lite' && m.shape === 'q4_lite' && (m.archs || []).includes('sm_52')) { shapePkg = { name: name.name, m }; break; }
  }
} catch { /* handled below */ }
if (!shapePkg) fail('no q4_lite shape engine in resources/engine-bundle/shapes/q4_lite (Qwen4 needs it)');
if (!existsSync(join(shapeDir, shapePkg.name, shapePkg.m.entrypoint || 'strata.exe'))) fail(`q4_lite engine entrypoint missing in ${shapePkg.name}`);

console.log(`prepare-m40: OK — node, control, sm_52 engine ${pkg.name}, q4_lite shape engine ${shapePkg.name} staged`);
