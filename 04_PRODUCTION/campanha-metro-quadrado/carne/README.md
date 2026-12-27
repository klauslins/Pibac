---
tipo: producao
cliente: pibac
titulo: Bloco de Pix do carnê — Campanha Meu Metro Quadrado
usar_quando: for imprimir o carnê da campanha, trocar o QR ou passar os arquivos para a gráfica
status: ativo
atualizado: 2026-12-20
---

# Bloco de Pix do carnê

Entra na **via da igreja**, no lugar do "Pix: chave a definir".

| Arquivo | Para quê |
|---|---|
| `bloco-pix-carne-v1.pdf` | **O que vai para a gráfica.** 92 × 36 mm, vetorial, QR incluído como vetor |
| `bloco-pix-carne-v1.png` | Conferência na tela (1392 px, ~4×) |
| `bloco-pix-carne-v1.html` | A fonte. Editar aqui e renderizar de novo |
| `fontes/qr-pix-campanha.svg` | Só o QR, vetorial, para usar em qualquer tamanho |
| `fontes/qr-pix-campanha.png` | Só o QR, 342 px = 29 mm a 300 dpi |

As cores saem de `../tokens-campanha.css`, gerado de `../tokens-campanha.json`.
Nenhum hex escrito à mão na peça (AGENTS.md §2.11).

## O QR

É o **mesmo payload** do QR que o banco gerou — regerado em vetor, não
redesenhado. Confirmado lendo de volta: decodifica idêntico ao original,
inclusive o CRC. Chave: CNPJ da igreja. Traz `Campanha_construcao` embutido, de
modo que todo pagamento pelo QR já chega marcado como campanha mesmo que a
pessoa não escreva nada.

Versão 8, 49 × 49 módulos. A 24 mm o módulo fica em 0,43 mm.

**Testado em condições de impressão** (20/12/2026): lê a 600, 300, 200 e
150 dpi; lê com desfoque de tinta e com ruído de papel. **Não lê a 100 dpi.**
Não reduza o bloco abaixo de 92 mm de largura, e não troque o PDF por JPEG.

## O que é variável por carnê

Só o `MMQ-1001`, que acompanha a numeração já impressa nas outras vias. O resto
é igual em todos.

> [!IMPORTANT]
> **O QR é o mesmo em todos os carnês.** Ele identifica a campanha, não a
> pessoa. Quem identifica a pessoa é o nº do carnê escrito na mensagem do Pix.
> Se a API Pix do BB sair (ver `_META/links/pix-campanha-metro-quadrado-2026-12-20.md`),
> dá para gerar um QR por carnê e a conciliação deixa de depender do doador —
> mas aí o QR tem de ser aplicado depois, em dado variável. Decidir isso **antes**
> de fechar com a gráfica.
