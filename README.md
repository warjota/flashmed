# FlashMed: skills de flashcards para Anki

Três skills para agentes de IA (Claude Code, Codex e Antigravity) que criam e editam flashcards de Anki, pensadas para quem estuda para provas de medicina e residência. Funcionam com qualquer tema.

| Skill | O que faz |
|---|---|
| `flashmed-analisar-deck` | Recebe um deck (`.apkg`, `.colpkg`, CSV, TSV, TXT ou cards colados) e o enxuga: exclui duplicados e cards fracos com motivo, corrige erros, divide cards longos e cria cards para as lacunas. Se você mandar questões ou uma trilha de prova, confere se cada fato cobrado tem card |
| `flashmed-criar-cards` | Cria um deck do zero sobre um tema, uma aula, um PDF ou uma lista de questões |
| `flashmed-aprender-deck` | Lê um deck seu (de preferência o original e a versão que você editou) e salva o seu estilo em `~/.flashmed/estilo.md`. As outras duas skills passam a seguir esse estilo |

As skills disparam sozinhas quando você pede algo como "analisa esse deck", "faz flashcards de asma" ou "aprende como eu faço meus cards".

## Como os cards ficam

O padrão é **card que passa rápido**: uma ideia por card, frente que pergunta tudo o que o verso responde, "(n)" quando a resposta é uma lista de 3 ou mais itens, "X x Y" para o que se confunde, negrito no que cai em prova, verso de até ~5 linhas. Tabela e fluxograma só pequenos; grandes viram vários cards. As regras completas estão em [`compartilhado/referencias/regras-de-redacao.md`](compartilhado/referencias/regras-de-redacao.md).

Se o seu estilo é outro, use `flashmed-aprender-deck` uma vez, ou só diga ao agente o que prefere e aceite salvar.

## O que você recebe

- `<Tema>.apkg`: cards novos (e o deck inteiro, se a fonte era um CSV que ainda não está no Anki).
- `<Tema>_atualizar_<tipo>.txt`: mudanças em cards que **já estão no seu Anki**. Importe em **Arquivo > Importar**: o Anki acha cada nota pelo identificador (GUID) e atualiza o texto **sem perder o histórico de revisões**. Os cards excluídos ganham a etiqueta `flashmed::excluir`, para você suspender ou apagar.
- `ALTERACOES_<Tema>.md`: relatório antes → depois, com o motivo de cada exclusão, correção e card novo.

## Instalar

Precisa de Python 3.9+.

```bash
git clone https://github.com/warjota/flashmed.git
cd flashmed
python instalar.py --deps
```

Isso instala as dependências (`genanki`, `zstandard`) e copia as skills para cada agente encontrado no computador:

| Agente | Pasta |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| Antigravity | `~/.gemini/config/skills/` (e `~/.gemini/antigravity/skills/`, se existir) |

Outras opções:

```bash
python instalar.py --agente codex           # só um agente (claude, codex, antigravity)
python instalar.py --projeto ~/meu-projeto  # só dentro de um projeto (.claude/skills e .agents/skills)
python instalar.py --remover                # desinstalar
```

Abra uma conversa nova no agente depois de instalar.

## Personalizar (opcional)

Tudo é opcional. Sem esses arquivos, as skills usam as regras padrão e pesquisa.

- `~/.flashmed/estilo.md`: como você gosta dos cards. Criado pela `flashmed-aprender-deck` ou à mão.
- `~/.flashmed/perfil.md`: provas que você vai fazer, especialidade, temas que mais caem para você, nome do deck raiz. Exemplo:

```markdown
# Meu perfil
- Provas-alvo: ENARE, USP-SP
- Especialidade: clínica médica
- Deck raiz: Residência::
- Temas que mais caem nas minhas provas: diabetes, SCA, sepse
```

## Usar os scripts sem agente

Os scripts ficam em `compartilhado/scripts/` (cada skill leva uma cópia):

```bash
python ler_deck.py meu_deck.apkg notas.json --midia midia/        # deck → JSON legível
python montar_deck.py decisoes.json saida/ --midia midia/          # decisões → .apkg + atualização + relatório
python comparar_decks.py editado.apkg --original original.csv     # estatísticas de estilo
```

O formato do `decisoes.json` está em [`compartilhado/referencias/formato-decisoes.md`](compartilhado/referencias/formato-decisoes.md).

## Contribuir

Edite sempre em `compartilhado/` e rode `python ferramentas/sincronizar.py` para atualizar as cópias dentro de cada skill (cada skill precisa ser autocontida).

**Não envie decks nem cards de cursos ao repositório**: esse conteúdo tem direitos autorais.

## Aviso

Os cards gerados por IA podem ter erros. Confira condutas, doses e pontos de corte nas diretrizes atuais. Isto não substitui material de estudo nem orientação médica.

Licença MIT.
