# Prompt — animação do telão, 30s (v2)

Substitui `prompt-para-sistema-de-animacao.md`. Mudou o que importa: agora
existe **fundo texturizado** pronto (o azul chapado foi o que não convenceu),
a duração subiu para 30s e os tempos de cada quadro estão fechados.

Copie daqui para baixo.

---

Preciso de uma animação de abertura para o **telão da igreja**, 30 segundos,
com a identidade dos 19 Anos da PIBAC. O design system já está montado — leia
antes de começar:

```
/Volumes/Jessé_Lima/05_DEV/Pibac/04_PRODUCTION/19-anos-2026/identidade/README.md
/Volumes/Jessé_Lima/05_DEV/Pibac/04_PRODUCTION/19-anos-2026/identidade/tokens-19-anos.json
```

## Formato

**1920×1080**, 30 fps, **30 segundos**. Projeção em telão, vista de longe —
tudo precisa ser grande. **Sem áudio.**

## O fundo já existe — não gere outro

```
assets/fundo-19-anos-1920x1080-v1.jpg
```

É um gradiente azul com grão, já tratado: a cor foi assentada no token (o
centro do quadro é exatamente `#1876A4`), o contraste interno foi reduzido
para o branco não perder legibilidade nas áreas claras, e tem vinheta de 30%.

**Medido: branco sobre a região mais clara dá 4,55:1** — passa AA. Se você
clarear esse fundo, essa garantia morre.

Use-o como camada de fundo em toda a peça. Ele **pode** ter vida lenta: uma
deriva de 2–3% de escala ao longo dos 30 segundos, ou a vinheta respirando de
leve. Movimento de fundo é o que separa "animação" de "slide parado" — mas
tem que ser quase imperceptível. Se der para notar, está rápido demais.

## Estrutura: quadros separados, um de cada vez

Não é tudo se montando numa tela só. Cada parte tem o seu momento, aparece,
respira e sai antes da próxima entrar.

| Tempo | Quadro |
|---|---|
| 0,0 – 2,0s | o fundo nasce — a luz sobe, nada mais |
| 2,0 – 8,0s | **1 · a marca da igreja** |
| 8,0 – 15,0s | **2 · o tema** — o lettering "Santificai-vos" |
| 15,0 – 22,0s | **3 · 19 Anos** — a idade, com a marca |
| 22,0 – 30,0s | **4 · o versículo** |

O quadro 4 tem o maior tempo de propósito: é o único que precisa ser **lido**,
e leitura coletiva num templo é mais lenta que leitura individual. Oito
segundos para 69 caracteres é folgado — e tem que ser.

As transições entre quadros são **sóbrias**: um esmaecimento calmo
atravessando o azul do fundo, cerca de 0,8s. Nada de varredura, giro, estouro
ou efeito chamativo. É abertura de culto, não vinheta de TV — a base tem que
ser digna, e o ritmo, lento.

Dentro de cada quadro pode haver movimento: uma entrada suave, uma respiração
de escala, um brilho que floresce. O que não pode é movimento **entre**
quadros.

### Quadro 1 · a marca da igreja

`00_BRAND/logo/horizontal/png/logo-h-branco-v1.png`, centralizada, grande.
Entra por opacidade com uma respiração de escala mínima (0,96 → 1,0). Fica
sozinha — este quadro é a casa se apresentando antes de qualquer tema.

### Quadro 2 · o tema

`tema-santificai-vos-solto-v1.png` ao centro, grande — é o herói da peça e
merece o maior tamanho dos quatro. As estrelas
(`estrelas-solto-v1.png`) brilham **depois** do lettering, defasadas, nunca
junto. O laranja aqui é arte: não precisa ser lido, precisa ser reconhecido.

### Quadro 3 · 19 Anos

`lockup-19-anos-solto-v1.png` (1921×235) — "19 Anos" e a marca PIBAC já vêm
juntos nessa peça, é uma coisa só. Grande e centralizado.

**A idade é o assunto deste quadro**, então ela não pode entrar tímida: o
lockup tem proporção 8:1, e em peça pequena ele some. Ocupe pelo menos 60% da
largura do quadro. (Nas telas estáticas da mesma campanha isso foi medido: a
46% ele já lê do fundo do templo; numa animação, onde ele é o protagonista do
momento, vá mais alto.)

