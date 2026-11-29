"""Perfil agregado dos dois leiautes observados na Fase 1, sem saída de microdados."""

import argparse
from collections import Counter
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile


MISSING = {
    '', '{ñ class}', '00/00/0000', '0000/00', 'em branco', 'não informado',
    'não informada', 'ignorado', 'zerado',
}
DATE = re.compile(r'(\d{2})/(\d{2})/(\d{4})\Z')
MONTH = re.compile(r'(\d{4})/(\d{2})\Z')
UF = {
    'acre', 'alagoas', 'amapá', 'amazonas', 'bahia', 'ceará', 'distrito federal',
    'espírito santo', 'goiás', 'maranhão', 'mato grosso', 'mato grosso do sul',
    'minas gerais', 'pará', 'paraíba', 'paraná', 'pernambuco', 'piauí',
    'rio de janeiro', 'rio grande do norte', 'rio grande do sul', 'rondônia',
    'roraima', 'santa catarina', 'são paulo', 'sergipe', 'tocantins',
}
DOMAINS = {
    'sexo': {'masculino', 'feminino', 'indeterminado'},
    'tipo_acidente': {'típico', 'trajeto', 'doença'},
    'obito': {'sim', 'não'},
    'uf_acidente': UF,
    'uf_empregador': UF,
}
PATTERNS = {
    'cbo_codigo': r'[0-9]{6}',
    'cid_codigo': r'[A-Z][0-9]{2}(?:\.?[A-Z0-9]{1,2})?',
    'cnae_codigo': r'[0-9]{4,7}',
    'municipio_empregador': r'[0-9]{6,7}\s*-\s*\S.*',
}
DATE_FIELDS = ('acidente', 'emissao', 'nascimento', 'afastamento', 'despacho')
MIN_CATEGORY_COUNT = 10
OLD_LAYOUT = (
    'agente', 'acidente_mes_1', 'cbo_rotulo', 'cid_rotulo', 'cnae_codigo', 'cnae_rotulo',
    'emitente', 'especie', 'filiacao', 'obito', 'municipio_empregador', 'lesao', 'origem',
    'parte_corpo', 'sexo', 'tipo_acidente', 'uf_acidente', 'uf_empregador', 'acidente_mes_2',
    'despacho_mes', 'acidente', 'nascimento', 'emissao', 'identificador_empregador',
)
NEW_LAYOUT = (
    'agente', 'acidente_aux', 'cbo_codigo', 'cbo_rotulo', 'cid_codigo', 'cid_rotulo', 'cnae_codigo',
    'cnae_rotulo', 'emitente', 'especie', 'filiacao', 'obito', 'municipio_empregador', 'lesao', 'origem',
    'parte_corpo', 'sexo', 'tipo_acidente', 'uf_acidente', 'uf_empregador', 'afastamento',
    'despacho', 'acidente', 'nascimento', 'emissao', 'tipo_empregador', 'identificador_empregador',
)
COMMON_HEADER = (
    'CNAE2.0 Empregador;CNAE2.0 Empregador;Emitente CAT;Espécie do benefício;Filiação Segurado;'
    'Indica Óbito Acidente;Munic Empr;Natureza da Lesão;Origem de Cadastramento CAT;'
    'Parte Corpo Atingida;Sexo;Tipo do Acidente;UF  Munic.  Acidente;UF Munic. Empregador;'
)
OLD_HEADER = (
    'Agente  Causador  Acidente;Data Acidente;CBO;CID-10;'
    f'{COMMON_HEADER}Data Acidente;Data Despacho Benefício;Data Acidente;Data Nascimento;'
    'Data Emissão CAT;CNPJ/CEI Empregador'
)
NEW_HEADER = (
    'Agente  Causador  Acidente;Data Acidente;CBO;CBO;CID-10;CID-10;'
    f'{COMMON_HEADER}Data  Afastamento;Data Despacho Benefício;Data Acidente;Data Nascimento;'
    'Data Emissão CAT;Tipo de Empregador;CNPJ/CEI Empregador'
)


def parse_date(raw):
    match = DATE.fullmatch(raw)
    if match:
        day, month, year = map(int, match.groups())
        try:
            return date(year, month, day)
        except ValueError:
            return None
    return None


