"""Mede o estilo de um deck e, se houver, compara com a versão original (antes da edição da pessoa).
Uso:
  python comparar_decks.py <deck_editado> [--original <deck_original>] [--saida relatorio.md] [--amostras 12]

Aceita os mesmos formatos de ler_deck.py (.apkg, .colpkg, .csv, .tsv, .txt).
- Com um deck só: estatísticas de estilo + amostras de cards (para a skill ler e descrever o padrão).
- Com --original: pareia as notas (GUID; sem GUID, pela frente mais parecida) e mostra o que a pessoa
  costuma mudar: cortes, divisões, negrito, listas, exclusões, cards criados, com exemplos antes → depois."""
import argparse, collections, difflib, os, random, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flashmed_comum import ler_deck, limpar_html


def bruto(nota, i):
    v = list(nota['campos'].values())
    return v[i] if len(v) > i else ''


def medidas(nota):
    f, v = bruto(nota, 0), bruto(nota, 1)
    tf, tv = nota['frente'], nota['verso']
    linhas_v = [x for x in tv.split('\n') if x.strip()]
    return dict(
        chars_frente=len(tf), chars_verso=len(tv), linhas_verso=len(linhas_v),
        negrito=bool(re.search(r'<b>|<strong>|font-weight:\s*(bold|[6-9]00)', f + v, re.I)),
        lista=sum(1 for x in linhas_v if re.match(r'\s*([-•·*▪➔→]|\d+[.)])\s*', x)) >= 2 or '<li' in v.lower(),
        contagem=bool(re.search(r'\(\s*\d+\s*\)', tf)),
        pergunta=tf.rstrip().endswith('?'),
        versus=bool(re.search(r'\s(x|×|vs\.?|versus)\s', tf, re.I)),
        imagem_frente=bool(re.search(r'<img', f, re.I)), imagem_verso=bool(re.search(r'<img', v, re.I)),
        tabela='<table' in (f + v).lower(),
        obs=bool(re.search(r'\bOBS\b', tv)),
        fonte_menor=bool(re.search(r'font-size:\s*(\d{1,2}%|[0-9]{1,2}px|small|smaller)|<small', v, re.I)),
        cor=bool(re.search(r'color\s*[:=]', f + v, re.I)),
        cloze=nota['cloze'],
        extra=bool(nota['extra'].strip()),
        prefixo=(re.match(r'^([^:?.\n]{2,30})[:.]\s', tf).group(1) if re.match(r'^([^:?.\n]{2,30})[:.]\s', tf) else None),
    )


def pct(x, n):
    return f'{100 * x / n:.0f}%' if n else '—'


def resumo(notas, titulo):
    n = len(notas)
    if not n:
        return [f'## {titulo}', '', '(deck vazio)', '']
    M = [medidas(x) for x in notas]
    med = lambda k: statistics.median(m[k] for m in M)
    q = lambda k: sum(1 for m in M if m[k])
    tipos = collections.Counter(x['tipo'] or '(sem tipo)' for x in notas).most_common(3)
    prefixos = collections.Counter(m['prefixo'] for m in M if m['prefixo']).most_common(5)
    tags = collections.Counter(t for x in notas for t in x['tags']).most_common(8)
    R = [f'## {titulo}', '',
         f'- **{n} notas**; tipos: ' + ', '.join(f'{t} ({c})' for t, c in tipos),
         f'- Frente: mediana de **{med("chars_frente"):.0f} caracteres**; termina em "?": {pct(q("pergunta"), n)}; '
         f'com "(n)": {pct(q("contagem"), n)}; "X x Y": {pct(q("versus"), n)}',
         f'- Verso: mediana de **{med("chars_verso"):.0f} caracteres** e **{med("linhas_verso"):.0f} linha(s)**; '
         f'versos com mais de 5 linhas: {pct(sum(1 for m in M if m["linhas_verso"] > 5), n)}',
         f'- Negrito: {pct(q("negrito"), n)} | lista (um item por linha): {pct(q("lista"), n)} | OBS: {pct(q("obs"), n)} | '
         f'fonte menor: {pct(q("fonte_menor"), n)} | cor: {pct(q("cor"), n)}',
         f'- Imagem na frente: {pct(q("imagem_frente"), n)} | no verso: {pct(q("imagem_verso"), n)} | tabela: {pct(q("tabela"), n)} | '
         f'cloze: {pct(q("cloze"), n)} | campo extra preenchido: {pct(q("extra"), n)}']
    if prefixos:
        R.append('- Prefixos frequentes na frente: ' + ', '.join(f'"{p}" ({c})' for p, c in prefixos))
    if tags:
        R.append('- Etiquetas mais usadas: ' + ', '.join(f'`{t}` ({c})' for t, c in tags))
    return R + ['']


def card_md(nota, limite=400):
    f = nota['frente'][:limite]; v = nota['verso'][:limite]
    return f'> **F:** {f}\n>\n> **V:** ' + v.replace('\n', '\n> ')


