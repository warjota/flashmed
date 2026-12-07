"""Monta os arquivos de importação do Anki a partir de um decisoes.json.
Uso: python montar_deck.py <decisoes.json> <pasta_saida> [--midia PASTA]

Saídas (nome base = último nível do deck):
- <Nome>.apkg ............ cards NOVOS e cards de uma fonte sem GUID (ex.: CSV que ainda não está no Anki)
- <Nome>_atualizar_*.txt . cards que JÁ ESTÃO no Anki (fonte com GUID): edições e a etiqueta flashmed::excluir.
                            Importar em Arquivo > Importar: o Anki acha a nota pelo GUID e atualiza, sem perder revisões.
- ALTERACOES_<Nome>.md ... relatório do antes → depois, com o motivo de cada decisão.
Formato do decisoes.json: veja referencias/formato-decisoes.md."""
import argparse, collections, csv, hashlib, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flashmed_comum import limpar_html

MODELO_ID = 1733700001  # fixo: todos os decks do FlashMed usam o mesmo tipo de nota
ACOES = {'manter', 'editar', 'corrigir', 'excluir', 'novo'}


def to_html(t, midia_usada):
    """Texto com marcações → HTML. 'HTML:' no início = HTML cru."""
    t = t or ''
    if t.startswith('HTML:'):
        h = t[5:].strip()
        for src in re.findall(r'<img[^>]*src="([^"]+)"', h):
            midia_usada.add(src)
        return h
    t = html.escape(t, quote=False)

    def img(m):
        src = html.unescape(m.group(1)).strip()
        midia_usada.add(src)
        nome = src if re.match(r'https?://', src) else os.path.basename(src)
        return f'<div style="text-align: center;"><img src="{nome}"></div>'
    t = re.sub(r'\[IMG:([^\]]+)\]', img, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'\^\^(.+?)\^\^', r'<span style="font-size: 80%">\1</span>', t, flags=re.S)
    return t.replace('\n', '<br>')


def uma_linha(t, n=220):
    t = limpar_html(t[5:] if (t or '').startswith('HTML:') else t or '').replace('**', '').replace('^^', '')
    t = t.replace('|', '/').replace('\n', ' · ')
    return t if len(t) <= n else t[:n] + '…'


