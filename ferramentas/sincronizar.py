"""Copia compartilhado/scripts e compartilhado/referencias para dentro de cada skill.
Cada skill precisa ser autocontida (o agente só enxerga a pasta dela). Edite sempre em compartilhado/ e rode:
  python ferramentas/sincronizar.py            # copia
  python ferramentas/sincronizar.py --conferir # só confere (falha se alguma cópia estiver desatualizada)"""
import filecmp, os, shutil, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARES = [('compartilhado/scripts', 'scripts'), ('compartilhado/referencias', 'referencias')]


def main():
    conferir = '--conferir' in sys.argv
    skills = sorted(d for d in os.listdir(os.path.join(RAIZ, 'skills')) if os.path.isdir(os.path.join(RAIZ, 'skills', d)))
    diferentes = []
    for s in skills:
        for origem, destino in PARES:
            o = os.path.join(RAIZ, origem); d = os.path.join(RAIZ, 'skills', s, destino)
            for nome in sorted(os.listdir(o)):
                if nome == '__pycache__':
                    continue
                a, b = os.path.join(o, nome), os.path.join(d, nome)
                if not os.path.exists(b) or not filecmp.cmp(a, b, shallow=False):
                    diferentes.append(os.path.relpath(b, RAIZ))
                    if not conferir:
                        os.makedirs(d, exist_ok=True); shutil.copy2(a, b)
            if os.path.isdir(d):   # remove cópias de arquivos que saíram de compartilhado/
                for nome in os.listdir(d):
                    if nome != '__pycache__' and not os.path.exists(os.path.join(o, nome)):
                        diferentes.append(os.path.relpath(os.path.join(d, nome), RAIZ) + ' (sobra)')
                        if not conferir:
                            os.remove(os.path.join(d, nome))
    if conferir and diferentes:
        print('Desatualizado:\n  ' + '\n  '.join(diferentes)); sys.exit(1)
    print(('Atualizado:\n  ' + '\n  '.join(diferentes)) if diferentes else 'Tudo em dia.')


if __name__ == '__main__':
    main()
