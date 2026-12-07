"""Instala as skills do FlashMed no Claude Code, no Codex e no Antigravity.

  python instalar.py                      # instala para o seu usuário em todos os agentes encontrados
  python instalar.py --agente claude      # só um (claude, codex, antigravity); pode repetir
  python instalar.py --projeto PASTA      # instala só dentro de um projeto (.claude/skills e .agents/skills)
  python instalar.py --remover            # remove as skills do FlashMed dos mesmos lugares
  python instalar.py --deps               # também instala as dependências Python (genanki, zstandard)

Destinos para o usuário:
  Claude Code  ~/.claude/skills/
  Codex        ~/.agents/skills/
  Antigravity  ~/.gemini/config/skills/  (e ~/.gemini/antigravity/skills/, se essa pasta antiga existir)"""
import argparse, os, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.expanduser('~')
USUARIO = {
    'claude': [os.path.join(CASA, '.claude', 'skills')],
    'codex': [os.path.join(CASA, '.agents', 'skills')],
    'antigravity': [os.path.join(CASA, '.gemini', 'config', 'skills'), os.path.join(CASA, '.gemini', 'antigravity', 'skills')],
}
SINAL = {'claude': '.claude', 'codex': '.codex', 'antigravity': '.gemini'}   # pasta que indica que o agente existe


def skills():
    base = os.path.join(RAIZ, 'skills')
    return sorted(d for d in os.listdir(base) if os.path.isfile(os.path.join(base, d, 'SKILL.md')))


def destinos(a):
    if a.projeto:
        p = os.path.abspath(a.projeto)
        return [os.path.join(p, '.claude', 'skills'), os.path.join(p, '.agents', 'skills')]
    escolhidos = a.agente or [k for k in USUARIO if os.path.isdir(os.path.join(CASA, SINAL[k]))] or list(USUARIO)
    out = []
    for k in escolhidos:
        for i, d in enumerate(USUARIO[k]):
            if i == 0 or os.path.isdir(os.path.dirname(d)):   # pasta antiga do Antigravity só se já existir
                out.append(d)
    return list(dict.fromkeys(out))


def main():
    ap = argparse.ArgumentParser(description='Instala as skills do FlashMed.')
    ap.add_argument('--agente', action='append', choices=list(USUARIO))
    ap.add_argument('--projeto'); ap.add_argument('--remover', action='store_true'); ap.add_argument('--deps', action='store_true')
    a = ap.parse_args()
    sync = os.path.join(RAIZ, 'ferramentas', 'sincronizar.py')
    if os.path.exists(sync) and not a.remover:
        subprocess.run([sys.executable, sync], check=True, stdout=subprocess.DEVNULL)
    for destino in destinos(a):
        for s in skills():
            alvo = os.path.join(destino, s)
            if os.path.exists(alvo):
                shutil.rmtree(alvo)
            if not a.remover:
                shutil.copytree(os.path.join(RAIZ, 'skills', s), alvo, ignore=shutil.ignore_patterns('__pycache__'))
        print(('removidas de ' if a.remover else 'instaladas em ') + destino)
    if a.deps and not a.remover:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', os.path.join(RAIZ, 'requirements.txt')], check=True)
    if not a.remover:
        print('Pronto. Reinicie o agente (ou abra uma conversa nova) para ele enxergar as skills.')


if __name__ == '__main__':
    main()
