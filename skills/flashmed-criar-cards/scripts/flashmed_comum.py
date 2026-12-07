"""Funções comuns do FlashMed: ler decks (.apkg/.colpkg/.csv/.tsv/.txt) e limpar HTML.
Dependências: zstandard (só para pacotes do Anki 2.1.50+). Sem dependência do Anki instalado."""
import csv, html, io, json, os, re, sqlite3, sys, tempfile, zipfile

for _f in (sys.stdout, sys.stderr):   # console do Windows (cp1252) não imprime → nem acentos de todo tipo
    try:
        _f.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

ZSTD_MAGIC = b'\x28\xb5\x2f\xfd'


def limpar_html(s):
    """HTML do Anki → texto legível (quebras de linha preservadas, imagens como [IMG:arquivo])."""
    s = s or ''
    s = re.sub(r'<br\s*/?>|</div>|</p>|</li>|</tr>', '\n', s, flags=re.I)
    s = re.sub(r'</t[dh]>', ' | ', s, flags=re.I)
    s = re.sub(r'<img[^>]*src="([^"]+)"[^>]*>', r'[IMG:\1]', s, flags=re.I)
    s = re.sub(r'\[sound:[^\]]+\]', '', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).replace('\xa0', ' ')
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', s)).strip()


def imagens(s):
    return re.findall(r'<img[^>]*src="([^"]+)"', s or '', flags=re.I)


def _zstd(dados):
    if not dados.startswith(ZSTD_MAGIC):
        return dados
    import zstandard
    return zstandard.ZstdDecompressor().stream_reader(io.BytesIO(dados)).read()


def _varint(b, i):
    n = s = 0
    while True:
        c = b[i]; i += 1
        n |= (c & 0x7f) << s; s += 7
        if c < 0x80:
            return n, i


def _protobuf_campos(b):
    """Lê um protobuf simples: devolve lista de (campo, valor) com valores bytes ou int."""
    i, out = 0, []
    while i < len(b):
        chave, i = _varint(b, i); campo, tipo = chave >> 3, chave & 7
        if tipo == 0:
            v, i = _varint(b, i)
        elif tipo == 2:
            n, i = _varint(b, i); v = b[i:i + n]; i += n
        elif tipo == 1:
            v = b[i:i + 8]; i += 8
        elif tipo == 5:
            v = b[i:i + 4]; i += 4
        else:
            break
        out.append((campo, v))
    return out


def _mapa_midia(z):
    """Nome do arquivo no zip ('0', '1'...) → nome real. Aceita o formato antigo (JSON) e o novo (protobuf zstd)."""
    if 'media' not in z.namelist():
        return {}
    bruto = z.read('media')
    try:
        return {k: v for k, v in json.loads(bruto.decode('utf-8')).items()}
    except Exception:
        pass
    mapa = {}
    for idx, (campo, entrada) in enumerate(c for c in _protobuf_campos(_zstd(bruto)) if c[0] == 1):
        nome = next((v.decode('utf-8', 'replace') for f, v in _protobuf_campos(entrada) if f == 1), None)
        if nome:
            mapa[str(idx)] = nome
    return mapa


def _abrir_colecao(caminho):
    """Devolve (conexão sqlite, zip ou None) para .apkg/.colpkg/.anki2."""
    if zipfile.is_zipfile(caminho):
        z = zipfile.ZipFile(caminho)
        nomes = z.namelist()
        for nome in ('collection.anki21b', 'collection.anki21', 'collection.anki2'):
            if nome in nomes:
                tmp = os.path.join(tempfile.mkdtemp(), 'col.db')
                open(tmp, 'wb').write(_zstd(z.read(nome)))
                return sqlite3.connect(tmp), z
        raise SystemExit('Pacote sem coleção do Anki: ' + caminho)
    return sqlite3.connect(caminho), None


def _tabelas(con):
    return {r[0] for r in con.execute("select name from sqlite_master where type='table'")}


