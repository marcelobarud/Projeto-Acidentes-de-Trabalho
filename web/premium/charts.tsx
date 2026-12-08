import { lazy, Suspense, useEffect, useId, useRef, useState, type CSSProperties } from 'react';
import { init, use } from 'echarts/core';
import { BarChart } from 'echarts/charts';
import { GridComponent, TooltipComponent } from 'echarts/components';
import { SVGRenderer } from 'echarts/renderers';
import type { EChartsCoreOption } from 'echarts/core';
import { countText, shareText, type AnatomyRow } from '../src/api';
import contours from '../src/contornos.json';
import boundaries from '../src/limites-uf.json';
import { classificationLabel, type Facet } from './api';
import { Card, Switch } from './ui';

use([BarChart, GridComponent, TooltipComponent, SVGRenderer]);

const Treemap = lazy(async () => {
  const { TreemapChart } = await import('./treemap');
  use([TreemapChart]);
  return { default: Chart };
});

export const ufNames = Object.fromEntries(boundaries.map(({ uf, name }) => [uf, name]));
const fraction = (value: number, base: number) => shareText(base > 0 ? value / base : null);
type Pick = (key: string) => void;

function Chart({ option, height, label, select }: {
  option: EChartsCoreOption; height: number; label: string; select: (index: number, id?: string) => void;
}) {
  const element = useRef<HTMLDivElement>(null);
  const chart = useRef<ReturnType<typeof init> | null>(null);
  const selectRef = useRef(select);
  useEffect(() => { selectRef.current = select; }, [select]);
  useEffect(() => {
    if (!element.current) return;
    const instance = init(element.current, undefined, { renderer: 'svg' });
    chart.current = instance;
    const sizing = new ResizeObserver(() => instance.resize());
    sizing.observe(element.current);
    instance.on('click', 'series', event => {
      const item = event.data;
      const id = item && typeof item === 'object' && 'id' in item && typeof item.id === 'string' ? item.id : undefined;
      selectRef.current(event.dataIndex, id);
    });
    return () => { sizing.disconnect(); instance.dispose(); chart.current = null; };
  }, []);
  useEffect(() => {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const update = () => chart.current?.setOption({
      ...option, animation: !reduced.matches, animationDuration: 370, animationDurationUpdate: 370,
    });
    update();
    reduced.addEventListener('change', update);
    return () => reduced.removeEventListener('change', update);
  }, [option]);
  return <div ref={element} className="cat-echart" style={{ height }} role="img" aria-label={label} />;
}

function Ranking({ rows, selected, onPick, base, maximum = rows[0]?.total ?? 1 }: {
  rows: Facet[]; selected?: string[]; onPick?: Pick; base: number; maximum?: number;
}) {
  return <ol className="cat-ranking">{rows.map(row => {
    const parts = <>
      <span className="rank-name" title={row.label}>{row.label}</span>
      <span className="rank-pct">{fraction(row.total, base)}</span>
      <strong>{countText(row.total)}</strong>
      <span className="rank-track" aria-hidden="true"><span style={{ width: `${100 * row.total / Math.max(1, maximum)}%` }} /></span>
    </>;
    return <li key={row.key}>{onPick ?
      <button type="button" aria-pressed={selected?.includes(row.key) ?? false}
        onClick={() => onPick(row.key)}>{parts}</button> : <div>{parts}</div>}</li>;
  })}</ol>;
}

const luminosity = (value: number, max: number) => Math.sqrt(value / Math.max(1, max));

