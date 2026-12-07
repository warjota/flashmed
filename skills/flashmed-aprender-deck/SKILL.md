---
name: flashmed-aprender-deck
description: Aprende o estilo de flashcards da pessoa a partir de um deck dela (Anki .apkg/.colpkg, CSV, TSV ou TXT), de preferência comparando a versão original com a versão que ela editou, e salva as regras em ~/.flashmed/estilo.md para as skills de criar e analisar cards seguirem. Use quando a pessoa mandar um deck dizendo "aprenda como eu faço meus cards", "use meu estilo", "olha como eu edito", ou quando ela quiser que os cards novos fiquem iguais aos dela.
---

# Aprender o estilo da pessoa

O resultado é o arquivo `~/.flashmed/estilo.md`: regras concretas, com exemplos dela, que as skills `flashmed-criar-cards` e `flashmed-analisar-deck` seguem **acima** das regras padrão.

## Antes de começar

- Confira o Python: `python -c "import zstandard"` (`pip install zstandard` se faltar; só é preciso para `.apkg` novos).
- Leia `referencias/regras-de-redacao.md` desta skill: é o padrão. O estilo da pessoa só precisa registrar **onde ela diverge** dele ou o que ela faz de próprio.
- Se `~/.flashmed/estilo.md` já existir, leia: você vai **atualizar**, não apagar.

## Passo a passo

### 1. Medir

Melhor caso, a pessoa tem o deck original e o editado por ela:

```
python <skill>/scripts/comparar_decks.py <editado> --original <original> --saida <trabalho>/estilo_medido.md --amostras 15
```

Só um deck:

```
python <skill>/scripts/comparar_decks.py <deck> --saida <trabalho>/estilo_medido.md --amostras 20
```

Coleção inteira: use `--deck-filtro "Nome::Do::Deck"` nos decks que ela mesma fez ou editou (pergunte quais, se não estiver claro).

### 2. Ler de verdade

Os números são pista, não conclusão. Leia as amostras e, se precisar, mais cards em `ler_deck.py`. Procure:

- **Frente:** pergunta ou lacuna? Usa "(n)"? Prefixo de tema? "X x Y"? Tamanho típico.
- **Verso:** só a resposta ou frase completa? Lista com "-" ou numerada? Negrito em quê? OBS? Fonte menor? Setas? Cores?
- **Tamanho:** quantas linhas aceita; divide cards longos ou junta?
- **Imagens, tabelas, cloze:** quando usa e quando tira.
- **No modo comparação:** o que ela corta, o que acrescenta, o que exclui (fácil? básico? duplicado?) e que tipo de card ela cria.

### 3. Escrever `~/.flashmed/estilo.md`

Crie a pasta `~/.flashmed/` se não existir. Formato:

```markdown
# Meu estilo de flashcards
_Aprendido de: <decks>, em <data>. Regras daqui vencem as regras padrão do FlashMed._

## Frente
- <regra concreta> — ex.: "Credenciais de X?" → ...

## Verso
- ...

## Tamanho e divisão
- ...

## Imagens, tabelas, cloze
- ...

## O que ela exclui / não quer
- ...

## Exemplos dela (bons modelos)
> F: ...
> V: ...
```

- Cada regra concreta e verificável ("verso em lista com '-', um item por linha"), não vaga ("cards claros").
- Inclua só o que tem evidência em vários cards. Diga o que for incerto.
- 3 a 6 exemplos reais dela, curtos.
- **Nada de conteúdo protegido em quantidade:** exemplos curtos, só para mostrar o estilo.

### 4. Confirmar

Mostre à pessoa um resumo das regras (5 a 10 linhas) e pergunte se algo está errado ou faltando. Ajuste o arquivo com o que ela disser.

## Preferências que não são de estilo

Provas-alvo, especialidade, pesos por tema, deck raiz → `~/.flashmed/perfil.md` (ver `referencias/criterios.md`). Ofereça salvar se ela mencionar; nunca exija.