def ler_anki(caminho, pasta_midia=None, deck=None):
    con, z = _abrir_colecao(caminho)
    tab = _tabelas(con)
    if 'notetypes' in tab:   # esquema novo (Anki 2.1.28+)
        tipos = {r[0]: r[1] for r in con.execute('select id, name from notetypes')}
        campos = {}
        for ntid, ordem, nome in con.execute('select ntid, ord, name from fields order by ntid, ord'):
            campos.setdefault(ntid, []).append(nome)
        decks = {r[0]: r[1].replace('\x1f', '::') for r in con.execute('select id, name from decks')}
    else:                    # esquema antigo: JSON dentro da tabela col
        models, dks = con.execute('select models, decks from col').fetchone()
        models = json.loads(models); dks = json.loads(dks)
        tipos = {int(k): v['name'] for k, v in models.items()}
        campos = {int(k): [f['name'] for f in sorted(v['flds'], key=lambda f: f['ord'])] for k, v in models.items()}
        decks = {int(k): v['name'] for k, v in dks.items()}
    deck_da_nota = {}
    for nid, did in con.execute('select nid, did from cards order by ord'):
        deck_da_nota.setdefault(nid, decks.get(did, ''))
    notas = []
    for n, (nid, guid, mid, tags, flds) in enumerate(con.execute('select id, guid, mid, tags, flds from notes order by id'), 1):
        valores = flds.split('\x1f'); nomes = campos.get(mid, [f'Campo {i + 1}' for i in range(len(valores))])
        cmp = {nomes[i] if i < len(nomes) else f'Campo {i + 1}': v for i, v in enumerate(valores)}
        notas.append(dict(
            n=n, id=nid, guid=guid, deck=deck_da_nota.get(nid, ''), tipo=tipos.get(mid, ''), campos=cmp,
            frente=limpar_html(valores[0]), verso=limpar_html(valores[1] if len(valores) > 1 else ''),
            extra=limpar_html(' / '.join(valores[2:])) if len(valores) > 2 else '',
            tags=tags.split(), imagens=sorted({i for v in valores for i in imagens(v)}),
            cloze='{{c' in flds))
    if deck:
        notas = filtrar_deck(notas, deck)
    if z is not None and pasta_midia:
        os.makedirs(pasta_midia, exist_ok=True)
        usados = {i for nota in notas for i in nota['imagens']}
        for chave, nome in _mapa_midia(z).items():
            if nome in usados and chave in z.namelist():
                open(os.path.join(pasta_midia, os.path.basename(nome)), 'wb').write(_zstd(z.read(chave)))
    return notas


def ler_texto(caminho):
    """CSV/TSV/TXT: detecta o separador e os cabeçalhos do Anki (#separator, #guid column, #tags column...)."""
    linhas = open(caminho, encoding='utf-8-sig').read().splitlines()
    cab = {}
    while linhas and linhas[0].startswith('#') and ':' in linhas[0]:
        k, v = linhas.pop(0)[1:].split(':', 1); cab[k.strip().lower()] = v.strip()
    seps = {'tab': '\t', 'semicolon': ';', 'comma': ',', 'pipe': '|', 'space': ' '}
    sep = seps.get(cab.get('separator', '').lower(), cab.get('separator') or None)
    if not sep:
        amostra = '\n'.join(linhas[:20])
        sep = max(['\t', ';', ',', '|'], key=amostra.count)
    col = lambda nome: int(cab[nome]) - 1 if nome in cab else None
    c_guid, c_tags, c_deck, c_tipo = col('guid column'), col('tags column'), col('deck column'), col('notetype column')
    especiais = {c for c in (c_guid, c_tags, c_deck, c_tipo) if c is not None}
    notas = []
    for r in csv.reader(io.StringIO('\n'.join(linhas)), delimiter=sep):
        if not r or not any(x.strip() for x in r):
            continue
        valores = [v for i, v in enumerate(r) if i not in especiais]
        cmp = {f'Campo {i + 1}': v for i, v in enumerate(valores)}
        notas.append(dict(
            n=len(notas) + 1, id=None, guid=r[c_guid] if c_guid is not None and c_guid < len(r) else None,
            deck=r[c_deck] if c_deck is not None and c_deck < len(r) else cab.get('deck', ''),
            tipo=r[c_tipo] if c_tipo is not None and c_tipo < len(r) else cab.get('notetype', ''), campos=cmp,
            frente=limpar_html(valores[0] if valores else ''), verso=limpar_html(valores[1] if len(valores) > 1 else ''),
            extra=limpar_html(' / '.join(valores[2:])) if len(valores) > 2 else '',
            tags=(r[c_tags].split() if c_tags is not None and c_tags < len(r) else []),
            imagens=sorted({i for v in valores for i in imagens(v)}), cloze=any('{{c' in v for v in valores)))
    return notas


def filtrar_deck(notas, deck):
    """Só as notas do deck (e subdecks), renumeradas a partir de 1."""
    notas = [x for x in notas if x['deck'] == deck or x['deck'].startswith(deck + '::')]
    for i, x in enumerate(notas, 1):
        x['n'] = i
    return notas


def ler_deck(caminho, pasta_midia=None, deck=None):
    ext = os.path.splitext(caminho)[1].lower()
    if ext in ('.apkg', '.colpkg', '.anki2', '.anki21') or zipfile.is_zipfile(caminho):
        return ler_anki(caminho, pasta_midia, deck)
    notas = ler_texto(caminho)
    return filtrar_deck(notas, deck) if deck else notas
