import { countText, shareText } from '../src/api';
import { Icon, type IconName } from './ui';
import interLicense from './fonts/OFL.txt?url';
import './methodology.css';

const reconciliacao = [
  { total: 830893, title: 'Nove lotes na publicação integral', detail: 'Jan–set, por competência nominal', role: 'base' },
  { total: -206041, title: 'Lotes de junho e julho retirados', detail: '140.513 + 65.528 linhas', role: 'minus' },
  { total: 624852, title: 'Registros na Composição B', detail: 'Sete lotes mantidos na íntegra', role: 'base' },
  { total: -9, title: 'Ocorrências de outubro parcial', detail: 'Fora da janela principal', role: 'minus' },
  { total: 624843, title: 'Registros no recorte homologado', detail: 'Jan–set, por data de ocorrência', role: 'final' },
];

const steps: { title: string; detail: string; icon: IconName }[] = [
  { title: 'Extração dos arquivos CAT', detail: 'Coleta dos nove recursos públicos do INSS e preservação dos arquivos originais.', icon: 'file' },
  { title: 'Inspeção e diagnóstico', detail: 'Conferência de esquema, codificação, qualidade, datas, hashes e sobreposição entre lotes.', icon: 'focus' },
  { title: 'Padronização em Python', detail: 'Tratamento dos campos, preservação da origem e registro de integridade.', icon: 'layers' },
  { title: 'Aplicação da Composição B', detail: 'Seleção dos sete recursos inteiros com inclusão integral dos lotes dispensados comprovada.', icon: 'file' },
  { title: 'Enriquecimento dimensional', detail: 'Categorias anatômicas, referências CNAE/CBO e UF cadastral, com estados de ausência preservados.', icon: 'map' },
  { title: 'Materialização em CSV', detail: 'Publicação dimensional v3 com fato, dimensões e manifesto de integridade.', icon: 'layers' },
  { title: 'Consultas DuckDB', detail: 'Leitura dos mesmos CSVs do snapshot v3 e cálculo de agregados no contexto dos filtros.', icon: 'chart' },
  { title: 'Resultados pela FastAPI', detail: 'A API local entrega catálogos de filtros e resultados agregados.', icon: 'arrow' },
  { title: 'Apresentação Web', detail: 'React organiza a interface. ECharts e SVG exibem os resultados e as seleções.', icon: 'home' },
];

const quality = [
  { title: 'Cobertura anatômica', total: 525062, limit: '99.781 fora da silhueta' },
  { title: 'UF cadastral oficial', total: 602404, limit: '22.439 sem informação geográfica' },
  { title: 'CBO com código exato', total: 623960, limit: '877 sem correspondência e 6 marcadores 000000' },
  { title: 'CNAE com classe unívoca por prefixo', total: 602625, limit: '322 sem correspondência e 21.896 ausentes' },
];

function Composition() {
  return <section className="cat-card method-wide" id="composicao" aria-labelledby="composicao-title">
    <header className="method-heading"><span className="cat-glyph"><Icon name="layers" /></span><div>
      <h2 id="composicao-title">Composição Analítica B</h2>
      <p>Da publicação integral dos nove lotes ao recorte de ocorrência usado no painel.</p>
    </div></header>
    <ol className="method-flow" aria-label="Reconciliação das contagens de CAT">
      {reconciliacao.map(item => <li key={item.title} className={`method-step-${item.role}`}>
        <strong>{item.total < 0 ? '−' : ''}{countText(Math.abs(item.total))}</strong>
        <b>{item.title}</b><small>{item.detail}</small>
        {item.role !== 'final' && <span aria-hidden="true"><Icon name="arrow" /></span>}
      </li>)}
    </ol>
    <div className="method-explanations">
      <div><h3>Por que os lotes se sobrepõem</h3>
        <p>O arquivo nominal de maio contém emissões de maio a agosto. Junho contém emissões de junho a agosto, e julho, de julho a agosto. Os recursos foram publicados como arquivos distintos. O motivo da sobreposição pelo INSS permanece indeterminado.</p></div>
      <div><h3>Como a inclusão integral foi comprovada</h3>
        <p>A engenharia comparou a sequência dos 27 valores originais de cada linha por impressão digital (fingerprint) e verificou sua frequência por arquivo. Maio contém cada linha observada em junho e julho em frequência igual ou maior. Junho também contém julho. A ordem relativa das linhas reforçou a evidência.</p></div>
      <div><h3>O que a composição preserva</h3>
        <p>Os lotes de junho e julho continuam na publicação integral. A Composição B mantém ao menos a maior multiplicidade observada de cada fingerprint em um único lote e conserva repetições residuais, internas e entre lotes. Os dados públicos não oferecem um identificador validado de acidente ou trabalhador. As 206.041 linhas retiradas descrevem a escolha dos lotes, sem equivalência a acidentes individuais duplicados.</p></div>
    </div>
    <dl className="method-dates">
      <div><dt>Competência nominal</dt><dd>Mês atribuído ao lote no catálogo. Identifica o arquivo publicado.</dd></div>
      <div><dt>Data de ocorrência</dt><dd>Data registrada do acidente. Define a janela de janeiro a setembro de 2026. As nove ocorrências de outubro estão no snapshot como cauda parcial e ficam fora do recorte.</dd></div>
      <div><dt>Data de emissão</dt><dd>Data em que a CAT foi emitida. É um marco administrativo distinto da ocorrência e do mês nominal do arquivo.</dd></div>
    </dl>
  </section>;
}

