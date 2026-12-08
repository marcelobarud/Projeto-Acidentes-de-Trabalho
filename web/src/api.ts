export type FilterField = 'months' | 'types' | 'cnae' | 'cbo' | 'anatomy' | 'ranking_cnae';
export type CatalogField = Exclude<FilterField, 'anatomy' | 'ranking_cnae'>;
export type Filters = Record<FilterField, string[]>;
export type Option = { key: string; label: string };
export type Metadata = Record<CatalogField | 'anatomy', Option[]> & { snapshot: string; period: string };

export type AnatomyRow = Option & {
  total: number;
  eligible: number;
  overall_share: number;
  eligible_share: number | null;
  rank: number;
};

export type RankingRow = Option & { total: number; rank: number };

export type Analysis = {
  indicators: {
    total: number | null;
    eligible: number | null;
    outside: number | null;
    coverage: number | null;
    general_base: number;
    eligible_base: number;
  };
  anatomy: AnatomyRow[];
  ranking: RankingRow[];
  query_ms: number;
};

const number = new Intl.NumberFormat('pt-BR');
const percent = new Intl.NumberFormat('pt-BR', { style: 'percent', minimumFractionDigits: 1, maximumFractionDigits: 1 });
export const countText = (value: number | null) => value === null ? '—' : number.format(value);
export const shareText = (value: number | null) => value === null ? '—' : percent.format(value);
