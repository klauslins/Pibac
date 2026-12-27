# Story 30s — 19 Anos e batismo

Para publicar hoje (sábado, 24/10), véspera. Copie daqui para baixo e entregue
ao sistema de animação.

---

Preciso de uma animação de **Story para Instagram**, 30 segundos, divulgando o
domingo de 19 Anos da PIBAC. O design system da campanha já está montado — leia
antes de começar:

```
/Volumes/Jessé_Lima/05_DEV/Pibac/04_PRODUCTION/19-anos-2026/identidade/README.md
/Volumes/Jessé_Lima/05_DEV/Pibac/04_PRODUCTION/19-anos-2026/identidade/tokens-19-anos.json
```

## Formato

**1080×1920**, 30 fps, 30 segundos exatos. Sem áudio — Story se assiste mudo,
então **nada pode depender de som**. Se entrar música, é enfeite, não muleta.

**Área segura:** mantenha todo texto entre **y 320 e y 1600**. Acima fica o
avatar e o nome do perfil; abaixo, a barra de resposta. Texto fora disso é
texto que o Instagram cobre.

## A regra de ritmo que manda nesta peça

A maior parte de quem abre um Story **não chega aos 30 segundos**. Então a
informação essencial — que é **amanhã**, e que tem **9h** e **18h** — precisa
estar na tela **antes dos 6 segundos** e voltar no fim. Não guarde a data para
o final: quem tocou na tela aos 8s tem que sair sabendo quando é.

## Os cinco quadros

Cada parte tem o seu momento, entra, respira e sai antes da próxima. As
transições são **sóbrias**: esmaecimento calmo atravessando o azul de fundo.
Nada de varredura, giro ou estouro — esta peça é irmã da abertura do telão e
as duas precisam parecer da mesma campanha.

### 1 · 0–6s — O tema e o quando

- Fundo azul campanha.
- O lettering `tema-santificai-vos-solto-v1.png` entra ao centro, com uma
  respiração de escala (0,94 → 1,0) e opacidade. É o herói: entra sozinho.
- As estrelas (`estrelas-solto-v1.png`) brilham logo depois, defasadas do
  lettering — não junto.
- Aos ~3s, **abaixo** do lettering, entra em BRANCO:
  **É AMANHÃ** · e, menor, **domingo, 25 de outubro**

### 2 · 6–13s — Manhã

- O lettering sai; o azul fica.
- **9H** grande, em branco.
- Abaixo, em branco: **Testemunhos e profissão de fé** / **Batismo nas águas**
- Um traço ou pincelada **laranja** pode marcar o bloco — ornamento, não texto.

### 3 · 13–20s — Noite

- Mesma diagramação do quadro 2, para a comparação ser imediata.
- **18H** grande, em branco.
- Abaixo: **Culto de Celebração pelos 19 Anos da PIBAC**

### 4 · 20–26s — Onde

- **Primeira Igreja Batista de Águas Claras**
- **Rua Jerivá, lote 5 — Águas Claras**
- Tudo em branco.

### 5 · 26–30s — Assinatura

- `lockup-19-anos-solto-v1.png` (19 Anos + marca PIBAC), centralizado.
- O lettering do tema pode voltar pequeno abaixo, fechando o círculo.
- Uma linha de convite em branco: **Venha celebrar com a gente.**

## Paleta

| | | |
|---|---|---|
| Azul campanha | `#1876A4` | fundo |
| Laranja | `#FE8100` | lettering e ornamento |
| Creme | `#E7E9A8` | estrelas, referência bíblica, rótulo grande |
| Branco | `#FFFFFF` | **todo texto que precisa ser lido** |

## A regra que não se quebra

**Laranja sobre o azul dá 2,01:1 de contraste.** Não serve para texto lido, em
tamanho nenhum — e num Story é pior ainda: tela pequena, assistido em
movimento, e o Instagram recomprime o vídeo.

- **Laranja é arte.** Lettering, pincelada, ornamento.
- **Branco é informação.** Horário, data, endereço — sempre.
- **Creme só em corpo grande.** Serve para "JOSUÉ 3:5" e rótulo; nunca para
  texto corrido.

Branco sobre o azul: 5,04:1. Creme: 3,99:1.

## Tipografia

- **Montserrat** está instalada e é a fonte de texto da igreja.
- **Archivo Expanded** é o token de display mas **não está instalada** nesta
  máquina. Use **Montserrat ExtraBold** no display e registre a substituição.
- O lettering "Santificai-vos" **não é fonte** — está em curvas e não
  corresponde a nenhuma fonte do arquivo. **Use o PNG.** Não redesenhe, não
  vetorize automaticamente, não gere por IA. Mesma regra do §2.12 do
  `AGENTS.md` que vale para a marca.

Tamanhos de partida para 1080×1920:

| | |
|---|---|
| Display (`É AMANHÃ`, `9H`, `18H`) | ~150 px ExtraBold |
| Corpo | ~56 px Medium |
| Endereço e rodapé | ~44 px Medium |

## Os arquivos

Em `04_PRODUCTION/19-anos-2026/identidade/assets/`:

| Arquivo | Tamanho | O que é |
|---|---|---|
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

A marca permanente está em `00_BRAND/logo/horizontal/png/` — use
`logo-h-branco-v1.png` sobre o azul.

## O conteúdo, conferido

Não invente nem complete nada daqui — veio da arte oficial do evento e da
agenda da igreja.

- **Domingo, 25 de outubro de 2026**
- **Manhã, a partir das 9h** — testemunhos e profissão de fé · batismo nas águas
- **Noite, a partir das 18h** — Culto de Celebração pelos 19 Anos da PIBAC
- **Primeira Igreja Batista de Águas Claras** — Rua Jerivá, lote 5, Águas Claras

## O versículo, se entrar

Redação **fixa**, definida na §2.10 do `AGENTS.md`. Use exatamente assim:

> Santificai-vos, porque amanhã o Senhor fará maravilhas no meio de vós.
>
> Josué 3:5

Em branco se for para ler; creme só se for grande e decorativo.

## O que NÃO entra

- **QR Code.** Está na arte impressa e faz sentido lá. Em Story não serve:
  ninguém escaneia a própria tela. Se precisar de link, use o **sticker de
  link** do Instagram na hora de publicar.
- **Escassez ou promessa.** Nada de "últimas vagas", "garanta sua bênção" ou
  promessa de resultado. É convite de igreja, não anúncio.
- **Foto de criança ou adolescente**, a menos que a autorização esteja
  registrada em `01_STRATEGY/_fontes/autorizacoes-de-imagem/` (§2.8).

## Entrega

MP4 1080×1920 em `06_MEDIA/videos/editados/`, nomeado
`story-19-anos-batismo-v1.mp4`. Essa pasta está no `.gitignore` — o acervo
fica no SSD, fora do Git.
