import { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { countText, shareText, type CatalogField, type Metadata } from '../src/api';
import { loadPremium, loadPremiumMetadata, type PremiumAnalysis, type PremiumFilters } from './api';
import { ActivityCard, AnatomyCard, CompositionCard, GeographyCard, ProfileCard, TimeCard, ufNames } from './charts';
import { FilterMenu, Icon, type IconName } from './ui';
import './style.css';
import { Methodology } from './methodology';

const pages = { geral: 'Visão geral', observatorio: 'Observatório', analises: 'Análises', metodologia: 'Metodologia' };
type Page = keyof typeof pages;
const pageFromUrl = (): Page => {
  const value = new URLSearchParams(location.search).get('pagina');
  return value === 'observatorio' || value === 'analises' || value === 'metodologia' ? value : 'geral';
};
const initial: PremiumFilters = {
  months: [], types: [], cnae: [], cbo: [], anatomy: [],
  ranking_cnae: [], ranking_cbo: [], ufs: [], chart_types: [],
};
type Field = keyof PremiumFilters;
const fields: Record<Field, string> = {
  months: 'Período', types: 'Tipo de acidente', cnae: 'CNAE', cbo: 'CBO', anatomy: 'Anatomia',
  ranking_cnae: 'Ranking CNAE', ranking_cbo: 'Ranking CBO', ufs: 'UF cadastral', chart_types: 'Composição',
};
const primaryFilters: [CatalogField, IconName, string][] = [
  ['months','calendar','Jan a set de 2026'], ['types','layers','Todos'], ['cnae','tag','Todas'], ['cbo','case','Todas'],
];
const modules: Record<Page, [string, string, IconName][]> = {
  geral: [['inicio','Início','home'],['anatomia','Anatomia','body'],['geografia','Geografia','map'],
    ['atividades','Atividades e ocupações','case'],['tipos','Tipos de acidente','layers'],
    ['evolucao','Evolução temporal','chart'],['perfil','Perfil demográfico','people']],
  observatorio: [['inicio','Início','home'],['geografia','Atlas cadastral','map'],['evolucao','Evolução temporal','chart']],
  analises: [['inicio','Início','home'],['anatomia','Anatomia','body'],['atividades','Atividades e ocupações','case'],
    ['tipos','Tipos de acidente','layers'],['perfil','Perfil demográfico','people']],
  metodologia: [['inicio','Início','home'],['regras','Regras e denominadores','file'],['composicao','Composição B','layers'],
    ['engenharia','Engenharia de dados','chart'],['qualidade','Qualidade e cobertura','focus'],['fontes','Fontes','info']],
};

function Metrics({ data }: { data?: PremiumAnalysis }) {
  const i = data?.indicators;
  const values: [string, string, IconName, string][] = [
    ['Registros de CAT', countText(i?.total ?? null), 'file', 'Registros no recorte ativo'],
    ['Na silhueta', countText(i?.eligible ?? null), 'body', i?.total ? `${shareText((i.eligible ?? 0) / i.total)} do recorte ativo` : 'Registros com região representável'],
    ['Fora da silhueta', countText(i?.outside ?? null), 'dots', i?.total ? `${shareText((i.outside ?? 0) / i.total)} do recorte ativo` : 'Regiões ausentes ou não representáveis'],
    ['Cobertura anatômica', shareText(i?.coverage ?? null), 'focus', 'Base sem filtro anatômico'],
  ];
  return <dl className="cat-kpis">{values.map(([name, value, icon, note], index) =>
    <div className={`cat-kpi kpi-${index}`} key={name}><span className="cat-glyph"><Icon name={icon} /></span>
      <div><dt>{name}</dt><dd data-testid={index === 0 ? 'premium-total' : undefined} key={value} className="cat-enter">{value}</dd><small>{note}</small></div>
      {index === 0 && <svg className="kpi-wave" viewBox="0 0 420 92" preserveAspectRatio="none" aria-hidden="true">
        <path d="M0 91C70 91 104 47 152 55S220 61 261 42 327 12 365 30 401 37 420 24V92H0Z" />
      </svg>}
      {index === 3 && <svg className="coverage-ring" viewBox="0 0 56 56" aria-hidden="true">
        <circle cx="28" cy="28" r="22" className="coverage-track" />
        <circle cx="28" cy="28" r="22" className="coverage-value" pathLength="100"
          strokeDasharray={`${100 * (i?.coverage ?? 0)} 100`} transform="rotate(-90 28 28)" />
      </svg>}
    </div>)}</dl>;
}

function App() {
  const [page, setPage] = useState(pageFromUrl);
  const [rail, setRail] = useState('inicio');
  const [filters, setFilters] = useState<PremiumFilters>(initial);
  const [metadata, setMetadata] = useState<Metadata>();
  const [data, setData] = useState<{ filters: PremiumFilters; analysis: PremiumAnalysis }>();
  const [failed, setFailed] = useState<PremiumFilters>();
  const [metadataFailed, setMetadataFailed] = useState(false);
  const [retry, setRetry] = useState(0);
  const analyticalPage = page !== 'metodologia';
  useEffect(() => {
    const restore = () => { setPage(pageFromUrl()); setRail('inicio'); };
    window.addEventListener('popstate', restore);
    return () => window.removeEventListener('popstate', restore);
  }, []);
  useEffect(() => {
    if (metadata || !analyticalPage) return;
    const request = new AbortController();
    loadPremiumMetadata(request.signal).then(value => {
      if (!request.signal.aborted) { setMetadata(value); setMetadataFailed(false); }
    }).catch(() => { if (!request.signal.aborted) setMetadataFailed(true); });
    return () => request.abort();
  }, [analyticalPage, metadata, retry]);
  useEffect(() => {
    if (!analyticalPage || data?.filters === filters) return;
    const request = new AbortController();
    loadPremium(filters, request.signal).then(analysis => {
      if (!request.signal.aborted) { setData({ filters, analysis }); setFailed(undefined); }
    }).catch(() => { if (!request.signal.aborted) setFailed(filters); });
    return () => request.abort();
  }, [analyticalPage, data, filters, retry]);

  const result = data?.analysis;
  const error = metadataFailed || failed === filters;
  const pending = !error && data?.filters !== filters;
  const active = (Object.keys(fields) as Field[]).flatMap(field => filters[field].map(key => [field, key] as const));
  const pick = (field: Field) => (key: string) => {
    setFilters(current => ({
      ...current, [field]: current[field].includes(key) ?
        current[field].filter(item => item !== key) : [...current[field], key],
    }));
  };
  const clear = (field: Field) => setFilters(current => ({ ...current, [field]: [] }));
  const label = (field: Field, key: string) => {
    if (field === 'ufs') return ufNames[key] ?? (key === '§AUSENTE§' ? 'Sem informação' : 'Sem correspondência');
    if (field === 'chart_types') return key;
    const catalog = field === 'ranking_cnae' ? 'cnae' : field === 'ranking_cbo' ? 'cbo' : field;
    return metadata?.[catalog].find(item => item.key === key)?.label ?? key;
  };
  const title = page === 'geral' ? 'Acidentes de trabalho' : page === 'observatorio' ? 'Observatório dos registros' :
    page === 'analises' ? 'Análises de acidentes de trabalho' : 'Metodologia e fontes';
  const cards = {
    anatomy: <AnatomyCard rows={result?.anatomy ?? []} selected={filters.anatomy} pick={pick('anatomy')}
      general={result?.indicators.general_base ?? 0} eligible={result?.indicators.eligible_base ?? 0} />,
    geography: <GeographyCard rows={result?.uf ?? []} base={result?.geographic_base ?? 0} selected={filters.ufs}
      pick={pick('ufs')} expanded={page === 'observatorio'} />,
    activity: <ActivityCard cnae={result?.ranking ?? []} cbo={result?.occupation ?? []} selectedCnae={filters.ranking_cnae}
      selectedCbo={filters.ranking_cbo} selectCnae={pick('ranking_cnae')} selectCbo={pick('ranking_cbo')}
      cnaeBase={result?.cnae_base ?? 0} cboBase={result?.cbo_base ?? 0} />,
    composition: <CompositionCard rows={result?.types ?? []} selected={filters.chart_types} pick={pick('chart_types')} />,
    time: <TimeCard rows={result?.months ?? []} selected={filters.months} pick={pick('months')} />,
    profile: <ProfileCard age={result?.age ?? []} sex={result?.sex ?? []} base={result?.indicators.total ?? 0} />,
  };

  return <div className="cat-shell">
    <a className="skip" href="#inicio">Pular para o conteúdo</a>
    <header className="cat-topbar">
      <a className="cat-brand" href="/"><span><Icon name="flask" /></span> CAT <b>2026</b></a>
      <nav aria-label="Páginas do dashboard" className="cat-navigation">
        {(Object.keys(pages) as Page[]).map(key => <a key={key} href={`?pagina=${key}`}
          aria-current={page === key ? 'page' : undefined} onClick={event => {
            if (event.altKey || event.shiftKey || event.ctrlKey || event.metaKey) return;
            event.preventDefault();
            if (page !== key) history.pushState({}, '', `?pagina=${key}`);
            setPage(key); setRail('inicio'); window.scrollTo(0, 0);
          }}>{pages[key]}</a>)}
      </nav>
    </header>
    <div className="cat-workspace">
      <aside className="cat-rail"><nav aria-label="Seções da página">{modules[page].map(([id, label, glyph]) =>
        <button type="button" key={id} aria-label={label} aria-current={rail === id ? 'location' : undefined}
          onClick={() => { setRail(id); document.getElementById(id)?.scrollIntoView({ block: 'start' }); }}>
          <Icon name={glyph} /><span>{label}</span>
        </button>)}</nav></aside>
      <main id="inicio" tabIndex={-1}>
        <div className="cat-context">
          <div className="cat-title"><span className="cat-glyph"><Icon name={page === 'observatorio' ? 'map' : page === 'metodologia' ? 'info' : 'helmet'} /></span>
            <div><h1>{title}</h1><p><Icon name="calendar" /> Janeiro a setembro de 2026 <span>·</span> Data de ocorrência</p></div></div>
          {page !== 'metodologia' && <div className="cat-filters" aria-label="Filtros do recorte">{primaryFilters.map(([field, icon, fallback]) =>
            <FilterMenu key={field} name={fields[field]} icon={icon} options={metadata?.[field] ?? []} active={filters[field]}
              toggle={pick(field)} clear={() => clear(field)} fallback={fallback} />)}</div>}
        </div>
        {page !== 'metodologia' && active.length > 0 && <div className="cat-tags" aria-label="Filtros ativos">
          {active.map(([field, key]) => {
            const fullLabel = `${fields[field]} · ${label(field, key)}`;
            return <button key={`${field}:${key}`} type="button" title={fullLabel}
              aria-label={`Remover ${fullLabel}`} onClick={() => pick(field)(key)}>
              <span className="cat-tag-label">{fullLabel}</span><span aria-hidden="true">×</span></button>;
          })}
          <button className="cat-link" type="button" onClick={() => setFilters(initial)}>Limpar todos</button>
        </div>}
        {page === 'metodologia' ? <Methodology /> : <>
          <div className="cat-status" role={error ? 'alert' : 'status'}>{error ? <>A consulta local está indisponível. <button type="button"
            className="cat-link" onClick={() => { setMetadataFailed(false); setFailed(undefined); setRetry(value => value + 1); }}>Tentar novamente</button></>
            : pending ? 'Atualizando o recorte…' : result?.indicators.total === null ? 'Sem registros para a combinação selecionada.' : ''}</div>
          <div aria-busy={pending} className={`cat-content${!result && pending ? ' cat-skeleton' : ''}`}>
            <Metrics data={result} />
            <div className={`cat-analysis page-${page} cat-enter`} key={page}>
              {page === 'geral' ? <>{cards.anatomy}{cards.geography}{cards.activity}{cards.composition}{cards.time}{cards.profile}</> :
                page === 'observatorio' ? <>{cards.geography}{cards.time}</> :
                  <>{cards.anatomy}{cards.activity}{cards.composition}{cards.profile}</>}
            </div>
          </div>
        </>}
        <footer className="cat-footer">
          <span>INSS · Comunicação de Acidente de Trabalho · Composição B</span>
          <span>Jan–Set 2026 · Registros de CAT · Snapshot v3</span>
        </footer>
      </main>
    </div>
  </div>;
}

createRoot(document.getElementById('premium')!).render(<App />);