def avisos_de_estilo(c):
    """Confere as regras de tamanho: verso longo, tabela/fluxograma grande."""
    v = c.get('verso') or ''
    av = []
    if v.startswith('HTML:'):
        if v.count('<tr') > 4:
            av.append('tabela com mais de 3 linhas de dados: dividir em cards?')
        if v.count('border-radius') > 5:
            av.append('fluxograma com mais de ~4 caixas: dividir em cards?')
    elif v.count('\n') + 1 > 6:
        av.append(f'verso com {v.count(chr(10)) + 1} linhas: dividir em cards?')
    return av


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('decisoes'); ap.add_argument('saida'); ap.add_argument('--midia')
    a = ap.parse_args()
    import genanki
    base = os.path.dirname(os.path.abspath(a.decisoes))
    D = json.load(open(a.decisoes, encoding='utf-8'))
    deck = D['deck']; chave = D.get('chave_guid') or deck
    tags_deck = [t.replace(' ', '_') for t in D.get('tags', [])]
    fonte = {}
    if D.get('fonte'):
        caminho = D['fonte'] if os.path.isabs(D['fonte']) else os.path.join(base, D['fonte'])
        fonte = {x['n']: x for x in json.load(open(caminho, encoding='utf-8'))['notas']}
    os.makedirs(a.saida, exist_ok=True)
    nome = re.sub(r'[^\w\-]+', '_', deck.split('::')[-1]).strip('_') or 'FlashMed'

    modelo = genanki.Model(MODELO_ID, 'FlashMed Básico',
        fields=[{'name': 'Frente'}, {'name': 'Verso'}, {'name': 'Comentário'}],
        templates=[{'name': 'Card 1', 'qfmt': '{{Frente}}', 'afmt': '{{FrontSide}}<hr id=answer>{{Verso}}'}],
        css='.card { font-family: Arial; font-size: 20px; text-align: center; color: black; background-color: white; }\n'
            '.nightMode.card, .night_mode .card { color: white; background-color: #2f2f31; }')
    pacote_deck = genanki.Deck(int(hashlib.sha1(deck.encode()).hexdigest()[:8], 16), deck)
    midia = set(); atualizar = collections.defaultdict(list); linhas = []; avisos = []
    vistos = collections.Counter()

    def nota_original(orig):
        """Card de fonte sem GUID que fica como está (HTML original preservado)."""
        cmp = list(orig['campos'].values())
        for v in cmp:
            midia.update(re.findall(r'<img[^>]*src="([^"]+)"', v))
        return genanki.Note(model=modelo, fields=[cmp[0], cmp[1] if len(cmp) > 1 else '', ' / '.join(cmp[2:])],
                            tags=list(dict.fromkeys(orig['tags'] + tags_deck)), guid=genanki.guid_for(chave, f'origem.{orig["n"]}.0'))

    for j, c in enumerate(D['cards'], 1):
        acao = c.get('acao', 'novo')
        if acao not in ACOES:
            raise SystemExit(f'card {j}: ação "{acao}" inválida (use {sorted(ACOES)})')
        origem = c.get('origem')
        orig = fonte.get(origem) if origem is not None else None
        if origem is not None and orig is None:
            raise SystemExit(f'card {j}: origem {origem} não existe na fonte')
        if acao != 'excluir' and acao != 'manter' and not c.get('frente'):
            raise SystemExit(f'card {j}: falta a frente')
        for av in avisos_de_estilo(c):
            avisos.append(f'card {j} ("{uma_linha(c.get("frente"), 60)}"): {av}')
        k = vistos[origem] if origem is not None else 0
        if origem is not None:
            vistos[origem] += 1
        tags = tags_deck + [t.replace(' ', '_') for t in c.get('tags', [])]
        linha = dict(j=j, origem=origem, acao=acao, motivo=c.get('motivo', ''), frente=c.get('frente', ''), verso=c.get('verso', ''),
                     antes_f=orig['frente'] if orig else '', antes_v=orig['verso'] if orig else '', parte=k)

        # 1) card que JÁ ESTÁ no Anki (fonte com GUID), 1ª parte: atualizar pelo GUID
        if orig and orig.get('guid') and k == 0 and acao != 'novo':
            if acao == 'manter':
                linhas.append(linha); continue
            campos = list(orig['campos'].values())
            if acao in ('editar', 'corrigir'):
                campos[0] = to_html(c['frente'], midia)
                if len(campos) > 1:
                    campos[1] = to_html(c.get('verso', ''), midia)
            extra = ['flashmed::excluir'] if acao == 'excluir' else ['flashmed::editado'] + (['flashmed::corrigido'] if acao == 'corrigir' else [])
            atualizar[orig['tipo'] or 'Básico'].append([orig['guid']] + campos + [' '.join(dict.fromkeys(orig['tags'] + tags + extra))])
            linhas.append(linha); continue
        if acao == 'excluir' or (acao == 'manter' and not orig):
            linhas.append(linha); continue
        if acao == 'manter':   # fonte sem GUID (CSV): o card entra igual ao original
            pacote_deck.add_note(nota_original(orig))
            linhas.append(linha); continue

        # 2) nota nova no .apkg (card novo, parte extra de uma divisão, ou fonte sem GUID)
        if acao == 'novo':
            extra = ['fonte::flashmed', 'lacuna']
        else:
            extra = ['flashmed::editado'] + (['flashmed::corrigido'] if acao == 'corrigir' else [])
        id_card = c.get('id') or (f'origem.{origem}.{k}' if origem is not None else 'novo:' + limpar_html(c['frente']))
        comentario = c.get('comentario', '')
        if orig and not comentario:
            comentario = '<b>Original</b><br>' + html.escape(orig['frente']) + '<hr>' + html.escape(orig['verso']).replace('\n', '<br>')
        nota = genanki.Note(model=modelo, fields=[to_html(c['frente'], midia), to_html(c.get('verso', ''), midia), comentario],
                            tags=list(dict.fromkeys(tags + extra)), guid=genanki.guid_for(chave, id_card))
        pacote_deck.add_note(nota)
        if orig and orig.get('guid') and k > 0:
            linha['acao'] = acao + ' (parte nova)'
        linhas.append(linha)

    # fonte sem GUID: cards sem decisão entram como estão (num CSV, sem isso eles sumiriam)
    citados = {l['origem'] for l in linhas if l['origem'] is not None}
    for n, orig in fonte.items():
        if n not in citados and not orig.get('guid'):
            pacote_deck.add_note(nota_original(orig))

    # mídia local
    arquivos = []
    for src in sorted(midia):
        if re.match(r'https?://', src):
            continue
        for pasta in [a.midia, base, os.path.dirname(os.path.abspath(a.decisoes))]:
            if pasta and os.path.exists(os.path.join(pasta, src)):
                arquivos.append(os.path.join(pasta, src)); break
            if pasta and os.path.exists(os.path.join(pasta, os.path.basename(src))):
                arquivos.append(os.path.join(pasta, os.path.basename(src))); break
        else:
            avisos.append(f'imagem não encontrada: {src} (use --midia PASTA)')

    saidas = []
    if pacote_deck.notes:
        p = os.path.join(a.saida, nome + '.apkg')
        genanki.Package(pacote_deck, media_files=arquivos).write_to_file(p); saidas.append(p)
    for tipo, rows in atualizar.items():
        sufixo = re.sub(r'[^\w\-]+', '_', tipo).strip('_')
        p = os.path.join(a.saida, f'{nome}_atualizar_{sufixo}.txt')
        with open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(f'#separator:tab\n#html:true\n#notetype:{tipo}\n#deck:{deck}\n#guid column:1\n#tags column:{len(rows[0])}\n')
            csv.writer(f, delimiter='\t', lineterminator='\n').writerows(
                [[re.sub(r'[\t\r\n]+', ' ', x) for x in r] for r in rows])
        saidas.append(p)

    # relatório
    cont = collections.Counter(l['acao'].split(' ')[0] for l in linhas)
    n_fonte = len(fonte)
    sem_mudanca = n_fonte - len(citados) + cont['manter']
    exc = collections.Counter(l['motivo'] for l in linhas if l['acao'] == 'excluir')
    origens_excluidas = {l['origem'] for l in linhas if l['acao'] == 'excluir' and l['origem'] is not None}
    partes_extras = sum(1 for l in linhas if l['origem'] is not None and l['parte'] > 0 and l['acao'] != 'excluir')
    ativos = n_fonte - len(origens_excluidas) + partes_extras + cont['novo']
    R = [f'# Alterações: {deck}', '',
         f'**{n_fonte} cards na fonte → {ativos} ativos** '
         f'({sem_mudanca} sem mudança, {cont["editar"]} editados, {cont["corrigir"]} corrigidos, '
         f'{cont["excluir"]} excluídos, {cont["novo"]} novos).', '']
    if saidas:
        R += ['## Arquivos', ''] + [f'- `{os.path.basename(s)}`' for s in saidas] + ['']
    if atualizar:
        R += ['Os arquivos `_atualizar_` mudam cards que já estão no Anki: **Arquivo > Importar**, com "Atualizar notas existentes". '
              'Os excluídos ganham a etiqueta `flashmed::excluir`: busque `tag:flashmed::excluir` e suspenda ou apague.', '']
    if exc:
        R += ['## Excluídos por motivo', '', '| Motivo | Cards |', '|---|---|'] + [f'| {m or "—"} | {q} |' for m, q in exc.most_common()] + ['']
    for titulo, filtro in [('Corrigidos', 'corrigir'), ('Editados', 'editar'), ('Novos', 'novo')]:
        sel = [l for l in linhas if l['acao'].startswith(filtro)]
        if not sel:
            continue
        R += [f'## {titulo} ({len(sel)})', '']
        if filtro == 'novo':
            R += ['| Frente | Verso | Motivo |', '|---|---|---|'] + [f'| {uma_linha(l["frente"])} | {uma_linha(l["verso"])} | {l["motivo"]} |' for l in sel]
        else:
            R += ['| Nº | Antes | Depois | Motivo |', '|---|---|---|---|'] + [
                f'| {l["origem"] if l["origem"] is not None else "—"}{"." + str(l["parte"] + 1) if l["parte"] else ""} | '
                f'{uma_linha(l["antes_f"] + " → " + l["antes_v"]) if not l["parte"] else "(divisão)"} | '
                f'**{uma_linha(l["frente"], 120)}** → {uma_linha(l["verso"])} | {l["motivo"]} |' for l in sel]
        R.append('')
    sel = [l for l in linhas if l['acao'] == 'excluir']
    if sel:
        R += [f'## Lista dos excluídos ({len(sel)})', '', '| Nº | Card original | Motivo |', '|---|---|---|'] + [
            f'| {l["origem"]} | {uma_linha(l["antes_f"] + " → " + l["antes_v"], 160)} | {l["motivo"]} |' for l in sel] + ['']
    if avisos:
        R += ['## Avisos', ''] + [f'- {x}' for x in avisos] + ['']
    p = os.path.join(a.saida, f'ALTERACOES_{nome}.md')
    open(p, 'w', encoding='utf-8').write('\n'.join(R)); saidas.append(p)
    print('\n'.join(['ok:'] + [f'  {s}' for s in saidas]))
    print(f'  {n_fonte} na fonte → {ativos} ativos | editados {cont["editar"]} | corrigidos {cont["corrigir"]} | '
          f'excluídos {cont["excluir"]} | novos {cont["novo"]}')
    for x in avisos:
        print('  AVISO:', x)


if __name__ == '__main__':
    main()