export function AnatomyCard({ rows, selected, pick, general, eligible }: {
  rows: AnatomyRow[]; selected: string[]; pick: Pick; general: number; eligible: number;
}) {
  const [mode, setMode] = useState<'body' | 'rank'>('body');
  const [focused, setFocused] = useState<string>();
  const svgId = useId();
  const largest = Math.max(1, ...rows.map(row => row.eligible));
  const availableShapes = new Set(contours.map(c => c.key));
  const lead = focused ?? selected.at(-1) ?? rows.find(r => r.eligible > 0)?.key;
  const detail = rows.find(row => row.key === lead);
  const visible = rows.filter(row => row.eligible > 0).slice(0, 5);
  const activate = (event: React.KeyboardEvent, key: string) => {
    if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); pick(key); }
  };
  return <Card id="anatomia" title="Distribuição anatômica" info="Cada grupo representa a mesma seleção nas vistas anterior e posterior. % geral usa todos os registros no contexto. % elegíveis usa apenas os registros elegíveis. Ambas as bases excluem o filtro anatômico."
    action={<Switch value={mode} options={ [['body', 'Silhueta'], ['rank', 'Regiões']] } select={setMode} name="Vista anatômica" />}>
    {mode === 'body' ? <div className="anatomy-grid cat-enter" key="body">
      <svg className="premium-body" viewBox="79 21 414 348" role="group" aria-label="Vistas anterior e posterior">
        <defs>{contours.map(({ key }) => {
          const row = rows.find(r => r.key === key);
          const intensity = luminosity(row?.eligible ?? 0, largest) * 100;
          return <linearGradient key={key} id={`${svgId}-${key}`} x1="0" x2="1" y1="0.24" y2=".72">
            <stop offset="0%" stopColor={`color-mix(in srgb,#fb7144 ${intensity}%,#e8ddd3)`} />
            <stop offset="38%" stopColor={`color-mix(in srgb,#ffb473 ${intensity}%,#fff8ec)`} />
            <stop offset="67%" stopColor={`color-mix(in srgb,#e95d28 ${intensity}%,#f2e1d0)`} />
            <stop offset="100%" stopColor={`color-mix(in srgb,#983800 ${intensity}%,#d3b69d)`} />
          </linearGradient>;
        })}</defs>
        {contours.map(({ key, label, path }) => {
          const row = rows.find(r => r.key === key);
          return <g key={key} className="cat-region" role="button" tabIndex={0}
            aria-pressed={selected.includes(key)} aria-label={`${label} nas duas vistas · ${countText(row?.eligible ?? 0)} elegíveis`}
            onClick={() => pick(key)} onKeyDown={event => activate(event, key)}
            onFocus={() => setFocused(key)} onBlur={() => setFocused(undefined)}
            onPointerEnter={() => setFocused(key)} onPointerLeave={() => setFocused(undefined)}>
            <title>{label}</title>
            {path.match(/M[^M]+/g)?.map(segment => <path key={segment} d={segment} fill={`url(#${svgId}-${key})`} />)}
          </g>;
        })}
        <text x="161" y="363">Anterior</text><text x="413" y="363">Posterior</text>
      </svg>
      <div className="mini-anatomy">
        <h3>Principais regiões</h3>
        <div className="mini-ranking">{visible.map(row => <button type="button" key={row.key}
          aria-pressed={selected.includes(row.key)} onClick={() => pick(row.key)}>
          <i /><span>{row.label}</span><strong>{fraction(row.eligible, eligible)}</strong>
        </button>)}</div>
        <small>Participação entre elegíveis</small>
      </div>
    </div> : <div className="cat-enter regions-table" key="rank">
      <Ranking rows={rows.slice(0, 10)} selected={selected} onPick={pick} base={general} />
      <p className="cat-note">A lista inclui grupos fora da figura. A participação nesta vista usa a base geral.</p>
    </div>}
    <div className="small-inspector" aria-live="polite">
      {detail ? <><b>{detail.label}</b><span>{countText(detail.total)} registros · {shareText(detail.overall_share)} geral · {shareText(detail.eligible_share)} elegíveis</span></>
        : <><b>{lead && availableShapes.has(lead) ? contours.find(item => item.key === lead)?.label : 'Regiões'}</b><span>Sem valores no recorte.</span></>}
    </div>
  </Card>;
}

