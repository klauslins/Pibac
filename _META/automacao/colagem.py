#!/usr/bin/env python3
"""Colagem em grade para Stories (1080x1920).

Três modelos, tirados das referências aprovadas por Klaus em 08/11/2026:
  a  2 colunas x 3 linhas  — 6 fotos, retrato
  b  2 colunas x 2 linhas  — 4 fotos, retrato alto
  c  1 coluna  x 2 linhas  — 2 fotos quadradas, margem larga
  d  1 coluna  x 3 linhas  — 3 fotos deitadas na proporção original,
                             canto mais redondo e mais fundo à mostra

Cor, raio e espaçamento saem de 00_BRAND/tokens/tokens.json (AGENTS.md §2.11).
Nenhum valor é escrito à mão aqui.

O corte é centralizado, como deve ser. A única exceção é a cabeça: o detector
nativo do macOS (Vision, binário `rostos` ao lado deste arquivo) acha os rostos e,
SÓ SE o corte central fosse cortar a cabeça, o quadro sobe o mínimo necessário
para salvá-la. Nada mais se move — reenquadrar foto que já estava boa foi o erro
da v2 de 08/11/2026.

Uso:
  colagem.py <modelo> <saida.jpg> <foto1> <foto2> ...
"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/Library/Python/3.9/lib/python/site-packages"))
from PIL import Image, ImageDraw  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOKENS = os.path.join(RAIZ, "00_BRAND", "tokens", "tokens.json")
W, H = 1080, 1920
BASE_REM = 16          # 1rem = 16px
SS = 4                 # supersampling da máscara, para o canto não seitar


def tokens():
    with open(TOKENS, encoding="utf-8") as f:
        d = json.load(f)

    def pega(caminho):
        no = d
        for parte in caminho.split("."):
            no = no[parte]
        v = no["$value"]
        while isinstance(v, str) and v.startswith("{"):
            v = pega(v[1:-1])
        return v

    return pega


def px(valor):
    """rem -> px. Recusa qualquer unidade que não saiba converter."""
    if isinstance(valor, (int, float)):
        return int(valor)
    v = valor.strip()
    if v.endswith("rem"):
        return int(round(float(v[:-3]) * BASE_REM))
    if v.endswith("px"):
        return int(round(float(v[:-2])))
    raise ValueError("unidade desconhecida no token: %r" % valor)


def hexa(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def rostos(caminhos):
    """Caixas de rosto por foto, normalizadas, origem no topo-esquerda."""
    exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rostos")
    if os.environ.get("COLAGEM_SEM_ROSTO") == "1":
        return {c: [] for c in caminhos}
    if not os.path.exists(exe):
        sys.stderr.write("aviso: detector de rosto ausente — corte central\n")
        return {c: [] for c in caminhos}
    import subprocess
    saida = subprocess.run([exe] + list(caminhos), capture_output=True, text=True).stdout
    mapa = {c: [] for c in caminhos}
    for linha in saida.splitlines():
        if "\t" not in linha:
            continue
        cam, caixas = linha.split("\t", 1)
        if caixas.strip() in ("", "ERRO"):
            continue
        mapa[cam] = [tuple(float(v) for v in b.split(",")) for b in caixas.split(";")]
    return mapa


def cobrir(im, lw, lh, faces=()):
    """Preenche lw x lh sem distorcer, cortando pelo centro."""
    im = im.convert("RGB")
    W0, H0 = im.width, im.height
    ri, rl = W0 / H0, lw / lh
    if ri > rl:                                   # sobra largura: corta nos lados
        cw = max(1, int(round(H0 * rl)))
        x = (W0 - cw) // 2                         # centralizado, o padrão
        if faces:
            esq = min(f[0] for f in faces) * W0
            dir_ = max(f[0] + f[2] for f in faces) * W0
            if dir_ - esq <= cw:                   # cabem todos: só não corte nenhum
                if x > esq:
                    x = int(round(esq))
                elif x + cw < dir_:
                    x = int(round(dir_ - cw))
        x = max(0, min(x, W0 - cw))
        desloc = x - (W0 - cw) // 2
        sys.stderr.write("   %s\n" % ("deslocou %+d px para nao cortar rosto" % desloc
                                       if desloc else "corte central mantido"))
        im = im.crop((x, 0, x + cw, H0))
    else:                                         # sobra altura: corta topo/base
        ch = max(1, int(round(W0 / rl)))
        y = (H0 - ch) // 2                         # centralizado, o padrão
        if faces:
            topo_rosto = min(f[1] for f in faces)
            alt_rosto = max(f[3] for f in faces)
            # a cabeça começa acima da caixa do Vision: reserva 0.75 da altura dela
            topo_cabeca = int(round((topo_rosto - 0.75 * alt_rosto) * H0))
            if y > topo_cabeca:                    # só então, e só o necessário
                y = topo_cabeca
        y = max(0, min(y, H0 - ch))
        desloc = y - (H0 - ch) // 2
        if desloc:
            sys.stderr.write("   subiu %d px para nao cortar a cabeca\n" % -desloc)
        else:
            sys.stderr.write("   corte central mantido\n")
        im = im.crop((0, y, W0, y + ch))
    return im.resize((lw, lh), Image.LANCZOS)


def cantos(im, raio):
    m = Image.new("L", (im.width * SS, im.height * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle(
        (0, 0, im.width * SS - 1, im.height * SS - 1), radius=raio * SS, fill=255)
    m = m.resize(im.size, Image.LANCZOS)
    fora = Image.new("RGBA", im.size, (0, 0, 0, 0))
    fora.paste(im, (0, 0))
    fora.putalpha(m)
    return fora


def grade(modelo, t):
    """Devolve (colunas, linhas, margem_x, margem_y, respiro)."""
    if modelo == "a":
        cols, rows = 2, 3
        mx = my = px(t("espaco.6"))
        gap = px(t("espaco.4"))
    elif modelo == "b":
        cols, rows = 2, 2
        mx = my = px(t("espaco.6"))
        gap = px(t("espaco.4"))
    elif modelo == "c":
        cols, rows = 1, 2
        mx = px(t("espaco.24"))
        gap = px(t("espaco.8"))
        cw = (W - 2 * mx - gap * (cols - 1)) // cols
        my = (H - rows * cw - gap * (rows - 1)) // 2   # células quadradas
        return cols, rows, mx, my, gap
    elif modelo == "d":
        cols, rows = 1, 3
        mx = px(t("espaco.12"))
        gap = px(t("espaco.6"))
        return cols, rows, mx, None, gap        # altura vem da foto
    else:
        raise SystemExit("modelo deve ser a, b, c ou d")
    return cols, rows, mx, my, gap


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    modelo, saida, fotos = sys.argv[1], sys.argv[2], sys.argv[3:]
    t = tokens()
    cols, rows, mx, my, gap = grade(modelo, t)
    precisa = cols * rows
    if len(fotos) != precisa:
        raise SystemExit("modelo %s pede %d fotos, recebi %d" % (modelo, precisa, len(fotos)))

    cw = (W - 2 * mx - gap * (cols - 1)) // cols
    if modelo == "d":
        with Image.open(fotos[0]) as _p:
            ch = int(round(cw * _p.height / _p.width))   # proporção original: não corta
        my = (H - rows * ch - gap * (rows - 1)) // 2
        if my < 0:
            raise SystemExit("as 3 fotos nao cabem em 1920 px nessa proporcao")
        raio = px(t("raio.xl"))                          # o canto mais redondo do brand
    else:
        ch = (H - 2 * my - gap * (rows - 1)) // rows
        raio = px(t("raio.lg"))
    fundo = hexa(t("cor.neutra.areia"))

    mapa = rostos(fotos)
    folha = Image.new("RGB", (W, H), fundo)
    for i, caminho in enumerate(fotos):
        c, r = i % cols, i // cols
        x = mx + c * (cw + gap)
        y = my + r * (ch + gap)
        im = Image.open(caminho)
        corte = cobrir(im, cw, ch, mapa.get(caminho, ()))
        peca = cantos(corte, raio)
        folha.paste(peca, (x, y), peca)
        corte.save(os.path.join(os.path.dirname(os.path.abspath(saida)),
                                ".celula-%d.jpg" % i), quality=95)
    folha.save(saida, quality=92, subsampling=1)
    print("%s  %dx%d  modelo %s  %d fotos  celula %dx%d  raio %d  fundo %s"
          % (saida, W, H, modelo, len(fotos), cw, ch, raio, t("cor.neutra.areia")))


if __name__ == "__main__":
    main()
