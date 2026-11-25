#!/usr/bin/env python3
"""Peças de aviso e convite em fundo chapado (sem foto).

Cor, tipografia e espaçamento saem de 00_BRAND/tokens/tokens.json (§2.11) e a
regra de qual fundo usar sai de 00_BRAND/cores/paleta.md:

    convite, chamada, evento   -> fundo MARCA  #007CC2, texto branco puro
    texto, informação, reflexão-> fundo AREIA  #EFEAE4, marca nos títulos
    slide, rodapé, barra       -> fundo PROFUNDA #475E6B, texto areia

Sobre a marca o texto é BRANCO PURO — areia reprova em texto corrido (3,77:1).
O script confere o contraste de cada bloco contra o fundo e recusa salvar
abaixo de 4,5:1 para texto corrido e 3,0:1 para texto grande (>= 24px @1x).

Uso: aviso-peca.py <conteudo.json> <pasta-de-saida>
"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/Library/Python/3.9/lib/python/site-packages"))
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOKENS = os.path.join(RAIZ, "00_BRAND", "tokens", "tokens.json")
LOGOS = os.path.join(RAIZ, "00_BRAND", "logo", "horizontal", "png")
FONTES = os.path.expanduser("~/Library/Fonts")

FORMATOS = {"feed": (1080, 1350), "story": (1080, 1920), "quadrado": (1080, 1080)}
# a interface do Stories cobre topo e base; no feed a margem é só respiro
SEGURO = {"story": (250, 1670), "feed": (0, 1350), "quadrado": (0, 1080)}
ALVO_CORRIDO, ALVO_GRANDE = 4.5, 3.0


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


def hexa(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contraste(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def fonte(familia, peso, tam):
    arq = {"display": "Archivo_Expanded-%s.ttf", "texto": "Montserrat-%s.ttf"}[familia] % peso
    caminho = os.path.join(FONTES, arq)
    if not os.path.exists(caminho):
        raise SystemExit("falta a fonte %s" % caminho)
    return ImageFont.truetype(caminho, tam)


def quebrar(texto, f, larg, d, tracking=0):
    linhas, atual = [], ""
    for p in texto.split():
        teste = (atual + " " + p).strip()
        if largura(teste, f, d, tracking) <= larg or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def largura(txt, f, d, tracking=0):
    return d.textlength(txt, font=f) + tracking * max(0, len(txt) - 1)


def escrever(d, xy, txt, f, cor, tracking=0, centro=None):
    if tracking == 0:
        if centro is not None:
            w = d.textlength(txt, font=f)
            xy = (centro - w / 2, xy[1])
        d.text(xy, txt, font=f, fill=cor)
        return
    w = largura(txt, f, d, tracking)
    x = centro - w / 2 if centro is not None else xy[0]
    for ch in txt:
        d.text((x, xy[1]), ch, font=f, fill=cor)
        x += d.textlength(ch, font=f) + tracking


def main():
    conteudo = json.load(open(sys.argv[1], encoding="utf-8"))
    saida = sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    t = tokens()

    # (fundo, corpo, acento pequeno, titulo grande)
    # sobre a MARCA tudo e branco puro: a clara da 2,88:1 e a areia 3,77:1 — as duas
    # reprovam em texto corrido. A hierarquia vem de corpo, peso e tracking (paleta.md).
    # sobre a AREIA o titulo grande pode ser a marca (3,77:1 passa em texto grande),
    # mas o texto pequeno precisa do azul profundo.
    FUNDOS = {
        "marca":    (t("cor.marca.primaria"), "#FFFFFF", "#FFFFFF", "#FFFFFF"),
        "areia":    (t("cor.neutra.areia"), t("cor.neutra.tinta"),
                     t("cor.marca.profunda"), t("cor.marca.primaria")),
        # sobre a profunda a areia da 4,35:1 — passa em titulo grande, reprova em
        # texto corrido. Corpo e acento vao de branco puro (6,77:1).
        "profunda": (t("cor.marca.profunda"), "#FFFFFF",
                     "#FFFFFF", t("cor.neutra.areia")),
        # neutro escuro e fosco, sem azulado: branco da 14,9:1, areia 12,5:1
        "tinta":    (t("cor.neutra.tinta"), "#FFFFFF",
                     t("cor.marca.clara"), t("cor.neutra.areia")),
    }

    for item in conteudo:
        fmt = item.get("formato", "feed")
        W, H = FORMATOS[fmt]
        rem = round(16 * W / 390)
        topo, base = SEGURO[fmt]
        if fmt != "story":
            topo, base = 0, H

        def px(v, escala=1.0):
            v = str(v).strip()
            n = float(v[:-3]) * rem if v.endswith("rem") else float(v.rstrip("px"))
            return int(round(n * escala))

        fundo_hex, texto_hex, acento_hex, titulo_hex = FUNDOS[item.get("fundo", "areia")]
        fundo, texto, acento = hexa(fundo_hex), hexa(texto_hex), hexa(acento_hex)
        cor_titulo = hexa(titulo_hex)
        apoio = hexa(t("cor.marca.apoio"))

        faixa = item.get("faixa_foto")   # foto so no rodape, sem texto por cima
        if faixa and item.get("foto"):
            pass
        if item.get("foto") and not os.path.isabs(item["foto"]):
            item["foto"] = os.path.join(RAIZ, item["foto"])   # relativo a raiz do repo
        if item.get("foto") and not faixa:
            # cobre o quadro sem deformar e recebe um veu da cor de fundo; a
            # opacidade do veu nao e chutada: sobe ate o texto bater o alvo
            fo = Image.open(item["foto"]).convert("RGB")
            k = max(W / fo.width, H / fo.height)
            fo = fo.resize((int(round(fo.width * k)), int(round(fo.height * k))), Image.LANCZOS)
            # foco_y: 0 pega o topo da foto, 1 a base. O padrao (0,5) centraliza,
            # o que num 10mm joga metade do quadro no teto.
            fy = float(item.get("foco_y", 0.5))
            oy = int(round((fo.height - H) * min(1.0, max(0.0, fy))))
            ox = (fo.width - W) // 2
            fo = fo.crop((ox, oy, ox + W, oy + H))
            if item.get("desfoque"):
                # desfoque em fracao da largura, nao em pixel solto: a peca pode
                # mudar de tamanho que o efeito continua o mesmo
                fo = fo.filter(ImageFilter.GaussianBlur(
                    max(1, int(round(W * float(item["desfoque"]))))))
            base_foto = fo
        else:
            base_foto = None
        img = Image.new("RGB", (W, H), fundo)
        d = ImageDraw.Draw(img)
        marg = px(t("espaco.12"))
        larg = W - 2 * marg
        meio = W / 2
        if faixa:
            # o texto so ocupa o que sobra acima da faixa
            base = int(round(H * (1.0 - float(faixa.get("altura", 0.40)))))

        escala = float(item.get("escala", 1.0))
        while True:
            blocos, alt_total = [], 0

            def add(tipo, txt, familia, peso, chave, cor, tracking=0, espaco="espaco.6",
                    entre="fonte.entrelinha.apertada", caixa=False, medida=1.0):
                nonlocal alt_total
                if not txt:
                    return
                f = fonte(familia, peso, max(14, px(t("fonte.tamanho." + chave), escala)))
                tr = tracking * f.size
                linhas = quebrar(txt.upper() if caixa else txt, f, larg * medida, d, tr)
                al = int(round(f.size * float(t(entre))))
                dep = px(t(espaco), escala)
                blocos.append((linhas, f, al, dep, cor, tr))
                alt_total += len(linhas) * al + dep

            def regra(cor, espaco="espaco.8", larg_frac=0.18):
                nonlocal alt_total
                h = max(2, px("2px"))
                blocos.append(("regra", cor, h, px(t(espaco), escala), larg_frac, 0))
                alt_total += h + px(t(espaco), escala)

            if item.get("logo"):
                arq = os.path.join(LOGOS, item["logo"])
                lg = Image.open(arq).convert("RGBA")
                lw = int(round(W * float(item.get("logo_largura", 0.30))))
                lh = int(round(lg.height * lw / lg.width))
                lg = lg.resize((lw, lh), Image.LANCZOS)
                blocos.append(("logo", lg, lh, px(t("espaco.12"), escala), 0, 0))
                alt_total += lh + px(t("espaco.12"), escala)

            add("sobre", item.get("sobretitulo"), "texto", "SemiBold", "sm", acento,
                tracking=float(t("fonte.tracking.largo").rstrip("em")), espaco="espaco.4",
                caixa=True)
            add("titulo", item.get("titulo"), "display", item.get("titulo_peso", "Bold"),
                item.get("titulo_tam", "4xl"), cor_titulo,
                # 'colada' (0,92) encosta o til e a cedilha na linha de cima em caixa alta
                entre=item.get("titulo_entre", "fonte.entrelinha.apertada"),
                espaco="espaco.8", caixa=True)
            if item.get("versiculo"):
                regra(apoio)
                # medida mais estreita que o resto: evita a ultima palavra orfa
                add("vers", "“%s”" % item["versiculo"], "texto", "MediumItalic", "lg",
                    texto, entre="fonte.entrelinha.media", espaco="espaco.3",
                    medida=float(item.get("medida_versiculo", 0.84)))
                add("ref", item.get("referencia"), "texto", "SemiBold", "xs", acento,
                    tracking=float(t("fonte.tracking.largo").rstrip("em")),
                    espaco="espaco.12", caixa=True)
            if item.get("destaque"):
                regra(apoio)
                add("dest", item["destaque"], "display", "Bold",
                    item.get("destaque_tam", "3xl"), cor_titulo,
                    entre="fonte.entrelinha.colada", espaco="espaco.2", caixa=True)
            add("sub", item.get("subdestaque"), "texto", "SemiBold", "xl", acento,
                tracking=float(t("fonte.tracking.largo").rstrip("em")),
                espaco="espaco.8", caixa=True)
            for i, par in enumerate(item.get("nota", [])):
                add("nota", par, "texto", "Medium", "lg", texto,
                    entre="fonte.entrelinha.media",
                    espaco="espaco.3" if i < len(item["nota"]) - 1 else "espaco.4")

            alt_total -= blocos[-1][3] if blocos else 0
            folga = 2 * px(t("espaco.8" if faixa else "espaco.12"))
            if alt_total <= (base - topo) - folga or escala < 0.42:
                break
            escala -= 0.04
        if alt_total > (base - topo):
            # antes isso transbordava calado: o logo saia por cima e a ultima
            # linha caia dentro da faixa de foto
            raise SystemExit("%s: o texto nao cabe em %dpx nem reduzido (precisa de %d)"
                             % (item["arquivo"], base - topo, alt_total))

        # contraste de cada bloco contra o fundo
        pior = None
        for b in blocos:
            if b[0] in ("regra", "logo"):
                continue
            _linhas, f, _al, _dep, cor, _tr = b
            r = contraste(cor, fundo)
            alvo = ALVO_GRANDE if f.size >= 24 * (W / 390) / 2.4 else ALVO_CORRIDO
            if pior is None or r - alvo < pior[0]:
                pior = (r - alvo, r, alvo, f.size)
            if r < alvo:
                raise SystemExit("%s: contraste %.2f:1 abaixo de %.1f:1 (corpo %dpx)"
                                 % (item["arquivo"], r, alvo, f.size))

        if faixa:
            fh = H - base
            fo = Image.open(item["foto"]).convert("RGB")
            k = max(W / fo.width, fh / fo.height)
            fo = fo.resize((int(round(fo.width * k)), int(round(fo.height * k))), Image.LANCZOS)
            fy = float(faixa.get("foco_y", 0.85))
            oy = int(round((fo.height - fh) * min(1.0, max(0.0, fy))))
            ox = (fo.width - W) // 2
            fo = fo.crop((ox, oy, ox + W, oy + fh))
            if faixa.get("raio"):
                r = px(t(faixa["raio"]))
                m = Image.new("L", (W, fh), 0)
                ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, fh + r], radius=r, fill=255)
                img.paste(fo, (0, base), m)
            else:
                img.paste(fo, (0, base))
            d = ImageDraw.Draw(img)

        y = topo + ((base - topo) - alt_total) / 2
        if base_foto is not None:
            # pelicula da cor de fundo em gradiente: leve no topo, cheia atras do
            # texto. A opacidade cheia nao e chutada — sobe ate o texto bater 4,5:1
            # contra o PIOR pixel da faixa, e o topo fica num degrau abaixo.
            y0 = int(max(0, y - px(t("espaco.8"))))
            y1 = int(min(H, y + alt_total + px(t("espaco.8"))))
            degrau = float(item.get("veu_degrau", 0.30))
            alfa = float(item.get("veu_min", 0.45))

            # "multiplicar": o pixel mais claro que pode sair e a propria cor da
            # pelicula, entao o branco sobre a marca fica nos 4,50:1 do manual,
            # mesmo onde a foto estoura. "chapado" clareia e nao aguenta a marca.
            tinta_f = Image.new("RGB", (W, H), fundo)
            cheia = (ImageChops.multiply(base_foto, tinta_f)
                     if item.get("modo", "multiplicar") == "multiplicar" else tinta_f)

            def pelicula(a):
                topo_a = max(0.0, a - degrau)
                m = Image.new("L", (1, H))
                for yy in range(H):
                    if yy >= y0:
                        v = a
                    else:
                        k = yy / max(1, y0)
                        v = topo_a + (a - topo_a) * (k ** 1.6)
                    m.putpixel((0, yy), int(round(255 * v)))
                m = m.resize((W, H))
                return Image.composite(cheia, base_foto, m)

            while alfa <= 1.00001:
                img = pelicula(alfa)
                faixa = img.crop((marg, y0, W - marg, y1))
                # texto claro -> o pior fundo e o MAIS CLARO; texto escuro, o mais escuro
                claro = lum(texto) > 0.5
                pior_px = (max if claro else min)(list(faixa.getdata()), key=lum)
                r = contraste(texto, pior_px)
                if r >= ALVO_CORRIDO:
                    break
                alfa += 0.03
            if r < ALVO_CORRIDO:
                raise SystemExit("%s: nem com pelicula cheia o texto bate %.1f:1 (deu %.2f)"
                                 % (item["arquivo"], ALVO_CORRIDO, r))
            print("   pelicula %.2f (topo %.2f) sobre a foto, pior pixel %.2f:1"
                  % (alfa, max(0.0, alfa - degrau), r))
            d = ImageDraw.Draw(img)
        for b in blocos:
            if b[0] == "regra":
                _, cor, h, dep, frac, _ = b
                lw = W * frac
                d.rectangle([meio - lw / 2, y, meio + lw / 2, y + h - 1], fill=cor)
                y += h + dep
                continue
            if b[0] == "logo":
                _, lg, lh, dep, _, _ = b
                img.paste(lg, (int(round(meio - lg.width / 2)), int(round(y))), lg)
                y += lh + dep
                continue
            linhas, f, al, dep, cor, tr = b
            for ln in linhas:
                escrever(d, (0, y), ln, f, cor, tracking=tr, centro=meio)
                y += al
            y += dep

        arq = os.path.join(saida, item["arquivo"])
        img.save(arq)
        print("%-46s %s  escala %.2f  pior contraste %.2f:1 (alvo %.1f)"
              % (item["arquivo"], "x".join(map(str, (W, H))), escala, pior[1], pior[2]))


if __name__ == "__main__":
    main()