export function GeographyCard({ rows, base, selected, pick, expanded = false }: {
  rows: Facet[]; base: number; selected: string[]; pick: Pick; expanded?: boolean;
}) {
  const [mode, setMode] = useState<'map' | 'rank'>('map');
  const [focused, setFocused] = useState<string>();
  const counts = new Map(rows.map(row => [row.key, row]));
  const known = rows.filter(row => row.key in ufNames);
  const unknown = rows.filter(row => !(row.key in ufNames));
  const max = known[0]?.total ?? 1;
  const current = focused ?? selected.at(-1) ?? known[0]?.key;
  const place = current ? counts.get(current) : undefined;
  return <Card id="geografia" title="Empregadores por UF" info="UF cadastral do empregador. A participação usa todos os registros do contexto sem seleção de UF, inclusive ausências."
    extra={expanded ? 'cat-geography expanded' : 'cat-geography'}
    action={<Switch value={mode} options={ [['map', 'Mapa'], ['rank', 'Ranking']] } select={setMode} name="Vista geográfica" />}>
    <div key={mode} className={`geo-grid cat-enter ${mode === 'rank' ? 'geo-only-list' : ''}`}>
      {mode === 'map' && <svg viewBox="0 0 525 470" className="premium-map" role="group" aria-label="Mapa cadastral dos empregadores">
        {boundaries.map(({ uf, name, path }) => {
          const value = counts.get(uf)?.total ?? 0;
          return <path key={uf} d={path} tabIndex={0} role="button" aria-pressed={selected.includes(uf)}
            aria-label={`${name} · ${countText(value)} registros`} fillRule="evenodd" className="cat-uf"
            fill={value ? `color-mix(in srgb,#d8460a ${luminosity(value, max) * 100}%,#fff1dd)` : '#e6dfd8'}
            onPointerEnter={() => setFocused(uf)} onPointerLeave={() => setFocused(undefined)}
            onFocus={() => setFocused(uf)} onBlur={() => setFocused(undefined)} onClick={() => pick(uf)}
            onKeyDown={event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); pick(uf); } }}>
            <title>{name} · {countText(value)} registros</title>
          </path>;
        })}
      </svg>}
      <div className="geo-list">
        <h3>{mode === 'map' ? 'Top 5 UFs' : 'UFs no recorte'}</h3>
        {known.length ? <div className="geo-rows">{(mode === 'map' ? known.slice(0, 5) : known).map(row =>
          <button type="button" key={row.key} aria-label={`Filtrar ${row.label}`} aria-pressed={selected.includes(row.key)}
            onFocus={() => setFocused(row.key)} onBlur={() => setFocused(undefined)}
            onPointerEnter={() => setFocused(row.key)} onPointerLeave={() => setFocused(undefined)} onClick={() => pick(row.key)}>
            <i style={{ background: `color-mix(in srgb,#d8460a ${luminosity(row.total, max) * 100}%,#ffe1bd)` }} />
            <b>{mode === 'map' ? row.key : row.label}</b><span>{countText(row.total)}</span><strong>{fraction(row.total, base)}</strong>
          </button>)}</div> : <p className="cat-note">Sem UFs identificadas.</p>}
        {expanded && <label className="geo-select">Selecionar UF
          <select value={selected.at(-1) ?? ''} onChange={event => pick(event.target.value)}>
            <option value="" disabled>Escolha no mapa ou na lista</option>
            {[...boundaries].sort((a,b) => a.name.localeCompare(b.name,'pt-BR')).map(row => <option key={row.uf} value={row.uf}>{row.name}</option>)}
          </select></label>}
      </div>
    </div>
    <div className="small-inspector" aria-live="polite"><b>{place?.label ?? (current ? ufNames[current] : 'Geografia cadastral')}</b>
      <span>{place ? `${countText(place.total)} registros · ${fraction(place.total, base)} do contexto` : 'Sem registros para a UF em foco.'}</span>
    </div>
    <p className="cat-note geo-source">{unknown.length ? unknown.map(row =>
      <button type="button" key={row.key} onClick={() => pick(row.key)} aria-pressed={selected.includes(row.key)}>
        {countText(row.total)} · {row.label}
      </button>) : 'Sem ausências geográficas neste recorte.'}<span>Malha IBGE 2025</span></p>
  </Card>;
}

