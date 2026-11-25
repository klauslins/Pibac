# Convite em arcos

Modelo de convite para evento da igreja: informação em cima sobre fundo texturizado,
e no rodapé uma faixa de **cinco arcos** com fotos do culto em duotone da marca.

Primeira peça: *Culto de Ação de Graças*, 26/11/2026.

```bash
python3 _META/automacao/convite-html.py \
  04_PRODUCTION/templates/convite-arcos/convite.html \
  04_PRODUCTION/templates/convite-arcos/exemplo-acao-de-gracas.json \
  05_EXPORTS/_PUBLISH-READY
```

Sai um PNG por item do JSON. Formatos: `feed` 1080×1350, `story` 1080×1920,
`quadrado` 1080×1080.

---

## Por que HTML e não PIL

Este modelo tem textura, grão, marca d'água, vetor e sombra. O `aviso-peca.py`
(PIL) não alcança isso. Aqui o desenho vive em HTML/CSS/SVG e o Chromium do
Playwright rasteriza em pixel exato. Para peça de fundo chapado ou foto com
película, continue no `aviso-peca.py`: é mais rápido.

## O que o script confere sozinho

Três guardas, todas medidas — nenhuma é estimativa:

| Guarda | O que faz |
|---|---|
| **Contraste** | cada papel de texto (corpo, miúdo, título) contra o fundo, antes de renderizar. Abaixo de 4,5:1 (3,0:1 para título grande) ele para |
| **Transbordo vertical** | mede `scrollHeight − clientHeight` do bloco **dentro do navegador** e reduz a escala até caber |
| **Margem** | percorre todo elemento com texto e confere que nenhum encosta na margem lateral |

Sem as duas últimas o transbordo é silencioso: o logo sai cortado em cima e a
última linha cai dentro das fotos. Já aconteceu.

## O duotone

As fotos entram no duotone da marca — preto vira `cor.neutra.tinta`, cinza vira
`cor.marca.media`, branco vira `cor.neutra.areia`, com `eq=contrast=1.12` antes.

A função é **importada de `_META/automacao/carrossel-psd.py`**, não copiada: o
look do carrossel e o do convite mudam juntos ou não mudam.

Além de unificar a peça, o duotone resolve um problema prático: as cinco fotos
vêm de cultos diferentes, com luz e temperatura de cor distintas. Sem ele a faixa
lê como cinco fotos coladas.

Desligue com `"duotone": false` se quiser as fotos em cor.

---

## Campos do JSON

| Campo | O que é |
|---|---|
| `arquivo` | nome do PNG de saída (§2.3: minúsculas, sem acento) |
| `formato` | `feed`, `story` ou `quadrado` |
| `papel` | `areia` (claro), `tinta` (escuro neutro) ou `profunda` |
| `marcadagua` | texto da marca d'água gigante atrás do título |
| `sobretitulo` / `titulo1` / `titulo2` | o título sai em duas linhas, a segunda deslocada |
| `versiculo` / `referencia` | **confira em RA antes** (AGENTS.md §2.10); o nome divino vai em caixa alta |
| `dia` / `mes` / `hora` | o dia sai grande, mês e hora empilhados ao lado |
| `endereco` / `nota` | |
| `fotos` | lista de 5 (ou `arcos` itens): `arquivo`, `foco_x`, `foco_y` (0 a 1). Caminho relativo resolve a partir da raiz do repo |
| `faixa` | altura da faixa de fotos, fração da altura (0,30 no feed, 0,26 no story) |
| `arcos` | quantos arcos (padrão 5) |
| `duotone` | liga o duotone da marca |

Ajuste fino: `tit`, `off`, `dia_tam`, `nota_tam`, `md`, `mdtop`, `ramo`, `ramo_y`,
`mes_topo`, `medida_versiculo` — todos em `rem` da peça, multiplicados pela escala.

## Regras que valem aqui

- **Foto de membro não entra em commit.** O repositório é público; o PNG pronto
  fica no SSD, em `05_EXPORTS/_PUBLISH-READY/`.
- **Criança ou adolescente, só com autorização assinada** (§2.8). Escolha de
  rosto fechado passa por essa conferência antes de entrar no arco.
- **Nada de hex, corpo ou espaçamento na mão** (§2.11): tudo sai de
  `00_BRAND/tokens/tokens.json`.
- A faixa precisa ter altura para mostrar a cena. Tira fina decepa gente — foi
  correção do cliente em 24/11.