def profile(path):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', path.stem):
        raise ValueError('Nome do ZIP deve ter formato AAAA-MM.zip.')
    with ZipFile(path) as archive:
        csv_files = [item for item in archive.infolist() if item.filename.lower().endswith('.csv')]
        if len(csv_files) != 1:
            raise ValueError('Esperado exatamente um CSV no ZIP.')
        entry = csv_files[0]
        raw = archive.read(entry)
    try:
        content = raw.decode('utf-8-sig')
        encoding = 'utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'utf-8'
    except UnicodeDecodeError:
        content = raw.decode('cp1252')
        encoding = 'cp1252 compatível'

    records = csv.reader(io.StringIO(content, newline=''), delimiter=';', strict=True)
    header = next(records)
    layouts = {OLD_HEADER: OLD_LAYOUT, NEW_HEADER: NEW_LAYOUT}
    layout = layouts.get(';'.join(header))
    if layout is None:
        raise ValueError('Cabeçalho não pertence aos leiautes explorados.')

    fields = {name: Counter() for name in layout}
    categories = {name: Counter() for name in ('emitente', 'origem', 'obito', 'sexo', 'tipo_acidente', 'parte_corpo')}
    periods = {name: Counter() for name in DATE_FIELDS if name in layout}
    joint_dates = Counter()
    geography = Counter()
    geography_pairs = Counter()
    issue_days = set()
    exact_rows = Counter()
    malformed = 0

    for record in records:
        if len(record) != len(layout):
            malformed += 1
            continue
        digest = sha256(json.dumps(record, ensure_ascii=False).encode('utf-8')).digest()
        exact_rows[digest] += 1
        row = dict(zip(layout, (value.strip() for value in record)))
        dates = {}
        for name, value in row.items():
            normalized = value.casefold()
            if name in categories:
                categories[name][value] += 1
            if normalized in MISSING or (name == 'cnae_codigo' and value == '0000'):
                fields[name]['vazio' if not value else 'marcador'] += 1
                continue
            if name in DOMAINS and normalized not in DOMAINS[name]:
                fields[name]['fora_dominio'] += 1
            if name in PATTERNS and not re.fullmatch(PATTERNS[name], value):
                fields[name]['fora_padrao'] += 1
            if name in periods or name == 'acidente_aux':
                converted = parse_date(value)
                if converted is None:
                    fields[name]['data_invalida'] += 1
                    continue
                dates[name] = converted
                if name in ('acidente', 'emissao'):
                    periods[name][converted.isoformat()[:7]] += 1
            if name in ('acidente_mes_1', 'acidente_mes_2', 'despacho_mes'):
                match = MONTH.fullmatch(value)
                if not match or not 1 <= int(match[2]) <= 12 or not int(match[1]):
                    fields[name]['mes_invalido'] += 1

        accident, issue = dates.get('acidente'), dates.get('emissao')
        accident_match = accident is not None and accident.isoformat()[:7] == path.stem
        issue_match = issue is not None and issue.isoformat()[:7] == path.stem
        joint_dates['ocorrencia_no_mes'] += accident_match
        joint_dates['emissao_no_mes'] += issue_match
        joint_dates['ambas_no_mes'] += accident_match and issue_match
        joint_dates['ocorrencia_indisponivel'] += accident is None
        joint_dates['emissao_indisponivel'] += issue is None
        if 'acidente_aux' in row:
            joint_dates['datas_acidente_iguais'] += row['acidente_aux'] == row['acidente']
        if 'acidente_mes_1' in row:
            joint_dates['meses_acidente_iguais'] += row['acidente_mes_1'] == row['acidente_mes_2']
            if accident:
                joint_dates['meses_iguais_ao_dia'] += row['acidente_mes_1'] == accident.strftime('%Y/%m') == row['acidente_mes_2']
        if accident and issue:
            delay = (issue - accident).days
            joint_dates['emissao_anterior'] += delay < 0
            joint_dates['emissao_apos_30_dias'] += delay > 30
        if issue:
            issue_days.add(issue)
        if accident and (leave := dates.get('afastamento')):
            joint_dates['afastamento_igual_ocorrencia'] += leave == accident
        if accident and (birth := dates.get('nascimento')):
            age = accident.year - birth.year - ((accident.month, accident.day) < (birth.month, birth.day))
            joint_dates['idade_0_a_110'] += 0 <= age <= 110
            joint_dates['idade_fora_0_a_110'] += not 0 <= age <= 110

        occurrence_uf, employer_uf = (row[key].casefold() for key in ('uf_acidente', 'uf_empregador'))
        if occurrence_uf in UF and employer_uf in UF:
            geography['ambas_uf_validas'] += 1
            geography['ufs_iguais'] += occurrence_uf == employer_uf
            geography_pairs[(employer_uf, occurrence_uf)] += 1

    archive_bytes = path.read_bytes()
    joint_dates['dias_distintos_de_emissao'] = len(issue_days)
    return {
        'competencia_nominal': path.stem, 'membro_zip': entry.filename,
        'bytes_zip': len(archive_bytes), 'bytes_csv': entry.file_size, 'sha256_zip': sha256(archive_bytes).hexdigest(),
        'encoding': encoding, 'delimitador': ';', 'linhas': sum(exact_rows.values()), 'linhas_malformadas': malformed,
        'excedentes_duplicados_exatos': sum(count - 1 for count in exact_rows.values()),
        'campos': [{'posicao': i, 'cabecalho': h, 'alias': k, **fields[k]}
                   for i, (h, k) in enumerate(zip(header, layout), start=1)],
        'categorias_agregadas': {
            key: {
                'rotulos_distintos': len(counter),
                'registros_com_rotulos_suprimidos': sum(count for count in counter.values()
                                                       if count < MIN_CATEGORY_COUNT),
                'frequencias': {label: count for label, count in counter.items() if count >= MIN_CATEGORY_COUNT},
            }
            for key, counter in categories.items()
        },
        'distribuicao_mes': dict(periods), 'validacoes_temporais': dict(joint_dates), 'geografia': dict(geography),
        'pares_uf_agregados': [{'uf_empregador': emp, 'uf_acidente': acc, 'n': n}
                              for (emp, acc), n in geography_pairs.most_common() if n >= MIN_CATEGORY_COUNT],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', type=Path, nargs='+', help='pacotes oficiais AAAA-MM.zip fora do repositório')
    args = parser.parse_args()
    print(json.dumps([profile(path) for path in args.files], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