export function ActivityCard({ cnae, cbo, selectedCnae, selectedCbo, selectCnae, selectCbo, cnaeBase, cboBase }: {
  cnae: Facet[]; cbo: Facet[]; selectedCnae: string[]; selectedCbo: string[];
  selectCnae: Pick; selectCbo: Pick; cnaeBase: number; cboBase: number;
}) {
  const [dimension, setDimension] = useState<'cnae' | 'cbo'>('cnae');
  const [mode, setMode] = useState<'list' | 'mosaic'>('list');
  const isCnae = dimension === 'cnae';
  const base = isCnae ? cnaeBase : cboBase;
  const selected = isCnae ? selectedCnae : selectedCbo;
  const pick = isCnae ? selectCnae : selectCbo;
  const rows = (isCnae ? cnae : cbo).filter((row, index) => index < 5 || selected.includes(row.key)).map(classificationLabel);
  const configuration = {
    tooltip: {
      trigger: 'item', renderMode: 'richText', confine: true, textStyle: { width: 220, overflow: 'break' },
      formatter: ({ name, value }: { name: string; value: number }) => `${name}\n${countText(value)} registros`,
    },
    series: [{ type: 'treemap', roam: false, nodeClick: false, breadcrumb: { show: false },
      left: 0, right: 0, top: 0, bottom: 0, itemStyle: { gapWidth: 3, borderRadius: 7, borderColor: '#fff' },
      label: { show: true, color: '#fff', overflow: 'truncate', formatter: '{b}' },
      color: ['#a84200','#b64b1d','#a74616','#884422','#9b420e'],
      data: rows.map(row => ({ id: row.key, name: row.label, value: row.total,
        itemStyle: selected.includes(row.key) ? { borderWidth: 3, borderColor: '#211c19' } : {} })),
    }],
  };
  return <Card id="atividades" title={isCnae ? 'Atividades econômicas' : 'Ocupações'} info="Os rankings usam os códigos da publicação e descrições oficiais quando disponíveis. A seleção no ranking atualiza as outras análises, mantendo disponíveis as categorias do próprio ranking."
    action={<Switch value={mode} options={ [['list', 'Top 5'], ['mosaic', 'Treemap']] } select={setMode} name="Visual de atividades" />}>
    <div className="cat-card-subnav"><Switch value={dimension} options={ [['cnae', 'CNAE'], ['cbo', 'CBO']] } select={setDimension} name="Classificação" />
      <span className="cat-note">Registros no recorte</span></div>
    <div className="cat-enter" key={`${dimension}-${mode}`}>{!rows.length ? <p className="empty-card">Sem registros no recorte.</p>
      : mode === 'list' ? <Ranking rows={rows} selected={selected} onPick={pick} base={base} />
      : <><Suspense fallback={<p className="empty-card" role="status">Carregando treemap…</p>}>
          <Treemap option={configuration} height={187} label="Treemap com áreas proporcionais às contagens"
            select={(_, id) => { if (id && rows.some(row => row.key === id)) pick(id); }} />
        </Suspense>
        <details className="cat-data"><summary>Ver valores e selecionar categorias</summary>
          <Ranking rows={rows} selected={selected} onPick={pick} base={base} /></details></>}</div>
  </Card>;
}

const typeColors = { 'Típico': '#c54710', 'Trajeto': '#f68138', 'Doença': '#ffbf84' };
export function CompositionCard({ rows, selected, pick }: { rows: Facet[]; selected: string[]; pick: Pick }) {
  const total = rows.reduce((sum, row) => sum + row.total, 0);
  let start = 0;
  const items = Object.entries(typeColors).map(([key, color]) => {
    const value = rows.find(row => row.key === key)?.total ?? 0;
    const end = start + (total ? value / total * 100 : 0);
    const range = `${color} ${start}% ${end}%`;
    start = end;
    return { key, color, value, range };
  });
  return <Card id="tipos" title="Composição por tipo de acidente" info="O total no centro usa o contexto sem a seleção na própria rosca. A seleção de tipo pelos filtros superiores permanece aplicada.">
    <div className="type-grid"><div className="cat-donut" style={{ background: total ?
      `conic-gradient(${items.map(item => item.range).join(',')})` : 'var(--line)' }}>
      <div><strong key={total} className="cat-enter">{countText(total)}</strong><span>Registros de CAT</span></div>
    </div><div className="type-rows">{items.map(({ key, color, value }) =>
      <button type="button" key={key} aria-pressed={selected.includes(key)} onClick={() => pick(key)}>
        <i style={{ background: color }} /><span><b>{key}</b><small>{countText(value)}</small></span>
        <strong>{fraction(value, total)}</strong>
      </button>)}</div></div>
    <p className="cat-note">Selecione um tipo na legenda para atualizar as demais análises.</p>
  </Card>;
}

const mesesCompletos = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro'];

