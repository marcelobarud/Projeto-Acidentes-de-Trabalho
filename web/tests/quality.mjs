import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
import { join, sep } from 'node:path';
import { chromium } from 'playwright-core';

const programFiles = process.env['ProgramFiles(x86)']
  || (process.env.SystemDrive && join(process.env.SystemDrive + sep, 'Program Files (x86)'))
  || process.env.ProgramFiles;
const edge = process.env.CAT_EDGE_PATH
  ?? (programFiles && join(programFiles, 'Microsoft/Edge/Application/msedge.exe'));
const base = `http://127.0.0.1:${process.env.CAT_WEB_PORT || 8766}`;
const folder = '.local/fase-6-3';
const browser = await chromium.launch({ executablePath: edge, channel: edge ? undefined : 'msedge', headless: true });
try {
  const page = await browser.newPage({ reducedMotion: 'reduce' });
  page.setDefaultTimeout(10000);
  const nav = page.getByRole('navigation', { name: 'Páginas do dashboard' });
  const ready = () => page.locator('.cat-content[aria-busy="false"]').waitFor();
  const total = () => page.getByTestId('premium-total').textContent();
  const treemapRequests = [];
  page.on('request', request => {
    if (new URL(request.url()).pathname.startsWith('/assets/treemap-')) treemapRequests.push(request.url());
  });
  const open = name => page.locator('.cat-filter summary')
    .filter({ has: page.getByText(name, { exact: true }) }).click();
  await mkdir(folder, { recursive: true });
  await page.goto(base);
  await ready();
  await page.evaluate(() => document.fonts.ready);
  for (const [width, height] of [[390, 844], [1366, 768], [1440, 900], [1920, 1080], [2560, 1440]]) {
    await page.setViewportSize({ width, height });
    for (const [name, slug] of [['Visão geral', 'geral'], ['Observatório', 'observatorio'],
      ['Análises', 'analises'], ['Metodologia', 'metodologia']]) {
      await nav.getByRole('link', { name, exact: true }).click();
      if (slug !== 'metodologia') await ready();
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      const dimensions = await page.evaluate(() => ({
        width: document.documentElement.scrollWidth,
        overflow: [...document.querySelectorAll('.cat-card, .cat-kpi, .cat-navigation')]
          .filter(el => el.scrollWidth > el.clientWidth + 2)
          .map(el => el.id || el.className),
        animation: getComputedStyle(document.querySelector('.cat-enter') ?? document.body).animationName,
      }));
      assert.equal(dimensions.width, width, `${name} a ${width} px`);
      assert.deepEqual(dimensions.overflow, [], `${name} a ${width} px`);
      assert.equal(dimensions.animation, 'none');
      await page.screenshot({ path: `${folder}/${width}-${slug}.png`, fullPage: true });
    }
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(base);
  await ready();
  await page.keyboard.press('Tab');
  assert.equal(await page.locator('.skip').evaluate(el => document.activeElement === el), true);
  await page.keyboard.press('Enter');
  assert.equal(await page.evaluate(() => document.activeElement.id), 'inicio');
  for (const [name, description, code, expected] of [
    ['CNAE', 'atendimento hospitalar', '8610', '56.402'],
    ['CBO', 'tecnico de enfermagem', '322205', '39.898'],
  ]) {
    await open(name);
    const search = page.getByRole('searchbox', { name: `Buscar ${name}` });
    await search.fill(description);
    const option = page.getByRole('checkbox', { name: new RegExp(description.replace('tecnico', 'técnico'), 'i') }).first();
    const label = await option.locator('..').getAttribute('title');
    await search.fill(code);
    assert.equal(await option.locator('..').getAttribute('title'), label);
    await option.check();
    await ready();
    assert.equal(await total(), expected);
    await option.press('Escape');
    assert.equal(await page.locator('.cat-filter summary:focus').count(), 1);
    await page.getByRole('button', { name: 'Limpar todos' }).click();
    await ready();
  }
  await nav.getByRole('link', { name: 'Análises', exact: true }).click();
  const activity = page.locator('#atividades');
  assert.equal(treemapRequests.length, 0);
  await activity.getByRole('button', { name: 'Treemap' }).press('Enter');
  await activity.locator('.cat-echart svg').waitFor();
  assert.equal(treemapRequests.length, 1);
  await activity.getByText('Ver valores e selecionar categorias').press('Enter');
  assert.match(await activity.locator('details[open] .rank-name[title]').first().getAttribute('title'), /hospitalar/i);
  await activity.getByRole('button', { name: 'CBO', exact: true }).press('Enter');
  await activity.locator('.cat-echart svg').waitFor();
  await page.locator('#anatomia').getByRole('button', { name: 'Regiões', exact: true }).press('Enter');
  await nav.getByRole('link', { name: 'Observatório', exact: true }).click();
  const geography = page.locator('#geografia');
  await geography.getByRole('button', { name: /^São Paulo ·/ }).focus();
  assert.match(await geography.locator('.small-inspector').textContent(), /210\.843.*33,7%/);
  await geography.getByRole('button', { name: 'Ranking', exact: true }).press('Enter');
  await geography.getByRole('button', { name: 'Filtrar São Paulo' }).press('Enter');
  await ready();
  assert.equal(await total(), '210.843');
  await page.getByRole('button', { name: 'Acumulado', exact: true }).press('Enter');
  await page.locator('#evolucao .cat-echart svg').waitFor();
  console.log('Quatro páginas em cinco resoluções, teclado, busca, tooltip, alternâncias e movimento reduzido conferidos.');
} finally {
  await browser.close();
}
