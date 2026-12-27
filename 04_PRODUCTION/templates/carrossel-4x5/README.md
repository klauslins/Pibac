---
tipo: template
cliente: pibac
titulo: Carrossel editorial 4x5
usar_quando: for montar um carrossel de ensino ou de reflexao, com uma ideia por lamina
status: ativo
atualizado: 2026-11-24
---

# Carrossel editorial 4x5 — PIBAC

> Modelo de carrossel de **conteúdo**: uma pergunta na capa, uma resposta por
> lâmina, um convite no fim. Cada lâmina tem 1080 × 1350 px.
>
> Para registro de culto com várias fotos inteiras por card, o modelo é outro:
> `_META/automacao/carrossel.py`.

Primeira peça feita com ele: `04_PRODUCTION/batismo-nov-2026/` (batismo, 24/11/2026).
A diagramação partiu de um carrossel da PIB Curitiba escolhido como referência;
fonte, cor e texto são da PIBAC.

---

## Como gerar

O modelo não é um PSD para duplicar: é um gerador. Você escreve o conteúdo num
JSON e o Photoshop monta o PSD com camadas editáveis.

```bash
python3 _META/automacao/carrossel-psd.py meu-conteudo.json --campanha assunto-mes-ano
```

Copie [`conteudo-exemplo.json`](conteudo-exemplo.json) para a pasta da campanha
e troque o texto e as fotos. O Photoshop precisa estar aberto.

Saem o PSD em `04_PRODUCTION/<campanha>/fontes/` e um JPEG por lâmina em
`05_EXPORTS/<campanha>/social/instagram/`. Para refazer, suba `"versao"` no
JSON: o gerador não escreve por cima de versão existente.

Precisa das fontes **Archivo Expanded** (Bold e Black) e **Montserrat Medium**
instaladas, e do `ffmpeg`.

---

## As lâminas

| Tipo | Fundo | O que tem |
|---|---|---|
| **capa** | moldura areia, textura azul dentro | arroba no topo, título em 3D centralizado, versículo embaixo |
| `texto` | azul da marca escurecendo para o azul profundo, círculos em fio | título e corpo, sem foto |
| `foto-bloco` | areia | título e corpo em cima, uma foto grande embaixo |
| `foto-topo` | azul chapado | foto em cima, título e corpo embaixo |
| `dois-quadros` | areia | título e corpo em cima, duas fotos largas embaixo |
| **chamada** | textura azul, sem moldura | arroba no topo, título em até seis linhas, contato |

A capa e a chamada são fixas. As internas você ordena como quiser; alternar
fundo azul e fundo areia é o que dá ritmo.

---

## Medidas

Tudo em pixels, numa lâmina de 1080 × 1350.

| Elemento | Fonte | Tamanho | Entrelinha | Posição |
|---|---|---|---|---|
| Título da capa | Archivo Expanded Black | 148 | 121 | centralizado, topo em 474 |
| Extrusão da capa | cópia do título em tinta | 46 px para baixo e para a esquerda | | |
| Versículo | Montserrat Medium | 30 | 34 | coluna de 666, a partir de 213 × 948 |
| Título interno | Archivo Expanded Bold | 102 | 90 | coluna de 886, margem de 95 |
| Corpo interno | Montserrat Medium | 39 a 40 | 41 a 44 | 58 abaixo do título |
| Título da chamada | Archivo Expanded Bold | 112 | 104 | à esquerda, 147 × 347 |
| Arroba | Montserrat Medium | 25 | | centralizado, topo em 164 |

Moldura da capa: 58 nas laterais, 73 em cima, 66 embaixo. Espaçamento entre
letras dos títulos: −40. Título e corpo internos são justificados, com a última
linha à esquerda. Um grão sutil cobre todas as lâminas.

As cores vêm de `00_BRAND/tokens/tokens.json`: azul da marca, azul claro, azul
médio, azul profundo, areia e tinta.

**Todo texto sobre azul é branco puro**, título e corpo. É a regra de
`00_BRAND/cores/paleta.md`: areia sobre o azul da marca dá 3,77:1 e reprova
para texto corrido. A areia fica na moldura e nos fundos claros, onde o título
é azul e o corpo é tinta.

---

## Regras de texto

- **Título interno em duas linhas, e a primeira precisa encher a coluna.** Ela é
  justificada: linha curta vira `2.      É      UMA`, com buracos. Na Archivo
  Expanded a 102 px cabem de 11 a 12 caracteres por linha. Serve de régua:
  `1. UM ATO DE`, `2. CONFISSÃO`, `3. O SINAL DE`.
- **Título da capa: três linhas de até 9 caracteres.** Ele pode vazar a moldura,
  mas não a lâmina.
- **Corpo com até 120 caracteres**, para ficar em três linhas.
- **Versículo na RA, inteiro e com a referência**, conferido antes de entrar
  (`AGENTS.md` §2.10).
- **Sem data, horário ou nome que a secretaria não confirmou** (`AGENTS.md` §2.7).

O gerador avisa quando um título quebra de linha ou passa da largura. Aviso não
é erro: ele monta mesmo assim, e a lâmina sai errada. Leia a saída.

---

## Regras de foto

- **A foto entra em duotone**, do tom tinta ao areia passando pelo azul médio.
  É a regra de `00_BRAND/grafismos/grafismos.md`: foto viva disputa com o texto.
- **O quadro tem que mostrar a cena.** A primeira versão desta peça usava três
  faixas estreitas e cortava as pessoas; por isso o tipo é `dois-quadros`, com
  quadros de 889 × 326. Se a cena não cabe num quadro largo, use `foto-bloco`.
- **`foco` diz onde está o assunto**, em fração da foto (`[0.5, 0.33]` é centro
  horizontal, um terço da altura). `zoom` acima de 1 aproxima.
- **Nenhuma criança ou adolescente sem autorização registrada** (`AGENTS.md` §2.8).
  Confira também as bordas do quadro: gente pequena no fundo conta.

No PSD cada foto é um objeto inteligente já em duotone. Para trocar por outra,
edite o JSON e gere de novo; trocar o conteúdo do objeto à mão põe uma foto
colorida no lugar.
