# Formato do `decisoes.json`

É o arquivo que o agente escreve para o `montar_deck.py`. Cada item de `cards` é uma decisão.

```json
{
  "deck": "Residência::Clínica::Diabetes",
  "fonte": "notas.json",
  "chave_guid": "Residência::Clínica::Diabetes",
  "tags": ["clinica::diabetes"],
  "cards": [
    {"origem": 12, "acao": "manter"},
    {"origem": 13, "acao": "excluir", "motivo": "duplicado"},
    {"origem": 14, "acao": "editar", "motivo": "frente pedia tudo; dividido",
     "frente": "Critérios diagnósticos de DM? (4)", "verso": "-Glicemia de jejum **≥ 126**\n-..."},
    {"origem": 14, "acao": "editar", "motivo": "parte 2 da divisão",
     "frente": "Pré-diabetes: critérios? (3)", "verso": "..."},
    {"origem": 20, "acao": "corrigir", "motivo": "meta antiga de HbA1c (era < 6,5%)",
     "frente": "...", "verso": "...", "tags": ["flashmed::verificar"]},
    {"acao": "novo", "motivo": "lacuna: caiu na questão 7",
     "frente": "Metformina: suspender com TFG abaixo de? ", "verso": "**30**", "id": "metformina-tfg"}
  ]
}
```

| Campo | Obrigatório | O que é |
|---|---|---|
| `deck` | sim | Nome completo do deck (com `::`). O último nível dá o nome dos arquivos |
| `fonte` | não | JSON do `ler_deck.py` (caminho relativo ao `decisoes.json`). Sem fonte = só cards novos |
| `chave_guid` | não | Semente dos GUIDs dos cards novos. Padrão: o `deck`. **Mantenha a mesma** se mudar o nome do deck depois, senão o Anki duplica os cards na reimportação |
| `tags` | não | Etiquetas para todos os cards |
| `cards[].origem` | não | Número `n` da nota na fonte. Ausente = card novo |
| `cards[].acao` | sim | `manter`, `editar`, `corrigir`, `excluir` ou `novo` |
| `cards[].motivo` | sim, exceto `manter` | Vai para o relatório. Para `excluir`, use os motivos de `criterios.md` |
| `cards[].frente` / `verso` | sim em `editar`, `corrigir`, `novo` | Texto com as marcações de `formatacao.md` |
| `cards[].comentario` | não | Campo oculto. Padrão nos editados: o texto original |
| `cards[].tags` | não | Etiquetas só deste card |
| `cards[].id` | não | Identificador estável do card novo (gera sempre o mesmo GUID). Recomendo usar |

## Regras

- **Nota da fonte que não aparece em `cards` fica sem mudança.** Não precisa listar os `manter`.
- **Dividir um card:** repita a mesma `origem` em várias entradas. A primeira atualiza a nota original; as outras viram notas novas.
- **Fonte que já está no Anki (tem GUID, ex.: `.apkg`):** as edições e exclusões vão para `<Nome>_atualizar_<tipo>.txt`, que atualiza as notas pelo GUID sem perder o histórico de revisões. Excluídos ganham a etiqueta `flashmed::excluir` (a pessoa suspende ou apaga no Anki).
- **Fonte sem GUID (CSV que ainda não foi importado):** tudo vai para o `.apkg`: os sem mudança iguais ao original, os editados já editados, os excluídos ficam de fora.
- Reimportar o mesmo `.apkg` atualiza os cards novos (mesmo GUID), não duplica.
