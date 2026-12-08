import { useEffect, useRef, useState, type ReactNode } from 'react';
import type { Option } from '../src/api';

const glyphs = {
  flask: 'M9 3h6m-5 0v7l-6 9a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2l-6-9V3M7.5 15h9',
  helmet: 'M3 15h18v3c-5 4-13 4-18 0zm2 0a7 7 0 0 1 4-6m6 0a7 7 0 0 1 4 6M10 12V6h4v6',
  home: 'M4 4h6v6H4zm10 0h6v6h-6zM4 14h6v6H4zm10 0h6v6h-6z',
  map: 'm3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3V6zm6-3v15m6-12v15',
  chart: 'M4 20h16M6 16v-5m6 5V5m6 11V8',
  info: 'M12 11v5m0-8v.1M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z',
  calendar: 'M4 6h16v14H4zM4 10h16M8 3v5m8-5v5',
  tag: 'M3 5h8l9 9-6 6-9-9V5zm5 3h.1',
  case: 'M3 8h18v12H3zM8 8V5h8v3M3 13h18m-11-1v3h4v-3',
  layers: 'm3 8 9-5 9 5-9 5zM3 12l9 5 9-5M3 16l9 5 9-5',
  file: 'M6 3h9l3 3v15H6zM9 10h6m-6 4h6m-6 4h4',
  body: 'M15 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM4 11h16m-8-2v7m0 0-4 5m4-5 4 5',
  dots: 'M5 5h.1m7 0h.1m7 0h.1M5 12h.1m7 0h.1m7 0h.1M5 19h.1m7 0h.1m7 0h.1',
  focus: 'M3 12h4m10 0h4M12 3v4m0 10v4m6-9a6 6 0 1 1-12 0 6 6 0 0 1 12 0z',
  clock: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0zM12 7v5l3 2',
  people: 'M15 7a3 3 0 1 1-6 0 3 3 0 0 1 6 0zm-9 13v-2a6 6 0 0 1 12 0v2m0-15a3 3 0 0 1 0 5m2 9h2v-2a5 5 0 0 0-3-4',
  arrow: 'M5 12h13m-5-5 5 5-5 5',
  chevron: 'm6 9 6 6 6-6',
};
export type IconName = keyof typeof glyphs;
export function Icon({ name }: { name: IconName }) {
  return <svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor"
    strokeWidth={name === 'dots' ? 3 : 1.65} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={glyphs[name]} /></svg>;
}

export function Switch<T extends string>({ value, options, select, name }: {
  value: T; options: readonly (readonly [T, string])[]; select: (key: T) => void; name: string;
}) {
  return <div className="cat-switch" role="group" aria-label={name}>
    {options.map(([key, label]) => <button key={key} type="button" aria-pressed={key === value}
      onClick={() => select(key)}>{label}</button>)}
  </div>;
}

export function Card({ id, title, info, action, children, extra = '' }: {
  id: string; title: string; info: string; action?: ReactNode; children: ReactNode; extra?: string;
}) {
  return <section className={`cat-card ${extra}`} id={id} aria-labelledby={`${id}-title`}>
    <header className="cat-card-heading"><div><h2 id={`${id}-title`}>{title}</h2>
      <details className="cat-info"><summary aria-label={`Sobre ${title}`}><Icon name="info" /></summary><p>{info}</p></details>
    </div>{action}</header>{children}
  </section>;
}

const normalize = (text: string) => text.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();

export function FilterMenu({ name, icon, options, active, toggle, clear, fallback }: {
  name: string; icon: IconName; options: Option[]; active: string[]; toggle: (key: string) => void;
  clear: () => void; fallback: string;
}) {
  const [search, setSearch] = useState('');
  const details = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const dismiss = (event: PointerEvent) => {
      if (details.current?.open && !details.current.contains(event.target as Node)) details.current.open = false;
    };
    document.addEventListener('pointerdown', dismiss);
    return () => document.removeEventListener('pointerdown', dismiss);
  }, []);
  const matching = options.filter(option => normalize(`${option.key} ${option.label}`).includes(normalize(search.trim())));
  const subtitle = active.length > 1 ? `${active.length} selecionados` :
    options.find(option => option.key === active[0])?.label ?? fallback;
  return <details className="cat-filter" ref={details} onKeyDown={event => {
    if (event.key === 'Escape' && details.current?.open) {
      details.current.open = false;
      details.current.querySelector('summary')?.focus();
    }
  }}>
    <summary><span>{name}</span><span className="cat-input"><Icon name={icon} /><b title={subtitle}>{subtitle}</b><Icon name="chevron" /></span></summary>
    <div className="cat-filter-popover">
      {options.length > 15 && <input type="search" aria-label={`Buscar ${name}`} value={search} placeholder="Buscar código ou nome"
        onChange={event => setSearch(event.target.value)} />}
      <div className="cat-filter-options" role="group" aria-label={name}>
        {matching.slice(0, 55).map(option => <label key={option.key} title={option.label}><input type="checkbox"
          checked={active.includes(option.key)} onChange={() => toggle(option.key)} /><span>{option.label}</span></label>)}
        {!matching.length && <p>Nenhuma opção encontrada.</p>}
      </div>
      {matching.length > 55 && <small>Use a busca para localizar mais opções.</small>}
      {active.length > 0 && <button type="button" className="cat-link" onClick={clear}>Limpar {name}</button>}
    </div>
  </details>;
}
