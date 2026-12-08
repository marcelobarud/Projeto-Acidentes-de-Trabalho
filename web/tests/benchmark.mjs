// Medição exploratória da interface em uso, com processos e portas próprios.
import { spawn, execFile } from 'node:child_process';
import { once } from 'node:events';
import { join, resolve } from 'node:path';
import { promisify } from 'node:util';
import { chromium } from 'playwright-core';

const exec = promisify(execFile);
const python = resolve('.venv/Scripts/python.exe');
const edge = process.env.CAT_EDGE_PATH ?? join(
  process.env['ProgramFiles(x86)'] || 'C:/Program Files (x86)',
  'Microsoft/Edge/Application/msedge.exe',
);
const rounded = number => Math.round(number);
const ready = page => page.waitForFunction(() => document.querySelector('.cat-content[aria-busy="false"]') !== null);

async function startServer() {
  const before = performance.now();
  const processHandle = spawn(python, ['-m', 'backend.main', '--port', '0'], { windowsHide: true });
  try {
    const startup = await new Promise((resolveStartup, reject) => {
      let logs = '';
      const timer = setTimeout(() => reject(new Error('Tempo de inicialização excedido.')), 15000);
      processHandle.once('error', reject);
      processHandle.once('exit', () => { clearTimeout(timer); reject(new Error(logs)); });
      processHandle.stderr.on('data', buffer => {
        logs += buffer.toString();
        const port = logs.match(/running on http:\/\/127\.0\.0\.1:(\d+)/);
        const pid = logs.match(/Started server process \[(\d+)\]/);
        if (port && pid) {
          clearTimeout(timer);
          resolveStartup({ base: `http://127.0.0.1:${port[1]}`, pid: Number(pid[1]), ms: rounded(performance.now() - before) });
        }
      });
      processHandle.stdout.resume();
    });
    return { ...startup, processHandle };
  } catch (error) {
    processHandle.kill();
    throw error;
  }
}

async function memory(session, serverPid) {
  const { processInfo } = await session.send('SystemInfo.getProcessInfo');
  const pids = processInfo.map(process => process.id);
  // O navegador pode encerrar um processo auxiliar entre a lista CDP e a amostra.
  const script = `Get-Process -Id ${[serverPid, ...pids].join(',')} -ErrorAction SilentlyContinue | Select-Object Id,WorkingSet64,PeakWorkingSet64 | ConvertTo-Json -Compress; exit 0`;
  const { stdout } = await exec('powershell.exe', ['-NoProfile', '-Command', script], { windowsHide: true });
  const processes = [JSON.parse(stdout)].flat();
  const backend = processes.find(process => process.Id === serverPid);
  const mib = bytes => Math.round(bytes / (1024 * 1024) * 10) / 10;
  return {
    backendWorkingMiB: mib(backend.WorkingSet64),
    backendPeakMiB: mib(backend.PeakWorkingSet64),
    edgeWorkingMiB: mib(processes.filter(process => process.Id !== serverPid)
      .reduce((sum, process) => sum + process.WorkingSet64, 0)),
  };
}

const browserStart = performance.now();
const browser = await chromium.launch({ executablePath: edge, headless: true });
const edgeStartupMs = rounded(performance.now() - browserStart);
const session = await browser.newBrowserCDPSession();
const startups = [];
const interactions = [];
try {
  for (let index = 0; index < 3; index++) {
    const server = await startServer();
    try {
      const page = await browser.newPage({ viewport: { width: 1366, height: 850 }, reducedMotion: 'reduce' });
      try {
        const response = page.waitForResponse('**/api/premium');
        const started = performance.now();
        await page.goto(server.base);
        await ready(page);
        startups.push({
          serverMs: server.ms,
          navigationMs: rounded(performance.now() - started),
          firstQueryMs: rounded((await (await response).json()).query_ms),
          ...await memory(session, server.pid),
        });
        if (index !== 0) continue;
        const hands = page.getByRole('button', { name: /^Mãos nas duas vistas/ });
        for (let action = 0; action < 10; action++) {
          const pending = page.waitForResponse('**/api/premium');
          await page.evaluate(() => {
            const result = document.querySelector('.cat-content');
            window.catFilterDuration = new Promise(resolve => {
              document.addEventListener('keydown', () => {
                const start = performance.now();
                const observer = new MutationObserver(() => {
                  if (result.getAttribute('aria-busy') !== 'false') return;
                  observer.disconnect();
                  // Dois frames incluem o desenho seguinte à troca dos resultados.
                  requestAnimationFrame(() => requestAnimationFrame(() => resolve(performance.now() - start)));
                });
                observer.observe(result, { attributes: true, attributeFilter: ['aria-busy'] });
              }, { capture: true, once: true });
            });
          });
          await hands.press('Enter');
          const viewMs = await page.evaluate(() => window.catFilterDuration);
          interactions.push({ action: action % 2 ? 'limpar' : 'Mãos',
            viewMs: rounded(viewMs), queryMs: rounded((await (await pending).json()).query_ms) });
        }
        startups[0].afterFilters = await memory(session, server.pid);
      } finally {
        await page.close();
      }
    } finally {
      const exited = once(server.processHandle, 'exit');
      // O redirecionador da venv no Windows pode iniciar o servidor em outro PID.
      process.kill(server.pid);
      await exited;
    }
  }
} finally {
  await browser.close();
}
console.log(JSON.stringify({ edgeStartupMs, startups, interactions }, null, 2));
