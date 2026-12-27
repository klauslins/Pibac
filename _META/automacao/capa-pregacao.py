#!/usr/bin/env python3
"""Gera a capa (thumbnail) do vídeo de pregação no YouTube.

A capa não é desenhada toda semana: é gerada. O que muda é o tema, a
referência e a foto — o resto sai de 00_BRAND/tokens/tokens.json, porque a
§2.11 do AGENTS.md proíbe escrever cor na mão.

A capa é vista pequena. No feed do YouTube ela aparece com ~246px de largura,
e no celular menos. Por isso o tema é curto, em caixa alta, e o contraste é
verificado contra o WCAG antes de salvar — se não passar, o script falha em
vez de entregar uma capa ilegível.

Uso:
    capa-pregacao.py --foto FOTO.jpg --tema "Diante do Apocalipse, adore" \
        --referencia "Apocalipse 22" --preletor "Pr. Moisés" --saida capa.jpg
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
TOKENS = RAIZ / "00_BRAND/tokens/tokens.json"
LOGO = RAIZ / "00_BRAND/logo/horizontal/png/logo-h-branco-v1.png"
FONTES = Path.home() / "Library/Fonts"

W, H = 1280, 720
MARGEM = 56
BRANCO = (255, 255, 255)


def _tokens() -> dict:
    """Lê as cores da marca. Nunca escreva hex na mão (§2.11)."""
    d = json.loads(TOKENS.read_text(encoding="utf-8"))

    def cava(no, caminho):
        for p in caminho:
            no = no[p]
        return no["$value"]

    return {
        "primaria": cava(d, ["cor", "marca", "primaria"]),
        "clara": cava(d, ["cor", "marca", "clara"]),
        "tinta": cava(d, ["cor", "neutra", "tinta"]),
    }


def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _lum(c: tuple[int, int, int]) -> float:
    def canal(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b) -> float:
    la, lb = _lum(a), _lum(b)
    claro, escuro = max(la, lb), min(la, lb)
    return (claro + 0.05) / (escuro + 0.05)


def fonte(peso: str, tam: int) -> ImageFont.FreeTypeFont:
    # A marca pede Archivo Expanded para display, mas ela não está instalada
    # nesta máquina. Montserrat Black é o mesmo fallback que telas-19-anos.py
    # já usava. Instalando a Archivo, troque aqui.
    return ImageFont.truetype(str(FONTES / f"Montserrat-{peso}.ttf"), tam)


def _cobrir(im: Image.Image, w: int, h: int) -> Image.Image:
    """Preenche w×h sem distorcer, cortando o excedente pelo centro."""
    r = max(w / im.width, h / im.height)
    nova = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (nova.width - w) // 2
    y = (nova.height - h) // 2
    return nova.crop((x, y, x + w, y + h))


def _quebrar(texto: str, f: ImageFont.FreeTypeFont, larg: int, d) -> list[str]:
    linhas, atual = [], ""
    for p in texto.split():
        teste = f"{atual} {p}".strip()
        if d.textlength(teste, font=f) <= larg or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def montar(foto: Path, tema: str, referencia: str, preletor: str,
           saida: Path) -> None:
    tk = _tokens()
    base = _cobrir(Image.open(foto).convert("RGB"), W, H)

    # Escurece só o que precisa: um véu diagonal que desce da esquerda.
    # Escurecer a imagem inteira mata a foto; não escurecer mata o texto.
    veu = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(veu)
    for y in range(H):
        for_baixo = y / H
        dv.line([(0, y), (W, y)], fill=int(205 * (0.30 + 0.70 * for_baixo)))
    veu = veu.filter(ImageFilter.GaussianBlur(40))
    escuro = Image.new("RGB", (W, H), _hex(tk["tinta"]))
    base = Image.composite(escuro, base, veu.point(lambda v: min(255, v)))
    base = ImageEnhance.Color(base).enhance(1.06)

    d = ImageDraw.Draw(base)
    # O texto ocupa só a coluna da esquerda. Ocupando a largura toda ele
    # atravessa o pregador, e a capa passa a disputar com a própria foto.
    larg = round(W * 0.60) - MARGEM

    # Tema: encolhe até caber em no máximo 3 linhas. Capa é vista pequena —
    # tema longo vira borrão.
    tam = 92
    while tam > 44:
        f = fonte("Black", tam)
        linhas = _quebrar(tema.upper(), f, larg, d)
        if len(linhas) <= 3:
            break
        tam -= 4
    alt_linha = round(tam * 1.10)

    f_ref = fonte("SemiBold", 34)
    f_pre = fonte("Medium", 28)

    bloco = len(linhas) * alt_linha + 18 + 34 + 10 + 28
    y = H - MARGEM - bloco

    # Portão de legibilidade — medido no FUNDO, antes de escrever.
    # Medir depois pega a própria letra branca e dá 1.00:1 sempre.
    faixa = base.crop((MARGEM, y, MARGEM + larg, H - MARGEM))
    faixa = faixa.filter(ImageFilter.GaussianBlur(6))
    pior = max(list(faixa.getdata()), key=_lum)
    r = contraste(BRANCO, pior)
    print(f"  contraste do texto na pior região: {r:.2f}:1", file=sys.stderr)
    if r < 4.5:
        print("  ✗ abaixo de 4.5:1 do WCAG AA — outra foto, ou aumente o véu",
              file=sys.stderr)
        sys.exit(1)


    d.text((MARGEM, y), referencia.upper(), font=f_ref, fill=_hex(tk["clara"]))
    y += 34 + 18
    for ln in linhas:
        d.text((MARGEM, y), ln, font=f, fill=BRANCO)
        y += alt_linha
    y += 10
    d.text((MARGEM, y), preletor, font=f_pre, fill=(225, 232, 238))

    # Logo no topo direito, pequeno — assina sem competir com o tema.
    if LOGO.exists():
        lg = Image.open(LOGO).convert("RGBA")
        alvo = 188
        lg = lg.resize((alvo, round(lg.height * alvo / lg.width)), Image.LANCZOS)
        base.paste(lg, (W - MARGEM - lg.width, MARGEM), lg)

    saida.parent.mkdir(parents=True, exist_ok=True)
    base.save(saida, quality=92, subsampling=0)
    kb = saida.stat().st_size / 1024
    print(f"  ✓ {saida}  {W}×{H}  {kb:.0f} KB", file=sys.stderr)
    if kb > 2048:
        print("  ! acima de 2 MB, o limite do YouTube", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", required=True, type=Path)
    ap.add_argument("--tema", required=True)
    ap.add_argument("--referencia", required=True)
    ap.add_argument("--preletor", required=True)
    ap.add_argument("--saida", required=True, type=Path)
    a = ap.parse_args()
    montar(a.foto, a.tema, a.referencia, a.preletor, a.saida)


if __name__ == "__main__":
    main()