### Quadro 4 · o versículo

Redação **fixa**, definida no `AGENTS.md` §2.10. Use exatamente assim, sem
trocar por outra tradução:

> Santificai-vos, porque amanhã o Senhor fará maravilhas no meio de vós.
>
> Josué 3:5

**Em branco**, grande o bastante para ler do fundo do templo. A referência
"JOSUÉ 3:5" pode sair em creme, menor.

Se o texto entrar por partes (linha a linha, ou por blocos de sentido), quebre
em **unidade de sentido** — nunca separando artigo, preposição ou pronome do
que vem depois. Uma quebra possível:

```
Santificai-vos, porque amanhã
o Senhor fará maravilhas
no meio de vós.
```

## Paleta

| | | |
|---|---|---|
| Azul campanha | `#1876A4` | fundo |
| Laranja | `#FE8100` | lettering e ornamento |
| Creme | `#E7E9A8` | estrelas, referência bíblica |
| Branco | `#FFFFFF` | texto que precisa ser lido |

## A regra que não se quebra

**Laranja sobre o azul dá 2,01:1 de contraste.** Não serve para texto lido, em
tamanho nenhum. Num painel de 4 metros ninguém *lê* o lettering — reconhece.
Num telão com projetor, o contraste piora ainda mais: projetor lava a imagem,
e a sala quase nunca está escura de verdade.

Então: **laranja é arte** (lettering, ornamento). **Branco é texto** (o
versículo, qualquer informação). Creme só em corpo grande.

Branco sobre o azul: 5,04:1. Creme: 3,99:1.

## Tipografia

- **Montserrat** está instalada e é a fonte de texto da igreja.
- **Archivo Expanded** é o token de display, mas **não está instalada** nesta
  máquina. Se precisar de display tipografado, use Montserrat ExtraBold e
  registre a substituição.
- O lettering "Santificai-vos" **não é fonte**. Está em curvas, não
  corresponde a nenhuma fonte do arquivo, e não pode ser redigitado. Use o
  PNG. Mesma regra do §2.12 que vale para a marca: não se redesenha, não se
  vetoriza automaticamente, não se gera por IA.

## Os arquivos

Em `04_PRODUCTION/19-anos-2026/identidade/assets/`:

| Arquivo | Tamanho | O que é |
|---|---|---|
| `fundo-19-anos-1920x1080-v1.jpg` | 1920×1080 | **o fundo tratado** |
| `tema-santificai-vos-solto-v1.png` | 1646×1398 | o lettering, recortado justo |
| `estrelas-solto-v1.png` | 1397×1355 | as estrelas, recortadas justas |
| `lockup-19-anos-solto-v1.png` | 1921×235 | "19 Anos" + marca PIBAC |
| `lettering-santificai-vos-v1.png` | 1921×1685 | lettering no quadro compartilhado |
| `estrelas-e-referencia-v1.png` | 1921×1685 | estrelas + "JOSUÉ 3:5", mesmo quadro |
| `lockup-19-anos-v1.png` | 1921×1685 | lockup, mesmo quadro |

**Atenção ao alinhamento:** os três de 1921×1685 compartilham o mesmo quadro e
recompõem a arte original quando sobrepostos com a MESMA transformação. Se
precisar deles juntos, não recorte nenhum. Os `-solto` são para quando a peça
aparece sozinha e precisa de posição própria.

A marca permanente da igreja está em `00_BRAND/logo/horizontal/png/` — use
`logo-h-branco-v1.png` sobre o azul.

## O que não fazer

- **Não escreva "Santificai-vos" com fonte.** O lettering é a arte, e qualquer
  fonte que você escolher vai estar errada.
- **Não ponha os quatro elementos juntos no fim.** A peça é por partes; juntar
  tudo numa cartela final desfaz a estrutura.
- **Não use laranja em texto lido**, nem "só nesse caso".
- **Não acelere.** Se precisar cortar, corte conteúdo, não tempo de leitura.

## Entrega

MP4 1920×1080 em `06_MEDIA/videos/editados/`, nomeado
`abertura-19-anos-telao-30s-v1.mp4`. Essa pasta está no `.gitignore` — o
acervo fica no SSD, fora do Git.