export function TimeCard({ rows, selected, pick }: { rows: Facet[]; selected: string[]; pick: Pick }) {
  const [mode, setMode] = useState<'monthly' | 'accumulated'>('monthly');
  const lookup = new Map(rows.map(row => [row.key, row.total]));
  let accumulated = 0;
  const data = mesesCompletos.map((_, index) => {
    const key = String(index + 1);
    const count = lookup.get(key) ?? 0;
    accumulated += count;
    return selected.length && !selected.includes(key) ? null : mode === 'monthly' ? count : accumulated;
  });
  const option = {
    textStyle: { fontFamily: 'Inter CAT, Segoe UI, sans-serif', color: '#211c19' },
    grid: { top: 25, right: 6, bottom: 28, left: 43 },
    tooltip: { trigger: 'axis', renderMode: 'richText', confine: true, valueFormatter: (value: unknown) => countText(value === null ? null : Number(value)) },
    xAxis: { type: 'category', data: mesesCompletos.map(name => name.slice(0, 3)), axisTick: { show: false }, axisLine: { lineStyle: { color: '#ded6cf' } },
      axisLabel: { interval: 0, color: '#716963', fontSize: 10 } },
    yAxis: { type: 'value', splitNumber: 4, axisLabel: { color: '#716963', fontSize: 10,
      formatter: (value: number) => value >= 1000 ? `${countText(value / 1000)} mil` : String(value) },
      splitLine: { lineStyle: { color: '#efe9e4', type: 'dashed' } } },
    series: [{ type: 'bar', barMaxWidth: 42, data, label: { show: true, position: 'top', fontSize: 9,
      color: '#211c19', formatter: (p: { value: number | null }) => p.value ? countText(p.value) : '' },
      itemStyle: { borderRadius: [7,7,2,2], color: { type:'linear', x:0,y:0,x2:0,y2:1,
        colorStops:[{ offset:0,color:'#ffb774' },{ offset:1,color:'#e85b22' }] } } }],
    media: [
      { query: { maxWidth: 385 }, option: { series: [{ label: { show: false } }] } },
      { option: { series: [{ label: { show: true } }] } },
    ],
  };
  return <Card id="evolucao" title="Evolução temporal" info="Data de ocorrência. A série cobre apenas janeiro a setembro de 2026. O acumulado soma os meses incluídos no recorte."
    action={<Switch value={mode} options={ [['monthly', 'Mensal'], ['accumulated', 'Acumulado']] } select={setMode} name="Vista temporal" />}>
    <Chart option={option} height={213} label={mode === 'monthly' ? 'Registros por mês de ocorrência' : 'Registros acumulados no recorte'}
      select={index => pick(String(index + 1))} />
    <details className="cat-data"><summary>Valores mensais e seleção por teclado</summary>
      <div className="month-buttons">{mesesCompletos.map((label, index) => <button type="button" key={label}
        aria-pressed={selected.includes(String(index + 1))} onClick={() => pick(String(index + 1))}>
        <span>{label}</span><b>{countText(data[index])}</b>
      </button>)}</div></details>
  </Card>;
}

const ages = ['0–17','18–29','30–39','40–49','50–59','60+'];
export function ProfileCard({ age, sex, base }: { age: Facet[]; sex: Facet[]; base: number }) {
  const ageRows = [...age].sort((a, b) => {
    const order = (key: string) => ages.includes(key) ? ages.indexOf(key) : ages.length;
    return order(a.key) - order(b.key);
  });
  const categories = ['Masculino', 'Feminino', 'Não Informado', 'Indeterminado'];
  return <Card id="perfil" title="Perfil demográfico" info="A base é o total de registros de CAT no recorte. Faixa etária na ocorrência e categorias ausentes ou indeterminadas seguem a publicação.">
    <div className="profile-grid">
      <div className="profile-stats" aria-label="Distribuição por sexo">{categories.map((label, index) => {
        const quantity = sex.find(row => row.key === label)?.total ?? 0;
        return <div key={label} style={{ '--sex-tone': index === 1 ? '#006b65' : '#a84200' } as CSSProperties}>
          <span>{label}</span><b>{fraction(quantity, base)}</b><small>{countText(quantity)}</small>
        </div>;
      })}</div>
      <div aria-label="Distribuição por faixa etária"><Ranking rows={ageRows} base={base} maximum={base} /></div>
    </div>
  </Card>;
}
