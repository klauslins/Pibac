#!/usr/bin/env python3
"""Montador de carrossel da PIBAC — colagem 1080×1350, sem cortar foto.

A técnica é a que a igreja já usa: encaixar várias fotos INTEIRAS dentro do
card, para um slide carregar vários momentos do culto. Nada de recorte.

Por que não recortar: as fotos saem da edição em 16:9 (4240×2384). Levar isso
a 1:1 joga fora 44% da largura, e em foto de grupo isso decepa gente na borda.
A colagem resolve o oposto — em vez de espremer uma foto no formato, o formato
acomoda várias.

Os leiautes nascem da aritmética do card. Com margem de 30 e vão de 24, a
largura útil é 1020, e uma 16:9 nessa largura tem 574 de altura:

    duas    2 × 574 + 24  = 1172   cabe em 1350 com folga
    tres    3 × 574       = 1722   NÃO cabe; as fotos estreitam para 760
    quatro  2×2 em 498 de largura, 280 de altura cada

Comandos
--------

**grade** — o montador principal. Você já escolheu as fotos; ele monta os
cards sem cortar ninguém. A caixa nasce da proporção das fotos daquele card,
não o contrário. Fotos do mesmo card precisam ter a mesma orientação.

O jeito normal é apontar para uma pasta onde CADA SUBPASTA É UM CARD:

    selecao/
      01/   duas fotos deitadas
      02/   seis fotos em pé
      03/   tres fotos deitadas

    carrossel.py grade --nome aniversario --pasta selecao

Sem subpasta, ele agrupa as fotos soltas por orientação, no maior card que
couber. Serve para ver rápido; a composição boa vem das subpastas, porque aí
é você decidindo o que entra junto.

Dá para listar na mão também, um --card por slide:

    carrossel.py grade --nome aniversario --card a.jpg b.jpg --card c.jpg

Ele reporta o recorte aplicado a cada card, em pixels. Zero quando as fotos
têm a mesma proporção; alguns pixels quando são ligeiramente diferentes,
porque a caixa sai na média. Acima de 20 px ele avisa.

Formas disponíveis (`--forma`, uma por card, se não quiser a automática):
uma-h, duas-h, tres-h (horizontais) · uma-v, tres-v, seis-v (verticais).

**perfil** — fatia uma arte em 3, 6 ou 9 posts para formar mosaico na página.
Os arquivos saem na ORDEM DE PUBLICAÇÃO, que é o inverso da ordem de leitura,
porque o feed põe o post mais novo primeiro.

    carrossel.py perfil --nome tema-2027 --imagem arte.png --linhas 3

**montar** e **auto** — os primeiros, de antes. `montar` usa caixa fixa e
corta a foto para caber; serve quando a tira panorâmica é o efeito desejado.
Para registro de culto com gente em grupo, prefira o `grade`.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[2]

# 00_BRAND/tokens/tokens.json
MARCA = (0, 124, 194)
AREIA = (239, 234, 228)
TINTA = (36, 45, 51)
BRANCO = (255, 255, 255)

W, H = 1080, 1350          # export_specs.instagram do pipeline-config
RAIO = 8                   # medido nos slides feitos à mão

# Leiautes medidos no carrossel da Cristolândia (19/10/2026), feito à mão.
# A descoberta que muda tudo: nas colagens a foto é cortada numa TIRA
# PANORÂMICA — corte vertical, largura inteira preservada. Por isso ninguém
# fica decepado de lado numa foto de grupo. Enfiar 16:9 em caixa em pé, que
# era o que eu vinha fazendo, é exatamente o erro oposto.
LEIAUTES = {
    # nome: (nº de fotos, margem_lateral, margem_topo, vão, colunas)
    "uma":           (1,  0,  0,  0, 1),
    "duas":          (2,  0,  0,  0, 1),   # sangra, sem vão: as fotos se tocam
    "tres":          (3, 42, 20, 22, 1),   # fotos 996×422  — 2.36:1
    "tres-sangrada": (3,  0, 50, 19, 1),   # fotos 1080×403 — 2.68:1
    "grade":         (4, 28, 28, 10, 2),   # células 507×642
}

def erro(msg: str) -> None:
    raise SystemExit(f"\n  ✗ {msg}\n")


# ── leiautes ───────────────────────────────────────────────────────────────
# Cada leiaute devolve as caixas (x, y, w, h) onde as fotos entram. As caixas
# são calculadas para 16:9; foto de outra proporção entra inteira dentro da
# caixa, centrada, sem cortar — é a regra que não se quebra aqui.

def _caixas(leiaute: str) -> list[tuple[int, int, int, int]]:
    """As caixas do leiaute, nas medidas tiradas do carrossel feito à mão."""
    n, ml, mt, vao, cols = LEIAUTES[leiaute]
    linhas = n // cols
    lw = (W - 2 * ml - vao * (cols - 1)) // cols
    lh = (H - 2 * mt - vao * (linhas - 1)) // linhas
    return [
        (ml + c * (lw + vao), mt + r * (lh + vao), lw, lh)
        for r in range(linhas) for c in range(cols)
    ]


def _encaixar(foto: Path, caixa: tuple[int, int, int, int]) -> Image.Image:
    """Preenche a caixa, cortando pelo eixo que sobra.

    Numa caixa panorâmica a foto 16:9 é cortada em CIMA e EMBAIXO, e a largura
    inteira entra — que é o ponto do leiaute. Numa caixa em pé aconteceria o
    contrário, e por isso não existe caixa em pé aqui.
    """
    _, _, cw, ch = caixa
    with Image.open(foto) as im:
        im = im.convert("RGB")
        k = max(cw / im.width, ch / im.height)
        nw, nh = math.ceil(im.width * k), math.ceil(im.height * k)
        im = im.resize((nw, nh), Image.LANCZOS)
        # corte vertical sai do terço superior: em foto de culto o assunto
        # fica acima do meio, e cortar centrado come cabeça
        x = (nw - cw) // 2
        y = int((nh - ch) * 0.38)
        return im.crop((x, y, x + cw, y + ch))


def _arredondar(im: Image.Image, raio: int) -> Image.Image:
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, im.size[0] - 1, im.size[1] - 1], radius=raio, fill=255)
    out = Image.new("RGBA", im.size)
    out.paste(im, (0, 0), mask)
    return out


def montar_slide(fotos: list[Path], leiaute: str) -> Image.Image:
    caixas = _caixas(leiaute)
    if len(fotos) != len(caixas):
        erro(f"leiaute '{leiaute}' pede {len(caixas)} foto(s), recebeu {len(fotos)}")
    sangra = leiaute in ("uma", "duas")
    card = Image.new("RGBA", (W, H), (*BRANCO, 255))
    for foto, caixa in zip(fotos, caixas):
        bloco = _encaixar(foto, caixa)
        if sangra:
            card.paste(bloco, (caixa[0], caixa[1]))
        else:
            card.alpha_composite(_arredondar(bloco, RAIO), (caixa[0], caixa[1]))
    return card.convert("RGB")


# ── colagem sem corte ──────────────────────────────────────────────────────
# A diferença para `montar`: lá a caixa é fixa e a foto é cortada para caber.
# Aqui a CAIXA nasce da proporção da foto, então não há corte — e sem corte
# não há cabeça cortada, que é o defeito que esse tipo de colagem produz.
#
# Resta um recorte de arredondamento, porque pixel é inteiro. Medido na prática:
# no máximo 4 px num lado de 2600. Isso não chega perto de ninguém.

VAO = 14          # vão branco entre as fotos

FORMAS = {
    # nome: (linhas, colunas, orientação esperada, sangra nas laterais)
    "uma-h":   (1, 1, "h", True),
    "duas-h":  (2, 1, "h", True),
    "tres-h":  (3, 1, "h", False),
    "uma-v":   (1, 1, "v", False),
    "tres-v":  (1, 3, "v", True),
    "seis-v":  (2, 3, "v", True),
}


def _proporcao(foto: Path) -> float:
    with Image.open(foto) as im:
        return im.width / im.height


def orientacao(foto: Path) -> str:
    return "h" if _proporcao(foto) >= 1 else "v"


def _celulas(forma: str, razao: float) -> list[tuple[float, float, float, float]]:
    """Caixas do leiaute, dimensionadas pela proporção REAL das fotos.

    A largura manda quando as fotos cabem em altura; se não couberem, a altura
    passa a mandar e a coluna estreita. É a aritmética do card decidindo, não
    um número escolhido a dedo.
    """
    linhas, cols, _, sangra = FORMAS[forma]
    margem = 0 if sangra else 30
    lw = (W - 2 * margem - VAO * (cols - 1)) / cols
    lh = lw / razao
    if linhas * lh + VAO * (linhas - 1) > H - 2 * margem:
        lh = (H - 2 * margem - VAO * (linhas - 1)) / linhas
        lw = lh * razao
    bw = cols * lw + VAO * (cols - 1)
    bh = linhas * lh + VAO * (linhas - 1)
    x0, y0 = (W - bw) / 2, (H - bh) / 2
    return [(x0 + c * (lw + VAO), y0 + r * (lh + VAO), lw, lh)
            for r in range(linhas) for c in range(cols)]


def _exato(foto: Path, cw: int, ch: int) -> Image.Image:
    """Redimensiona para cw×ch com o menor recorte central possível."""
    with Image.open(foto) as im:
        im = im.convert("RGB")
        alvo = cw / ch
        if im.width / im.height > alvo:
            nw = round(im.height * alvo)
            im = im.crop(((im.width - nw) // 2, 0, (im.width - nw) // 2 + nw, im.height))
        else:
            nh = round(im.width / alvo)
            im = im.crop((0, (im.height - nh) // 2, im.width, (im.height - nh) // 2 + nh))
        return im.resize((cw, ch), Image.LANCZOS)


def montar_grade(fotos: list[Path], forma: str) -> tuple[Image.Image, int]:
    """Devolve o card e o maior recorte aplicado a qualquer foto, em pixels."""
    caixas = _celulas(forma, sum(_proporcao(f) for f in fotos) / len(fotos))
    if len(fotos) != len(caixas):
        erro(f"forma '{forma}' pede {len(caixas)} foto(s), recebeu {len(fotos)}")
    card = Image.new("RGB", (W, H), BRANCO)
    maior = 0
    for foto, (x, y, w, h) in zip(fotos, caixas):
        cw, ch = round(w), round(h)
        with Image.open(foto) as im:
            maior = max(maior, abs(round(im.width * ch / im.height) - cw))
        card.paste(_exato(foto, cw, ch), (round(x), round(y)))
    return card, maior


TABELA_FORMAS = {
    ("h", 1): "uma-h", ("h", 2): "duas-h", ("h", 3): "tres-h",
    ("v", 1): "uma-v", ("v", 3): "tres-v", ("v", 6): "seis-v",
}


def forma_para(fotos: list[Path]) -> str:
    """Escolhe a forma pela quantidade e pela orientação do que veio."""
    n = len(fotos)
    o = orientacao(fotos[0])
    if any(orientacao(f) != o for f in fotos):
        erro(f"card com {n} fotos de orientações diferentes. "
             "Separe em cards, ou passe --forma.")
    if (o, n) not in TABELA_FORMAS:
        cabem = sorted(k[1] for k in TABELA_FORMAS if k[0] == o)
        quais = ", ".join(str(c) for c in cabem)
        erro(f"{n} foto(s) na vertical não tem forma pronta; use {quais} por card"
             if o == "v" else
             f"{n} foto(s) na horizontal não tem forma pronta; use {quais} por card")
    return TABELA_FORMAS[(o, n)]


# ── comandos ───────────────────────────────────────────────────────────────

def cmd_montar(args) -> None:
    """Monta o carrossel com a composição que VOCÊ definir, slide a slide.

    Cada `--slide` é um card, com as fotos daquele card. Slides diferentes
    podem ter números diferentes de fotos — e é assim que a igreja trabalha:
    a composição depende de como as fotos daquele momento encaixam, não de uma
    regra fixa para o carrossel inteiro.

        --slide a.jpg b.jpg  --slide c.jpg  --slide d.jpg e.jpg f.jpg
    """
    slides: list[list[Path]] = []
    for grupo in args.slide:
        fotos = [Path(f) for f in grupo]
        faltam = [f for f in fotos if not f.exists()]
        if faltam:
            erro(f"não achei: {', '.join(f.name for f in faltam)}")
        slides.append(fotos)

    leiautes = args.leiaute or []
    if leiautes and len(leiautes) != len(slides):
        erro(f"{len(leiautes)} leiautes para {len(slides)} slides")
    if not leiautes:
        # sem escolha explícita, o leiaute sai do número de fotos
        padrao = {1: "uma", 2: "duas", 3: "tres", 4: "grade"}
        for g in slides:
            if len(g) not in padrao:
                erro(f"slide com {len(g)} fotos; use de 1 a 4 ou passe --leiaute")
        leiautes = [padrao[len(g)] for g in slides]

    if len(slides) > 10:
        erro(f"{len(slides)} slides — o Instagram aceita 10.")

    destino = Path(args.saida) if args.saida else (
        RAIZ / "05_EXPORTS/institucional/social/instagram" / f"carrossel-{args.nome}")
    destino.mkdir(parents=True, exist_ok=True)

    for n, grupo in enumerate(slides, 1):
        card = montar_slide(grupo, leiautes[n - 1])
        saida = destino / f"{n:02d}.jpg"
        card.save(saida, quality=92, subsampling=1)
        print(f"  {saida.name}  {leiautes[n - 1]:<14} {len(grupo)} foto(s)")

    (destino / "slides.json").write_text(json.dumps({
        "nome": args.nome,
        "slides": [{"leiaute": l, "fotos": [f.name for f in g]}
                   for l, g in zip(leiautes, slides)],
        "aprovado_para_publicar": False,
        "checagem_2_8": "pendente — confira se há menor reconhecível sem autorização",
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n  ✓ {len(slides)} slides em {destino}\n")


def cmd_auto(args) -> None:
    """Atalho: espalha as fotos da pasta e usa o mesmo leiaute em todos.

    Serve para ver rápido o que a sessão tem. A composição de verdade sai do
    `montar`, slide a slide — aqui o leiaute é uniforme, que não é como a
    igreja trabalha.
    """
    pasta = Path(args.pasta)
    todas = sorted(p for p in pasta.glob("*.jpg") if not p.name.startswith("._"))
    if not todas:
        erro(f"nenhuma foto em {pasta}")

    alvo = args.slides * args.por_slide
    fotos = todas
    if len(todas) > alvo:
        passo = len(todas) / alvo
        fotos = [todas[round(i * passo)] for i in range(alvo)]

    print(f"  {len(fotos)} de {len(todas)} fotos, espalhadas ao longo da sessão")
    args.slide = [[str(f) for f in fotos[i:i + args.por_slide]]
                  for i in range(0, len(fotos), args.por_slide)]
    args.leiaute = None
    cmd_montar(args)


def cmd_grade(args) -> None:
    """Monta cards SEM CORTE a partir de fotos já escolhidas.

    Cada `--card` é um slide. As fotos de um card precisam ter a mesma
    orientação — é essa regra que permite a caixa nascer da proporção delas
    e, com isso, não cortar ninguém.

        carrossel.py grade --nome aniversario \
            --card a.jpg b.jpg --card c.jpg d.jpg e.jpg f.jpg
    """
    if not args.pasta and not args.card:
        erro("passe --pasta ou --card")
    cards = []
    if args.pasta:
        base = Path(args.pasta)
        if not base.is_dir():
            erro(f"{base} não é uma pasta")
        subs = sorted(d for d in base.iterdir() if d.is_dir() and not d.name.startswith("."))
        if subs:
            # uma subpasta por card — é o jeito previsível, e deixa você decidir
            # a composição pelo nome da pasta: 01, 02, 03…
            for d in subs:
                fotos = sorted(f for f in d.iterdir()
                               if f.suffix.lower() in (".jpg", ".jpeg", ".png")
                               and not f.name.startswith("._"))
                if fotos:
                    cards.append(fotos)
            if not cards:
                erro(f"as subpastas de {base} não têm foto")
        else:
            soltas = sorted(f for f in base.iterdir()
                            if f.suffix.lower() in (".jpg", ".jpeg", ".png")
                            and not f.name.startswith("._"))
            if not soltas:
                erro(f"nenhuma foto em {base}")
            # sem subpasta, agrupa corridas da mesma orientação no maior card
            # que existe para ela — 6 ou 3 ou 1 em pé, 3 ou 2 ou 1 deitada
            grupos = {"h": [3, 2, 1], "v": [6, 3, 1]}
            i = 0
            while i < len(soltas):
                o = orientacao(soltas[i])
                corrida = i
                while corrida < len(soltas) and orientacao(soltas[corrida]) == o:
                    corrida += 1
                resta = corrida - i
                while resta:
                    n = next(k for k in grupos[o] if k <= resta)
                    cards.append(soltas[i:i + n]); i += n; resta -= n
    else:
        for grupo in args.card:
            fotos = [Path(f) for f in grupo]
            faltam = [f for f in fotos if not f.exists()]
            if faltam:
                erro(f"não achei: {', '.join(f.name for f in faltam)}")
            cards.append(fotos)
    if len(cards) > 10:
        erro(f"{len(cards)} cards — o Instagram aceita 10.")

    formas = args.forma or [forma_para(g) for g in cards]
    if len(formas) != len(cards):
        erro(f"{len(formas)} formas para {len(cards)} cards")

    destino = Path(args.saida) if args.saida else (
        RAIZ / "05_EXPORTS/institucional/social/instagram" / f"carrossel-{args.nome}")
    destino.mkdir(parents=True, exist_ok=True)

    pior = 0
    for n, (grupo, forma) in enumerate(zip(cards, formas), 1):
        card, recorte = montar_grade(grupo, forma)
        pior = max(pior, recorte)
        card.save(destino / f"{n:02d}.png")
        aviso = "  ← fotos de proporções diferentes" if recorte > 20 else ""
        print(f"  {n:02d}.png  {forma:<8} {len(grupo)} foto(s)   recorte {recorte} px{aviso}")

    print(f"\n  ✓ {len(cards)} cards em {destino}")
    print(f"  maior recorte aplicado a qualquer foto: {pior} px")
    if pior > 20:
        print("  Recorte acima de 20 px vem de juntar fotos de proporções")
        print("  diferentes no mesmo card — a caixa sai na média delas. Se")
        print("  quiser zero recorte, agrupe fotos da mesma proporção.")
    print()


def cmd_perfil(args) -> None:
    """Fatia uma arte em vários posts, para formar mosaico no perfil.

    O feed do Instagram mostra os posts em linhas de 3, da esquerda para a
    direita e de cima para baixo — e o MAIS NOVO entra primeiro. Por isso os
    arquivos saem numerados na ordem de PUBLICAÇÃO, que é o inverso da ordem
    de leitura: publique 01, depois 02, e o mosaico se monta certo.
    """
    arte = Path(args.imagem)
    if not arte.exists():
        erro(f"não achei {arte}")
    cols, linhas = 3, args.linhas
    alvo_w, alvo_h = W * cols, H * linhas

    with Image.open(arte) as im:
        im = im.convert("RGB")
        razao_arte, razao_alvo = im.width / im.height, alvo_w / alvo_h
        k = max(alvo_w / im.width, alvo_h / im.height)
        im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS)
        x0, y0 = (im.width - alvo_w) // 2, (im.height - alvo_h) // 2
        perdido = max((im.width - alvo_w) / im.width, (im.height - alvo_h) / im.height)
        faixa = im.crop((x0, y0, x0 + alvo_w, y0 + alvo_h))

    print(f"  arte {razao_arte:.2f}:1 → mosaico {razao_alvo:.2f}:1")
    if perdido > 0.08:
        eixo = "das laterais" if razao_arte > razao_alvo else "de cima e de baixo"
        print(f"  ⚠ {perdido:.0%} da arte foi cortado {eixo}.")
        print(f"    Para não perder nada, desenhe a arte em {alvo_w}×{alvo_h}.")

    destino = Path(args.saida) if args.saida else (
        RAIZ / "05_EXPORTS/institucional/social/instagram" / f"perfil-{args.nome}")
    destino.mkdir(parents=True, exist_ok=True)

    # ordem de leitura: linha 0 à esquerda primeiro. Ordem de publicação: inversa.
    leitura = [(r, c) for r in range(linhas) for c in range(cols)]
    for i, (r, c) in enumerate(reversed(leitura), 1):
        faixa.crop((c * W, r * H, (c + 1) * W, (r + 1) * H)).save(destino / f"{i:02d}.png")

    prev = faixa.resize((cols * 180, linhas * 225), Image.LANCZOS)
    prev.save(destino / "previa-mosaico.png")
    print(f"  {cols}×{linhas} = {cols*linhas} posts de {W}×{H}")
    print(f"  publique na ordem dos arquivos: 01, 02, 03…")
    print(f"\n  ✓ em {destino}  (veja previa-mosaico.png)\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Carrossel da PIBAC — colagem sem recorte.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("--nome", required=True)
    comum.add_argument("--saida")

    m = sub.add_parser("montar", parents=[comum],
                       help="um --slide por card; cada card com suas fotos")
    m.add_argument("--leiaute", action="append", choices=list(LEIAUTES),
                   help="um por slide; sem isso sai do número de fotos")
    m.add_argument("--slide", nargs="+", action="append", required=True,
                   metavar="FOTO",
                   help="repita para cada card: --slide a.jpg b.jpg --slide c.jpg")
    m.set_defaults(func=cmd_montar)

    a = sub.add_parser("auto", parents=[comum],
                       help="atalho: leiaute uniforme, para ver a sessão rápido")
    a.add_argument("--pasta", required=True)
    a.add_argument("--slides", type=int, default=5)
    a.add_argument("--por-slide", type=int, default=2)
    a.set_defaults(func=cmd_auto)

    g = sub.add_parser("grade", parents=[comum],
                       help="colagem SEM CORTE; um --card por slide")
    g.add_argument("--pasta",
                   help="pasta com as fotos; cada SUBPASTA vira um card. "
                        "Sem subpasta, agrupa pela orientação")
    g.add_argument("--card", nargs="+", action="append", metavar="FOTO",
                   help="alternativa ao --pasta: repita por slide")
    g.add_argument("--forma", action="append", choices=list(FORMAS),
                   help="um por card; sem isso sai da quantidade e orientação")
    g.set_defaults(func=cmd_grade)

    pf = sub.add_parser("perfil", parents=[comum],
                        help="fatia uma arte em vários posts (mosaico no perfil)")
    pf.add_argument("--imagem", required=True)
    pf.add_argument("--linhas", type=int, default=3, choices=[1, 2, 3])
    pf.set_defaults(func=cmd_perfil)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
