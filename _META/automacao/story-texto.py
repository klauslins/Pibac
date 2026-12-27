#!/usr/bin/env python3
"""Aplica texto sobre uma base de Stories (1080x1920).

Tipografia, cor e espaçamento saem de 00_BRAND/tokens/tokens.json (§2.11).
O rem é convertido para a escala da peça: o Stories tem 1080 px de largura e é
visto num telefone de ~390 pt, então 1rem = 16 * 1080/390 px. Nada é medido
"no olho".

A cortina (scrim) atrás do texto não tem opacidade fixa: o script procura a
MENOR opacidade que faz o branco bater 4,5:1 contra o pior pixel sob o texto.
Se nem a 0,80 passar, ele não salva.

Uso: story-texto.py <conteudo.json> <pasta-de-saida>
"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/Library/Python/3.9/lib/python/site-packages"))
from PIL import Image, ImageDraw, ImageFont, ImageFilter  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOKENS = os.path.join(RAIZ, "00_BRAND", "tokens", "tokens.json")
FONTES = os.path.expanduser("~/Library/Fonts")
W, H = 1080, 1920
SEGURO_TOPO, SEGURO_BASE = 250, 1670      # fora disso a interface do Stories cobre
REM = round(16 * W / 390)                 # escala do rem nesta peça
ALVO = 4.5                                # AA para texto corrido


def tokens():
    d = json.load(open(TOKENS, encoding="utf-8"))

    def pega(c):
        no = d
        for p in c.split("."):
            no = no[p]
        v = no["$value"]
        while isinstance(v, str) and v.startswith("{"):
            v = pega(v[1:-1])
        return v
    return pega


def px(v):
    v = str(v).strip()
    if v.endswith("rem"):
        return int(round(float(v[:-3]) * REM))
    if v.endswith("px"):
        return int(round(float(v[:-2])))
    return int(round(float(v)))


def hexa(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))


def lum(c):
    def f(v):
        v /= 255.0
        return v/12.92 if v <= 0.03928 else ((v+0.055)/1.055) ** 2.4
    return 0.2126*f(c[0]) + 0.7152*f(c[1]) + 0.0722*f(c[2])


def contraste(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la+0.05)/(lb+0.05)


def fonte(peso, tam):
    caminho = os.path.join(FONTES, "Montserrat-%s.ttf" % peso)
    if not os.path.exists(caminho):
        raise SystemExit("falta a fonte %s" % caminho)
    return ImageFont.truetype(caminho, tam)


def quebrar(texto, f, larg, d):
    linhas, atual = [], ""
    for p in texto.split():
        teste = (atual + " " + p).strip()
        if d.textlength(teste, font=f) <= larg or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def montar(item, t, larg, d, escala):
    """Devolve a lista de (linhas, fonte, altura_linha, espaco_depois, caixa_alta)."""
    def tam(chave):
        return max(20, int(round(px(t("fonte.tamanho." + chave)) * escala)))
    blocos = []
    if item.get("titulo"):
        f = fonte("Black", tam("lg"))
        al = int(round(f.size * float(t("fonte.entrelinha.colada"))))
        blocos.append((quebrar(item["titulo"].upper(), f, larg, d), f, al,
                       px(t("espaco.6")), True))
    if item.get("versiculo"):
        f = fonte("Medium", tam("lg"))
        al = int(round(f.size * float(t("fonte.entrelinha.apertada"))))
        blocos.append((quebrar("“%s”" % item["versiculo"], f, larg, d), f, al,
                       px(t("espaco.3")), False))
    if item.get("referencia"):
        f = fonte("SemiBold", tam("xs"))
        al = int(round(f.size * float(t("fonte.entrelinha.apertada"))))
        blocos.append((quebrar(item["referencia"].upper(), f, larg, d), f, al,
                       px(t("espaco.6")), True))
    f = fonte("Regular", tam("sm"))
    al = int(round(f.size * float(t("fonte.entrelinha.media"))))
    for i, par in enumerate(item["corpo"]):
        ultimo = i == len(item["corpo"]) - 1
        blocos.append((quebrar(par, f, larg, d), f, al,
                       0 if ultimo else px(t("espaco.3")), False))
    altura = sum(len(l)*al + dep for l, _, al, dep, _ in blocos)
    return blocos, altura


def cortina(base, inicio, pleno, alfa):
    """Transparente em `inicio`, opacidade cheia já em `pleno` (topo do texto),
    e constante daí para baixo — o bloco de texto fica coberto por igual."""
    masc = Image.new("L", (1, H), 0)
    for y in range(H):
        if y <= inicio:
            v = 0
        elif y >= pleno:
            v = int(round(255 * alfa))
        else:
            k = (y - inicio) / max(1, (pleno - inicio))
            v = int(round(255 * alfa * (k ** 0.85)))
        masc.putpixel((0, y), v)
    masc = masc.resize((W, H))
    escuro = Image.new("RGB", (W, H), hexa("#000000"))
    return Image.composite(escuro, base, masc)


def main():
    conteudo = json.load(open(sys.argv[1], encoding="utf-8"))
    saida = sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    t = tokens()
    mx = px(t("espaco.6"))
    larg = W - 2*mx
    branco = hexa(t("cor.texto.invertido"))

    for item in conteudo:
        base = Image.open(item["base"]).convert("RGB")
        if base.size != (W, H):
            raise SystemExit("base %s nao e 1080x1920" % item["base"])
        d0 = ImageDraw.Draw(base)

        escala = 1.0
        while True:
            blocos, altura = montar(item, t, larg, d0, escala)
            y0 = SEGURO_BASE - altura
            if y0 >= SEGURO_TOPO or escala < 0.72:
                break
            escala -= 0.04
        if y0 < SEGURO_TOPO:
            raise SystemExit("%s: o texto nao cabe nem reduzido" % item["arquivo"])

        # menor cortina que faz o branco bater o alvo sob o texto
        alfa = 0.0
        while alfa <= 0.80001:
            img = base if alfa == 0 else cortina(
                base, max(0, y0 - px(t("espaco.16"))), y0, alfa)
            z = img.crop((mx, y0, W-mx, SEGURO_BASE)).filter(ImageFilter.GaussianBlur(3))
            r = contraste(branco, max(list(z.getdata()), key=lum))
            if r >= ALVO:
                break
            alfa += 0.05
        if r < ALVO:
            raise SystemExit("%s: nem com cortina 0,80 chega a %.1f:1 (deu %.2f)"
                             % (item["arquivo"], ALVO, r))

        d = ImageDraw.Draw(img)
        y = y0
        for linhas, f, al, dep, _alta in blocos:
            for ln in linhas:
                d.text((mx, y), ln, font=f, fill=branco)
                y += al
            y += dep
        arq = os.path.join(saida, item["arquivo"])
        img.save(arq, quality=93, subsampling=1)
        print("%-40s escala %.2f  cortina %.2f  contraste %.2f:1  texto y%d-%d"
              % (item["arquivo"], escala, alfa, r, y0, SEGURO_BASE))


if __name__ == "__main__":
    main()