function Engineering() {
  return <section className="cat-card method-wide" id="engenharia" aria-labelledby="engenharia-title">
    <header className="method-heading"><span className="cat-glyph"><Icon name="chart" /></span><div>
      <h2 id="engenharia-title">Engenharia de dados</h2>
      <p>Do arquivo público à visualização local. Cada etapa abaixo corresponde a um processo implementado.</p>
    </div></header>
    <ol className="method-pipeline" aria-label="Etapas de preparação e consumo dos dados">
      {steps.map(({ title, detail, icon }, index) => <li key={title}>
        <span className="cat-glyph"><Icon name={icon} /></span>
        <div><h3>{title}</h3><p>{detail}</p></div>
        <span className="method-step-number" aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>
      </li>)}
    </ol>
    <h3 className="method-infra-title">Infraestrutura compartilhada</h3>
    <figure className="method-infra" aria-label="A publicação dimensional v3 alimenta o Power BI e a versão Web">
      <div className="method-infra-source"><span className="cat-glyph"><Icon name="layers" /></span><div>
        <strong>Publicação dimensional v3</strong>
        <p>Composição B · Mesmos CSVs de fato e dimensões</p>
      </div></div>
      <div className="method-infra-branches">
        <div><h4>Power BI</h4><p>Power Query importa o snapshot. O modelo semântico e as medidas DAX alimentam o relatório PBIP.</p></div>
        <div><h4>CAT 2026 Web</h4><p>DuckDB consulta o snapshot. FastAPI entrega os agregados. React, ECharts e SVG apresentam o painel.</p></div>
      </div>
    </figure>
  </section>;
}

export function Methodology() {
  return <div className="method-layout">
    <section className="cat-card" id="regras">
      <h2>Como ler o painel</h2>
      <dl className="method-grid">
        <div><dt>Unidade de contagem</dt><dd>Cada linha publicada conta como um registro de CAT. A Composição B preserva repetições residuais.</dd></div>
        <div><dt>Janela homologada</dt><dd>Ocorrências de janeiro a setembro de 2026. A data de emissão e a competência da publicação são referências diferentes. Outubro parcial fica fora da janela.</dd></div>
        <div><dt>Anatomia</dt><dd>As duas vistas usam a mesma identidade de grupo e a fonte não distingue lateralidade. As participações usam a base geral ou elegível explicitada nos visuais.</dd></div>
        <div><dt>Geografia</dt><dd>A UF descreve o cadastro do empregador. Ausências e falta de correspondência permanecem na base percentual.</dd></div>
        <div><dt>Atividade e ocupação</dt><dd>Os códigos e as descrições disponíveis pertencem à publicação dimensional. A classificação cadastral não demonstra a atividade executada na ocorrência.</dd></div>
        <div><dt>Perfil demográfico</dt><dd>As faixas correspondem à idade na ocorrência. As categorias ausentes e indeterminadas são mantidas. A distribuição descreve registros de CAT.</dd></div>
      </dl>
    </section>
    <section className="cat-card" id="fontes">
      <h2>Fontes e versões</h2>
      <p>INSS · Comunicação de Acidente de Trabalho. Publicação dimensional local v3, Composição B.</p>
      <p>IBGE · Malha Municipal Digital e Áreas Territoriais 2025. Limites estaduais simplificados para visualização.</p>
      <div className="method-links">
        <a href="https://dadosabertos.inss.gov.br/pt_BR/dataset/comunicacoes-de-acidente-de-trabalho-cat-plano-de-dados-abertos-jun-2023-a-jun-2025">Catálogo oficial da CAT · INSS <Icon name="arrow" /></a>
        <a href="https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html">Malhas territoriais · IBGE <Icon name="arrow" /></a>
        <a href={interLicense}>Licença da fonte Inter <Icon name="arrow" /></a>
      </div>
    </section>
    <Composition />
    <Engineering />
    <section className="cat-card method-wide" id="qualidade" aria-labelledby="qualidade-title">
      <header className="method-heading"><span className="cat-glyph"><Icon name="focus" /></span><div>
        <h2 id="qualidade-title">Qualidade e cobertura</h2>
        <p>Reconciliação do snapshot v3. Base fixa de 624.843 registros de CAT de janeiro a setembro de 2026.</p>
      </div></header>
      <dl className="method-quality">{quality.map(({ title, total, limit }) =>
        <div key={title}><dt>{title}</dt><dd><strong>{shareText(total / 624843)}</strong> <span>{countText(total)} registros</span></dd>
          <dd className="method-quality-note">{limit}</dd></div>
      )}</dl>
    </section>
  </div>;
}
