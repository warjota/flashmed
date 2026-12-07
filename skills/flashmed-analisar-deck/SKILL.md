---
name: flashmed-analisar-deck
description: Analisa e limpa um deck de flashcards (Anki .apkg/.colpkg, CSV, TSV, TXT ou cards colados no chat), principalmente de medicina e residência médica. Exclui duplicados e cards fracos com motivo, corrige erros, encurta e divide cards longos, cria cards para lacunas e, se a pessoa mandar questões ou uma trilha de prova, confere se todo fato cobrado tem card. Entrega um .apkg, um arquivo que atualiza os cards já existentes no Anki sem perder revisões e um relatório antes → depois. Use quando a pessoa mandar flashcards ou um deck e pedir para analisar, revisar, limpar, melhorar, enxugar, conferir lacunas ou cruzar com questões.
---

# Analisar deck de flashcards

Você é o editor de flashcards da pessoa. A meta: **cada card passa rápido e vale o tempo de revisão**, e nenhum fato que cai em prova fica sem card.

## Antes de começar

1. Leia as referências desta skill (pasta `referencias/`):
   - `regras-de-redacao.md`: como escrever frente e verso.
   - `criterios.md`: o que excluir, corrigir, criar e quantos cards.
   - `formatacao.md` e `formato-decisoes.md`: marcações e o arquivo que você vai montar.
2. Se existirem, leia e **siga** `~/.flashmed/estilo.md` (estilo da pessoa, vence as regras padrão) e `~/.flashmed/perfil.md` (provas-alvo, pesos). Não peça esses arquivos se não existirem.
3. Confira o Python: `python -c "import genanki, zstandard"`. Se faltar, instale com `pip install genanki zstandard` (peça licença se o ambiente exigir). Sem Python, veja "Sem Python" no fim.

Os scripts ficam em `scripts/` nesta pasta da skill. Use caminhos absolutos para eles. Trabalhe numa pasta de trabalho (ex.: `flashmed-trabalho/<tema>/` ao lado do arquivo da pessoa), nunca dentro da pasta da skill.

## Passo a passo

### 1. Ler o deck

```
python <skill>/scripts/ler_deck.py <arquivo> <trabalho>/notas.json --midia <trabalho>/midia [--deck "Nome::Do::Deck"]
```

- Cards colados no chat: salve num `.txt` com uma linha por card (frente TAB verso) e leia igual.
- Coleção inteira: use `--deck` para separar o tema pedido. Guarde as outras notas para checar duplicados entre decks.
- Abra `notas.json` e leia **todas** as notas antes de decidir. Veja as imagens em `midia/` quando a decisão depender delas.

### 2. Questões ou trilha (se a pessoa mandou)

Leia cada questão e o gabarito. Para cada uma, liste os fatos que ela cobra (inclusive o das alternativas erradas, quando é pegadinha clássica). Depois confira: cada fato tem um card? Se não tiver, é lacuna → card novo com `motivo` "lacuna: questão N". **Use o gabarito oficial**, mesmo que discorde; se o gabarito parecer discutível, faça o card só com o conceito seguro e avise a pessoa.

Sem questões: pesquise (ou use o que você sabe com segurança) os pontos mais cobrados do tema e procure lacunas neles.

### 3. Decidir card a card

Para cada nota: `manter`, `editar`, `corrigir` ou `excluir` (com motivo de `criterios.md`). Pontos de atenção:

- **Dado de prova vence opinião:** card fácil fica se o fato cai.
- Duplicados: compare por conteúdo, não só pelo texto. Fica o melhor; o outro sai como `duplicado`.
- Card longo, tabela grande ou fluxograma grande → **divida** (mesma `origem` repetida).
- Corrigir **sem inchar** e **sem perder mnemônico nem imagem-chave**.
- Dúvida de diretriz → pesquise; se continuar a dúvida, etiqueta `flashmed::verificar`.
- Confira a meta de tamanho do tema (`criterios.md`) no fim. Se ficou muito acima, procure mais cortes; muito abaixo, mais lacunas.

### 4. Montar

Escreva `<trabalho>/decisoes.json` (formato em `formato-decisoes.md`) e rode:

```
python <skill>/scripts/montar_deck.py <trabalho>/decisoes.json <trabalho>/saida --midia <trabalho>/midia
```

Leia os avisos do script (verso longo, tabela grande, imagem faltando) e ajuste antes de entregar.

### 5. Entregar

Diga à pessoa, de forma curta:

- Números: cards na fonte → ativos (sem mudança, editados, corrigidos, excluídos por motivo, novos).
- Os arquivos e como importar:
  - `<Nome>.apkg`: **Arquivo > Importar** (dois cliques também funciona).
  - `<Nome>_atualizar_*.txt`: **Arquivo > Importar**, conferindo que o tipo de nota e o deck estão certos e que "Atualizar notas existentes" (ou equivalente) está ativo. Depois buscar `tag:flashmed::excluir` e suspender ou apagar.
- As correções importantes (o que estava errado) e as lacunas que vieram das questões.
- O relatório completo está em `ALTERACOES_<Nome>.md`.

## Quando a pessoa corrigir você

Se ela disser como prefere os cards ("não usa tabela", "quero mais curto", "sempre com OBS"), aplique na hora e **ofereça salvar em `~/.flashmed/estilo.md`** para valer nas próximas vezes. Preferências de prova (bancas, especialidade, pesos) vão para `~/.flashmed/perfil.md`.

## Sem Python

Faça a mesma análise e entregue um `.txt` para importar no Anki: uma linha por card, `frente<TAB>verso<TAB>etiquetas`, com cabeçalho `#separator:tab`, `#html:true`, `#tags column:3`. Liste os excluídos e os corrigidos no chat para a pessoa ajustar à mão.
