"""Lê um deck e salva as notas em JSON para análise.
Uso: python ler_deck.py <deck.apkg|.colpkg|.csv|.tsv|.txt> <saida.json> [--midia PASTA] [--deck "Nome::Do::Deck"]

Cada nota vira: n (número de ordem), guid, deck, tipo, campos (HTML original), frente, verso, extra (texto limpo),
tags, imagens, cloze. --midia extrai as imagens usadas; --deck filtra um deck (e seus subdecks)."""
import argparse, collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flashmed_comum import ler_deck


def main():
    p = argparse.ArgumentParser()
    p.add_argument('entrada'); p.add_argument('saida')
    p.add_argument('--midia'); p.add_argument('--deck')
    a = p.parse_args()
    notas = ler_deck(a.entrada, a.midia, a.deck)
    json.dump(dict(fonte=os.path.abspath(a.entrada), notas=notas), open(a.saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(notas)} notas → {a.saida}')
    for nome, qtd in collections.Counter(x['deck'] or '(sem deck)' for x in notas).most_common(15):
        print(f'  deck  {qtd:5}  {nome}')
    for nome, qtd in collections.Counter(x['tipo'] or '(sem tipo)' for x in notas).most_common(5):
        print(f'  tipo  {qtd:5}  {nome}')
    print(f'  cloze: {sum(x["cloze"] for x in notas)} | com imagem: {sum(bool(x["imagens"]) for x in notas)} | com GUID: {sum(bool(x["guid"]) for x in notas)}')


if __name__ == '__main__':
    main()
