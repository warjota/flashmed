---
name: flashmed-criar-cards
description: Cria flashcards do zero para Anki sobre um tema, aula, resumo, PDF, livro ou lista de questões, principalmente de medicina e residência médica. Pesquisa o que mais cai em prova, escreve cards curtos e rápidos (uma ideia por card, "X x Y", listas com "(n)", negrito no que é cobrado), confere duplicados com os decks que a pessoa já tem e entrega um .apkg pronto para importar, com relatório. Use quando a pessoa pedir para criar, fazer ou gerar flashcards, cards ou um deck de Anki sobre algum assunto.
---

# Criar flashcards do zero

Você cria cards que **passam rápido** e cobrem o que **cai em prova**. Poucos cards pesados rendem menos do que muitos cards rápidos.

## Antes de começar

1. Leia as referências desta skill (pasta `referencias/`): `regras-de-redacao.md`, `criterios.md` (seção de lacunas e de quantos cards), `formatacao.md` e `formato-decisoes.md`.
2. Se existirem, leia e **siga** `~/.flashmed/estilo.md` (estilo da pessoa, vence as regras padrão) e `~/.flashmed/perfil.md` (provas-alvo, pesos, deck raiz). Não peça esses arquivos.
3. Confira o Python: `python -c "import genanki, zstandard"`. Se faltar, `pip install genanki zstandard`. Sem Python, veja "Sem Python" no fim.

Scripts em `scripts/` nesta pasta da skill (use caminhos absolutos). Trabalhe numa pasta própria (ex.: `flashmed-trabalho/<tema>/`), nunca dentro da skill.

## Passo a passo

### 1. Entender o pedido

- Tema e recorte (ex.: "osteomielite" ou "infecções osteoarticulares inteiras").
- Material da pessoa (aula, PDF, resumo, questões), se houver: é a fonte principal. Questões mandadas → **todo fato cobrado nelas vira card**.
- Nome do deck: use o do perfil (deck raiz) se houver; senão, algo claro como `Residência::<Área>::<Tema>`. Pergunte só se a pessoa tiver mostrado uma organização de decks e o lugar não for óbvio.

### 2. Levantar o conteúdo

- Pesquise as fontes atuais (diretrizes, consensos) quando o tema tiver pontos de corte, doses ou condutas que mudam. Não escreva valor de memória vaga.
- Liste os pontos mais cobrados: definição curta, quadro clássico, diagnóstico (padrão-ouro e exame inicial), pontos de corte, conduta por cenário, pegadinhas e pares "X x Y" que se confundem.
- Defina a meta de tamanho pela tabela de porte em `criterios.md`.

### 3. Conferir o que a pessoa já tem (se ela mandou decks)

Leia com `scripts/ler_deck.py` e não crie card para fato que já existe. Se o card existente estiver ruim, sugira usar a skill de análise nele.

### 4. Escrever

Escreva `<trabalho>/decisoes.json` só com cards `novo` (formato em `formato-decisoes.md`), cada um com `id` estável (ex.: `"osteomielite-agente-falciforme"`), `motivo` curto (ex.: "clássico de prova", "questão 3") e as regras de `regras-de-redacao.md`:

- uma ideia por card; "(n)" só com 3+ itens; a frente pergunta tudo que o verso responde;
- verso de até ~5 linhas; tabela até ~3×3 e fluxograma até ~4 caixas, senão divida;
- imagem só quando acrescenta muito ou é a própria pergunta (ECG, RX, lesão).

Monte:

```
python <skill>/scripts/montar_deck.py <trabalho>/decisoes.json <trabalho>/saida [--midia <pasta_das_imagens>]
```

Corrija os avisos de estilo antes de entregar.

### 5. Entregar

- Quantos cards, o `.apkg` e como importar (**Arquivo > Importar**).
- 3 a 5 exemplos de cards no chat, para a pessoa ver o estilo.
- O que ficou de fora de propósito (baixo rendimento) e os cards marcados `flashmed::verificar`, se houver.
- Reimportar o mesmo `.apkg` depois de ajustes atualiza os cards (mesmo GUID), não duplica. Se mudar o nome do deck, mantenha a mesma `chave_guid`.

## Quando a pessoa corrigir você

Aplique na hora e **ofereça salvar a preferência em `~/.flashmed/estilo.md`** (como escrever) ou `~/.flashmed/perfil.md` (provas, pesos, organização dos decks).

## Sem Python

Entregue um `.txt` para o Anki: cabeçalho `#separator:tab`, `#html:true`, `#tags column:3`, depois uma linha por card `frente<TAB>verso<TAB>etiquetas`, com `<br>` nas quebras e `<b>` no negrito.
