# Formatação: marcações e modelos de HTML

O script `montar_deck.py` converte texto simples em HTML do Anki. Escreva a frente e o verso com estas marcações:

| Marcação | Vira |
|---|---|
| quebra de linha (`\n`) | `<br>` |
| `**texto**` | negrito |
| `^^texto^^` | complemento em fonte menor (80%) |
| `[IMG:arquivo.jpg]` ou `[IMG:https://...]` | imagem centralizada (arquivo local vai junto no pacote) |
| `HTML:` no começo do campo | HTML cru, sem conversão (tabela, fluxograma) |

## Tabela pequena (até ~3 × 3)

Funciona no modo claro e no noturno do Anki.

```html
HTML:<table style="border-collapse: collapse; margin: 0 auto; font-size: 14px;">
<tr><th style="border: 1px solid #888; padding: 4px 8px; background: rgba(128,128,128,0.2);">Cenário</th>
    <th style="border: 1px solid #888; padding: 4px 8px; background: rgba(128,128,128,0.2);">Esquema</th></tr>
<tr><td style="border: 1px solid #888; padding: 4px 8px;">Gustilo I–II</td>
    <td style="border: 1px solid #888; padding: 4px 8px;"><b>Cefazolina</b></td></tr>
</table>
```

## Fluxograma curto (até ~4 caixas, só em protocolo)

Caixa inicial destacada em cinza; conduta crítica com borda vermelha.

```html
HTML:<div style="display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 15px;">
  <div style="border: 1px solid #888; border-radius: 6px; padding: 6px 10px; background: rgba(128,128,128,0.2);"><b>Suspeita</b> de síndrome compartimental</div>
  <div>↓</div>
  <div style="border: 1px solid #888; border-radius: 6px; padding: 6px 10px;">Abrir gesso até a pele<br>Membro na altura do coração</div>
  <div>↓</div>
  <div style="display: flex; gap: 10px; justify-content: center;">
    <div style="border: 1px solid #888; border-radius: 6px; padding: 6px 10px;">Melhorou<br>↓<br>Observar</div>
    <div style="border: 2px solid #c0392b; border-radius: 6px; padding: 6px 10px;">Sem melhora<br>↓<br><b>Fasciotomia</b></div>
  </div>
</div>
```

Se a tabela ou o fluxograma passar desses tamanhos, **divida em cards** em vez de crescer o HTML.
