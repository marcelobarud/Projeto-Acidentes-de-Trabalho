import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
import { join } from 'node:path';
import { chromium } from 'playwright-core';

const executablePath = process.env.CAT_EDGE_PATH ?? join(
  process.env['ProgramFiles(x86)'] || 'C:/Program Files (x86)',
  'Microsoft/Edge/Application/msedge.exe',
);
const port = Number(process.env.CAT_WEB_PORT || 8766);
const base = `http://127.0.0.1:${port}`;
const browser = await chromium.launch({ executablePath, headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
  page.setDefaultTimeout(10000);
  const errors = [];
  const requests = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => requests.push(request.url()));
  const ready = () => page.locator('.cat-content[aria-busy="false"]').waitFor();
  const total = async expected => {
    await ready();
    assert.equal(await page.getByTestId('premium-total').textContent(), expected);
  };
  const nav = page.getByRole('navigation', { name: 'Páginas do dashboard' });
  const follow = name => nav.getByRole('link', { name, exact: true }).click();
  const open = name => page.locator('.cat-filters .cat-filter')
    .filter({ has: page.locator('summary > span:first-child').filter({ hasText: new RegExp(`^${name}$`) }) })
    .locator('summary').click();
  const hands = page.getByRole('button', { name: /^Mãos nas duas vistas/ });
  const clear = () => page.getByRole('button', { name: 'Limpar todos', exact: true }).click();

  assert.equal((await page.request.get(`${base}/lab/`)).status(), 404);
  const redirect = await page.request.get(`${base}/premium/?pagina=metodologia`, { maxRedirects: 0 });
  assert.equal(redirect.status(), 307);
  assert.equal(redirect.headers().location, '/?pagina=metodologia');
  assert.equal((await page.goto(base)).status(), 200);
  await total('624.843');
  assert.equal(await page.title(), 'CAT 2026 · Acidentes de trabalho');
  assert.equal(await page.locator('.page-geral > section').count(), 6);
  assert.equal(await page.getByRole('link', { name: 'Propostas' }).count(), 0);
  await hands.press('Enter');
  await total('174.698');
  await open('Tipo de acidente');
  const disease = page.getByRole('checkbox', { name: 'Doença', exact: true });
  await disease.check();
  await total('589');
  await disease.press('Escape');

  await follow('Metodologia');
  const fixed = page.locator('#composicao .method-flow');
  assert.deepEqual(await fixed.locator('strong').allTextContents(),
    ['830.893', '−206.041', '624.852', '−9', '624.843']);
  assert.equal(await page.locator('.method-pipeline li').count(), 9);
  assert.equal(await page.locator('.method-quality dt').count(), 4);
  assert.equal(await page.locator('.cat-filters, .cat-tags').count(), 0);
  const methodologyText = await page.locator('.method-layout').textContent();
  await mkdir('.local', { recursive: true });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: '.local/metodologia-cat-2026.png', fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
  await page.screenshot({ path: '.local/metodologia-cat-2026-mobile.png', fullPage: true });
  await page.setViewportSize({ width: 1440, height: 900 });
  await follow('Observatório');
  await total('589');
  await clear();
  await total('624.843');
  await page.getByLabel('Selecionar UF').selectOption('SP');
  await total('210.843');
  await clear();
  await total('624.843');
  await follow('Análises');
  await total('624.843');
  const activity = page.locator('#atividades');
  await activity.getByRole('button', { name: /Atividades de atendimento hospitalar/ }).click();
  await total('56.402');
  await clear();
  await total('624.843');
  await activity.getByRole('button', { name: 'CBO', exact: true }).click();
  await activity.getByRole('button', { name: /Técnico de enfermagem/ }).click();
  await total('39.898');
  await clear();
  await total('624.843');

  await follow('Visão geral');
  await open('Período');
  await page.getByRole('checkbox', { name: 'Janeiro', exact: true }).check();
  await total('69.676');
  await page.getByRole('checkbox', { name: 'Janeiro', exact: true }).press('Escape');
  await open('CNAE');
  await page.getByRole('searchbox', { name: 'Buscar CNAE' }).fill('0011');
  const noMatch = page.getByRole('checkbox', { name: '0011 · Sem correspondência' });
  await noMatch.check();
  await total('—');
  assert.match(await page.getByRole('status').textContent(), /Sem registros/);
  await noMatch.press('Escape');
  await clear();
  await total('624.843');

  await page.evaluate(() => {
    const fetchOriginal = window.fetch.bind(window);
    window.fetch = (input, init) => input === '/api/premium' && JSON.parse(init.body).types.includes('Doença')
      ? fetchOriginal(input, { ...init, signal: undefined }) : fetchOriginal(input, init);
  });
  let allowLateResponse;
  const hold = new Promise(resolve => { allowLateResponse = resolve; });
  let delivered;
  const lateResponse = new Promise(resolve => { delivered = resolve; });
  await page.route('**/api/premium', async route => {
    if (!route.request().postDataJSON().types.includes('Doença')) {
      await route.continue();
      return;
    }
    const response = await route.fetch();
    await hold;
    await route.fulfill({ response });
    delivered();
  });
  await open('Tipo de acidente');
  await disease.check();
  assert.match(await page.getByRole('status').textContent(), /Atualizando o recorte/);
  await disease.press('Escape');
  await clear();
  await total('624.843');
  allowLateResponse();
  await lateResponse;
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  await total('624.843');
  await page.unroute('**/api/premium');

  await page.route('**/api/premium', route => route.fulfill({ status: 503 }));
  await hands.press('Enter');
  await page.getByRole('alert').waitFor();
  await page.unroute('**/api/premium');
  await page.getByRole('button', { name: 'Tentar novamente' }).click();
  await total('174.698');
  const requestsBeforeMethod = requests.length;
  await follow('Metodologia');
  assert.equal(await page.locator('.method-layout').textContent(), methodologyText);
  assert.equal(requests.length, requestsBeforeMethod);
  await page.goto(`${base}/?pagina=metodologia`);
  assert.equal(await page.locator('.method-layout').textContent(), methodologyText);
  assert.deepEqual(errors, []);
  assert(requests.every(url => url.startsWith(base + '/')));
  console.log('Rota principal, redirecionamento, quatro páginas, filtros, reconciliação e Metodologia independente conferidos.');
} finally {
  await browser.close();
}
