# Critérios: o que excluir, corrigir, criar e quanto

## Princípios

1. **Cards complementam questões, não substituem.** O card guarda o fato; a questão treina como ele é cobrado.
2. **Cada card precisa valer o tempo de revisão.** Com FSRS, um card custa algo como 5–8 revisões no primeiro ano. Card fácil ou repetido custa o mesmo e não ensina nada.
3. **A decisão mistura fontes, e nenhuma decide sozinha:** julgamento clínico, pesquisa sobre o que mais cai nas provas, as questões que a pessoa mandou e, se existir, o perfil dela (`~/.flashmed/perfil.md`).
4. **Dado de prova vence opinião.** Dá para excluir por "fácil" ou "básico" sem dado. Mas se uma questão da pessoa, o perfil dela ou a pesquisa mostram que o fato é cobrado, o card fica, mesmo fácil. Marque com a etiqueta `incidencia::<fonte>`.

## Excluir (sempre com motivo)

| Motivo | Critério |
|---|---|
| `duplicado` | Mesmo fato em outro card (mesmo com outra redação ou em outro deck). Fica o melhor |
| `fundido` | Absorvido por um card de lista que reúne os irmãos |
| `facil-demais` | Fato do ciclo básico ("células beta produzem insulina") |
| `fisiologia-basica` | Mecanismo que não muda conduta nem é cobrado em prova |
| `baixo-rendimento` | Curiosidade rara, percentual sem uso, detalhe que não cai |
| `imagem-redundante` | Duas imagens para o mesmo diagnóstico sem achado diferente |

## Corrigir

- Erros factuais e valores desatualizados → ação `corrigir`, com o motivo dizendo **o que estava errado**.
- Dúvida sobre a diretriz vigente → etiqueta `flashmed::verificar` para a pessoa conferir.
- Nunca "corrigir" com base em memória vaga: pesquise quando houver dúvida.

## Lacunas (cards novos)

- **Todo fato cobrado numa questão que a pessoa mandou precisa ter um card.** Se não tiver, vira card novo (`fonte::flashmed`, `lacuna`).
- Procure também os pontos clássicos de prova do tema que o deck não cobre: conduta, pontos de corte, pegadinhas, "X x Y".
- Antes de criar, confira se o fato já existe em outro deck da pessoa (quando ela mandar a coleção ou outros decks).

## Quantos cards

Sem um perfil com pesos, use o porte do tema:

| Porte | Exemplos | Cards |
|---|---|---|
| Pequeno: 1 aula curta, poucos pontos de corte | Síncope, Takotsubo, cefaleia em salvas | 15–40 |
| Médio: 1 aula completa com classificação + tratamento | Asma, DPOC, TEP, anemias carenciais | 60–110 |
| Grande: muitas condutas, drogas e pontos de corte | Diabetes, tireoide, SCA, HAS | 120–220 |
| Imagem/padrão | ECG, RX de tórax, fundo de olho | 1 card por padrão |

- **+25–30%** se o tema cai muito nas provas da pessoa (perfil ou pesquisa); **−30%** se quase não cai.
- A meta é conferência, não regra: cards curtos (divididos) podem passar da meta.
- Se o perfil trouxer pesos próprios (por exemplo, "% de questões por tema"), use-os em vez da tabela.

## Perfil da pessoa (opcional)

`~/.flashmed/perfil.md` pode trazer: provas-alvo, especialidade pretendida, pesos por tema, deck raiz (ex.: `Residência::`), tipo de nota preferido. **Nunca exija** esse arquivo nem peça planilhas: sem ele, use pesquisa e julgamento. Se a pessoa contar algo assim durante a conversa, ofereça salvar no perfil.