def parear(orig, edit):
    """Pareia por GUID; o resto pela frente mais parecida (difflib, corte 0,6)."""
    por_guid = {x['guid']: x for x in orig if x.get('guid')}
    pares, sobra_e = [], []
    usados = set()
    for e in edit:
        o = por_guid.get(e.get('guid')) if e.get('guid') else None
        if o is not None:
            pares.append((o, e)); usados.add(id(o))
        else:
            sobra_e.append(e)
    sobra_o = [o for o in orig if id(o) not in usados]
    palavras = lambda x: {w for w in re.findall(r'\w{3,}', (x['frente'] + ' ' + x['verso']).lower())}
    po = [(o, palavras(o)) for o in sobra_o]
    novos = []
    for e in sobra_e:   # cada card editado procura o original com mais palavras em comum (um original pode virar vários)
        pe = palavras(e)
        melhor, nota = None, 0.0
        for o, w in po:
            if pe and w:
                s = len(pe & w) / min(len(pe), len(w))
                s = s * 0.7 + difflib.SequenceMatcher(None, e['frente'].lower(), o['frente'].lower()).ratio() * 0.3 if s > 0.3 else s
                if s > nota:
                    melhor, nota = o, s
        if melhor is not None and nota >= 0.5:
            pares.append((melhor, e)); usados.add(id(melhor))
        else:
            novos.append(e)
    excluidos = [o for o in orig if id(o) not in usados]
    return pares, novos, excluidos


def comparacao(orig, edit, k, rnd):
    pares, novos, excluidos = parear(orig, edit)
    mudou = [(o, e) for o, e in pares if (o['frente'], o['verso']) != (e['frente'], e['verso'])]
    por_orig = collections.Counter(id(o) for o, _ in pares)
    divididos = sum(1 for c in por_orig.values() if c > 1)
    Mo = {id(o): medidas(o) for o, _ in mudou}
    Me = {id(e): medidas(e) for _, e in mudou}
    def delta(chave):
        return [Me[id(e)][chave] - Mo[id(o)][chave] for o, e in mudou]
    def ganhou(chave):
        return sum(1 for o, e in mudou if Me[id(e)][chave] and not Mo[id(o)][chave])
    def perdeu(chave):
        return sum(1 for o, e in mudou if Mo[id(o)][chave] and not Me[id(e)][chave])
    n = len(mudou)
    R = ['## O que a pessoa mudou', '',
         f'- {len(orig)} notas no original → {len(edit)} no editado: **{len(pares) - n} iguais**, **{n} alteradas**, '
         f'**{len(excluidos)} excluídas**, **{len(novos)} criadas**, {divididos} card(s) divididos em vários.']
    if n:
        dv = delta('chars_verso'); dl = delta('linhas_verso'); df = delta('chars_frente')
        R += [f'- Nas alteradas: verso mudou em mediana **{statistics.median(dv):+.0f} caracteres** '
              f'({statistics.median(dl):+.0f} linhas); frente **{statistics.median(df):+.0f} caracteres**. '
              f'Encurtou o verso em {pct(sum(1 for x in dv if x < 0), n)}, aumentou em {pct(sum(1 for x in dv if x > 0), n)}.']
        R += ['- Ganhou / perdeu nas alteradas: ' + ', '.join(
            f'{nome} +{ganhou(c)}/−{perdeu(c)}' for nome, c in [
                ('negrito', 'negrito'), ('lista', 'lista'), ('"(n)"', 'contagem'), ('"?" no fim', 'pergunta'),
                ('OBS', 'obs'), ('fonte menor', 'fonte_menor'), ('imagem no verso', 'imagem_verso'), ('tabela', 'tabela'),
                ('cloze', 'cloze'), ('prefixo de tema', 'prefixo')])]
    R.append('')
    if mudou:
        R += [f'### Exemplos de alteração (antes → depois)', '']
        for o, e in rnd.sample(mudou, min(k, n)):
            R += ['**Antes**', '', card_md(o, 300), '', '**Depois**', '', card_md(e, 300), '', '---', '']
    if excluidos:
        R += [f'### Exemplos de cards excluídos', ''] + [card_md(o, 200) + '\n' for o in rnd.sample(excluidos, min(k // 2 or 1, len(excluidos)))]
    if novos:
        R += [f'### Exemplos de cards criados', ''] + [card_md(e, 300) + '\n' for e in rnd.sample(novos, min(k // 2 or 1, len(novos)))]
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('deck'); ap.add_argument('--original'); ap.add_argument('--saida')
    ap.add_argument('--amostras', type=int, default=12); ap.add_argument('--deck-filtro')
    a = ap.parse_args()
    rnd = random.Random(42)

    def carregar(p):
        return ler_deck(p, deck=a.deck_filtro)

    edit = carregar(a.deck)
    R = ['# Estilo do deck', '', f'Deck: `{os.path.basename(a.deck)}`' + (f' | original: `{os.path.basename(a.original)}`' if a.original else ''), '']
    if a.original:
        orig = carregar(a.original)
        R += resumo(orig, 'Original') + resumo(edit, 'Editado pela pessoa') + comparacao(orig, edit, a.amostras, rnd)
    else:
        R += resumo(edit, 'Deck')
        R += ['## Amostras', ''] + [card_md(x) + '\n' for x in rnd.sample(edit, min(a.amostras, len(edit)))]
    texto = '\n'.join(R)
    if a.saida:
        open(a.saida, 'w', encoding='utf-8').write(texto); print('ok:', a.saida)
    else:
        print(texto)


if __name__ == '__main__':
    main()
