# Regras de redação dos cards

Objetivo acima de tudo: **o card tem que passar rápido.** Muitos cards rápidos rendem mais do que poucos cards pesados.

Estas são as regras padrão do FlashMed. Se existir `~/.flashmed/estilo.md` (criado pela skill `aprender-deck`), as regras de lá **vencem** estas quando as duas divergirem.

## Frente

| Regra | Exemplo |
|---|---|
| Pergunta direta, **uma ideia por card** | "Qual a principal causa de HAS resistente?" |
| **"(n)" só em lista de 3 ou mais itens**; pergunta no singular não leva número | "Causas de síndrome compartimental? (5)" |
| A frente pergunta **tudo** o que o verso responde, se for rápido | "Embolia gordurosa: achados? (3) E a prevenção?" |
| **"X x Y"** para pares que se confundem | "Fratura de Colles x Smith?" |
| Sem prefixo de tema ("Diabetes.", "Tireoide."): o deck já diz o tema | |
| Imagem na frente quando ela **é** a pergunta | ECG, RX, fundo de olho, lesão de pele |

## Verso

| Regra | Exemplo |
|---|---|
| **Só a resposta**, sem repetir a frase da pergunta | Lacuna "efeito colateral de ____" → verso "Anlodipino" |
| **Um item por linha**, com "-" (ou numerado quando a ordem importa) | `-Anti-GAD65` / `-Anti-IA2` |
| **Negrito** no que diferencia ou é cobrado | desvio **dorsal** × **volar** |
| Siglas consagradas; sigla rara explicada uma vez | "DHS (parafuso deslizante do quadril)" |
| Setas para causa → efeito | "Hipoglicemia de madrugada → contrarreguladores → hiperglicemia de jejum" |
| **Justificativa curta entre parênteses**, quando cabe | "Não consolida (vascularização)" |
| **"OBS:"** só para o que cai: pegadinha, divergência de diretriz, mnemônico | "OBS: ausência de pulso é sinal TARDIO" |
| **Complemento opcional em fonte menor** | `^^Outros: IBP, heparina^^` |
| Mnemônicos e listas numeradas quando ajudam a decorar | "**4 Ps:** 1. Pain 2. Parestesia 3. Palidez 4. Pulso" |
| Diretriz/fonte quando há divergência | "ADA: < 180 / SBD: < 160" |
| Explicação longa **nunca** no card: vai para o campo oculto (Comentário/Extra) | |

## Tamanho

- Verso com **mais de ~5 linhas** → dividir em cards curtos.
- **Uma pergunta = um eixo.** Clínica e laboratório viram 2 cards ("sintomas? (5)" + "alterações laboratoriais? (4)").
- **Corrigir sem inchar:** o card corrigido não pode sair maior nem menos objetivo que o original.
- Ao encurtar ou fundir, **nunca perder mnemônico nem imagem-chave** (ECG, RX, foto de sinal clínico). Card fundido herda a imagem dos cards que absorveu.

## Tabelas, fluxogramas e imagens

- **Tabela** só quando o conteúdo é um esquema (cenário × conduta, doses, alternativas) **e é pequena** (até ~3 linhas × 3 colunas).
- **Fluxograma** só em protocolo sequencial com decisão **e curto** (até ~4 caixas).
- Tabela ou fluxograma **grande → dividir em vários cards curtos**, um por linha ou ramo ("Cushing com ACTH baixo: origem e imagem?").
- **Imagem** só quando acrescenta muito ao verso, ou quando ela sozinha já é a resposta. Nada de imagem decorativa: atrasa a revisão.
- Modelos de HTML em `formatacao.md`.

## Cards irmãos (estágio I / II / III, critérios)

- **Separar** quando cada item é cobrado isoladamente e confunde (estágios da HAS, perfis da IC).
- **Fundir num card de lista** quando os itens só fazem sentido juntos (critérios de um diagnóstico, critérios de resolução).
