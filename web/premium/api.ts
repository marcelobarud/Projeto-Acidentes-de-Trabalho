import type { Analysis, Filters, Metadata, Option, RankingRow } from '../src/api';

export type PremiumFilters = Filters & { ufs: string[]; chart_types: string[]; ranking_cbo: string[] };
export type Facet = Option & { total: number };
export type PremiumAnalysis = Analysis & {
  uf: Facet[]; geographic_base: number; cnae_base: number; cbo_base: number; months: Facet[]; types: Facet[];
  occupation: RankingRow[]; age: Facet[]; sex: Facet[];
};

export function classificationLabel<T extends Option>(option: T): T {
  const { label } = option;
  if (label !== label.toLocaleUpperCase('pt-BR')) return option;
  const lower = label.toLocaleLowerCase('pt-BR');
  return { ...option, label: lower.charAt(0).toLocaleUpperCase('pt-BR') + lower.slice(1) };
}

export async function loadPremiumMetadata(signal: AbortSignal): Promise<Metadata> {
  const response = await fetch('/api/premium/metadata', { signal });
  if (!response.ok) throw new Error('Catálogo indisponível.');
  const metadata: Metadata = await response.json();
  return { ...metadata, cnae: metadata.cnae.map(classificationLabel), cbo: metadata.cbo.map(classificationLabel) };
}

export async function loadPremium(filters: PremiumFilters, signal: AbortSignal): Promise<PremiumAnalysis> {
  const response = await fetch('/api/premium', {
    method: 'POST', signal, headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...filters, months: filters.months.map(Number) }),
  });
  if (!response.ok) throw new Error('Consulta indisponível.');
  return response.json();
}
