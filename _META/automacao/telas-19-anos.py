#!/usr/bin/env python3
"""Gera as telas estáticas dos 19 Anos para o telão e a transmissão.

Tudo sai dos PNGs da campanha e dos tokens medidos — o lettering nunca é
redigitado nem redesenhado (§2.12 do AGENTS.md vale para ele também).

A regra de cor que manda aqui: laranja sobre o azul dá 2,01:1 e não serve
para texto lido. Todo horário, data e informação sai em BRANCO (5,04:1).
Creme (3,99:1) só em corpo grande.

Uso:
    telas-19-anos.py [--vertical]      # 1920x1080, ou 1080x1920 com a flag
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
ASSETS = RAIZ / "04_PRODUCTION/19-anos-2026/identidade/assets"
SAIDA = RAIZ / "05_EXPORTS/19-anos-2026/telao"
FONTES = Path.home() / "Library/Fonts"

AZUL = (0x18, 0x76, 0xA4)
BRANCO = (255, 255, 255)
CREME = (0xE7, 0xE9, 0xA8)
LARANJA = (0xFE, 0x81, 0x00)

# Largura do lockup "19 Anos + PIBAC", em fração da largura do quadro.
# A primeira versão usava 0,20 e o rodapé não lia do fundo do templo: a
# marca tem 1921x235, então 20% deixa a arte com 47px de altura e o nome da
# igreja vira borrão. Medido em tela: 0,46 é onde a idade e a marca voltam a
# ser reconhecíveis à distância.
LOCKUP_RODAPE = 0.46
LOCKUP_TOPO = 0.40

# Fundo texturizado. O azul chapado ficou sem profundidade; a referência que o
# Klaus trouxe (e as três do Pinterest) resolve com grão + uma fonte de luz +
# cantos escurecidos. O arquivo de origem é um gradiente azul com grão.
FUNDO_ORIGEM = Path.home() / "Downloads/abstract-blue-gradient-background.jpg"
# fundos já tratados, exportados para quem for animar:
#   assets/fundo-19-anos-1920x1080-v1.jpg  e  -1080x1920-v1.jpg

# Quanto do contraste original do arquivo se mantém. Medido: com a vinheta,
# 0,85 deixa a pior REGIÃO da tela em 4,55:1 contra branco — passa AA e
# preserva a textura. Medir pelo pixel mais claro foi erro: um grão isolado
# de 1px não atrapalha leitura, região clara atrapalha.
FUNDO_K = 0.85
FUNDO_VINHETA = 0.30


def fonte(peso: str, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTES / f"Montserrat-{peso}.ttf"), tam)


def png(nome: str) -> Image.Image:
    return Image.open(ASSETS / nome).convert("RGBA")


def encaixar(im: Image.Image, larg: int) -> Image.Image:
    return im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)


def centro(d: ImageDraw.ImageDraw, y: int, txt: str, f, cor, W: int,
           espaco: float = 0) -> int:
    """Escreve centralizado e devolve o y de baixo."""
    if espaco:
        larg = sum(d.textlength(c, font=f) + espaco for c in txt) - espaco
        x = (W - larg) / 2
        for c in txt:
            d.text((x, y), c, font=f, fill=cor)
            x += d.textlength(c, font=f) + espaco
    else:
        larg = d.textlength(txt, font=f)
        d.text(((W - larg) / 2, y), txt, font=f, fill=cor)
    return y + round(f.size * 1.2)


def _tratar_fundo(W: int, H: int) -> Image.Image:
    """Prepara o fundo texturizado: recorte, cor da marca e vinheta.

    Três coisas acontecem aqui, e as três têm motivo:

    1. A média do arquivo é reassentada no azul do token. O original vem em
       #1576AC — dois graus de matiz do nosso, mas a §2.11 diz que a cor sai
       do `tokens.json`, não do arquivo que chegou.
    2. O contraste interno é reduzido a FUNDO_K. Sem isso, as áreas claras do
       gradiente derrubam o branco abaixo de 4,5:1 e o texto perde legibilidade
       justo onde o fundo ilumina.
    3. Vinheta. É o que as referências fazem — canto escuro dá profundidade e,
       de quebra, é onde o rodapé se apoia.
    """
    im = Image.open(FUNDO_ORIGEM).convert("RGB")
    alvo = W / H
    if im.width / im.height > alvo:                  # recorta a largura
        nw = round(im.height * alvo)
        cx = (im.width - nw) // 2
        im = im.crop((cx, 0, cx + nw, im.height))
    else:                                            # recorta a altura
        nh = round(im.width / alvo)
        cy = (im.height - nh) // 2
        im = im.crop((0, cy, im.width, cy + nh))
    im = im.resize((W, H), Image.LANCZOS)

    a = np.asarray(im, dtype=float)
    med = a.reshape(-1, 3).mean(axis=0)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vin = (1 - FUNDO_VINHETA * np.clip(d / np.sqrt(2), 0, 1) ** 1.6)[..., None]
    # A cor é assentada no token PRIMEIRO e a vinheta vem por cima.
    #
    # Tentei o contrário, para que a média do quadro batesse exatamente com o
    # token, e não fecha: com vinheta, média no alvo obriga o centro a ficar
    # mais claro que o token, e é justamente ali que o branco cai para 3,78:1.
    # Vinheta mais forte piora. A ordem certa é esta, porque o alvo era outro:
    # a marca não é a média do quadro, é a base sobre a qual ele é construído.
    # Aqui o CENTRO fica exatamente em #1876A4 e a vinheta é luz por cima —
    # sombra não desvia a cor da marca, só a ilumina menos nas bordas.
    t = np.clip((np.array(AZUL, dtype=float) + (a - med) * FUNDO_K) * vin, 0, 255)
    return Image.fromarray(t.astype(np.uint8))


_cache: dict[tuple[int, int], Image.Image] = {}


def nova(W: int, H: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    if (W, H) not in _cache:
        _cache[(W, H)] = (_tratar_fundo(W, H) if FUNDO_ORIGEM.exists()
                          else Image.new("RGB", (W, H), AZUL))
    im = _cache[(W, H)].copy()
    return im, ImageDraw.Draw(im)


def _bloco(im, d, W: int, topo: int, itens) -> int:
    """Empilha elementos centralizados a partir de `topo` e devolve o y final.

    Posição medida, não arbitrada: a versão anterior fixava cada elemento numa
    porcentagem da altura e o lettering da tela de espera acabou por baixo do
    texto. Aqui cada item só sabe onde começa depois que o anterior terminou.

    Item é ("img", Image, folga_antes) ou ("txt", texto, fonte, cor, folga,
    espacamento).
    """
    y = topo
    for item in itens:
        if item[0] == "img":
            _, img, folga = item
            y += folga
            im.paste(img, ((W - img.width) // 2, y), img)
            y += img.height
        else:
            _, txt, f, cor, folga, esp = item
            y += folga
            y = centro(d, y, txt, f, cor, W, espaco=esp) - round(f.size * 0.2)
    return y


def tela_abertura(W: int, H: int) -> Image.Image:
    """A arte original recomposta: lockup + lettering + estrelas + referência.

    Os três PNGs de 1921x1685 compartilham o mesmo quadro — sobrepostos com a
    MESMA transformação eles remontam a arte do painel. Por isso nenhum deles
    é recortado aqui: recortar quebra o registro entre eles.
    """
    im, _ = nova(W, H)
    arte = Image.new("RGBA", png("lockup-19-anos-v1.png").size, (0, 0, 0, 0))
    for nome in ("lockup-19-anos-v1.png",
                 "lettering-santificai-vos-v1.png",
                 "estrelas-e-referencia-v1.png"):
        arte.alpha_composite(png(nome))
    arte = arte.crop(arte.getbbox())

    # cabe pela altura ou pela largura, o que apertar primeiro — com margem
    esc = min(H * 0.88 / arte.height, W * 0.80 / arte.width)
    arte = arte.resize((round(arte.width * esc), round(arte.height * esc)),
                       Image.LANCZOS)
    im.paste(arte, ((W - arte.width) // 2, (H - arte.height) // 2), arte)
    return im


def tela_versiculo(W: int, H: int) -> Image.Image:
    im, d = nova(W, H)
    f = fonte("SemiBold", round(H * 0.072))
    linhas = ["Santificai-vos, porque amanhã",      # redação fixa da §2.10 —
              "o Senhor fará maravilhas",            # não trocar de tradução
              "no meio de vós."]
    itens = [("img", encaixar(png("lockup-19-anos-solto-v1.png"),
                              round(W * LOCKUP_TOPO)), 0)]
    for i, ln in enumerate(linhas):
        itens.append(("txt", ln, f, BRANCO, round(H * 0.10) if i == 0 else 0, 0))
    itens.append(("txt", "JOSUÉ 3:5", fonte("Medium", round(H * 0.032)),
                  CREME, round(H * 0.05), H * 0.006))

    alt = _bloco(Image.new("RGB", (1, 1)), ImageDraw.Draw(
        Image.new("RGB", (W, H))), W, 0, itens)
    _bloco(im, d, W, (H - alt) // 2, itens)
    return im


def tela_titulo(W: int, H: int, titulo: str, apoio: str, hora: str) -> Image.Image:
    im, d = nova(W, H)
    itens = [
        ("img", encaixar(png("tema-santificai-vos-solto-v1.png"),
                         round(W * 0.16)), 0),
        ("txt", titulo, fonte("ExtraBold", round(H * 0.090)), BRANCO,
         round(H * 0.07), 0),
        ("txt", apoio, fonte("Medium", round(H * 0.038)), CREME,
         round(H * 0.025), 0),
        # hora em BRANCO: é informação, não enfeite
        ("txt", hora, fonte("Bold", round(H * 0.050)), BRANCO,
         round(H * 0.045), 0),
    ]
    alt = _bloco(im.copy(), ImageDraw.Draw(Image.new("RGB", (W, H))), W, 0, itens)
    _bloco(im, d, W, round((H - alt) / 2 - H * 0.04), itens)

    lock = encaixar(png("lockup-19-anos-solto-v1.png"),
                    round(W * LOCKUP_RODAPE))
    im.paste(lock, ((W - lock.width) // 2, H - lock.height - round(H * 0.07)), lock)
    return im


def tela_espera(W: int, H: int) -> Image.Image:
    im, d = nova(W, H)
    itens = [
        ("img", encaixar(png("tema-santificai-vos-solto-v1.png"),
                         round(W * 0.32)), 0),
        ("txt", "SEJA BEM-VINDO", fonte("Bold", round(H * 0.048)), BRANCO,
         round(H * 0.08), H * 0.004),
    ]
    alt = _bloco(im.copy(), ImageDraw.Draw(Image.new("RGB", (W, H))), W, 0, itens)
    _bloco(im, d, W, round((H - alt) / 2 - H * 0.05), itens)

    lock = encaixar(png("lockup-19-anos-solto-v1.png"),
                    round(W * LOCKUP_RODAPE))
    im.paste(lock, ((W - lock.width) // 2, H - lock.height - round(H * 0.08)), lock)
    return im


def tela_intervalo(W: int, H: int) -> Image.Image:
    """Tela de descanso do intervalo entre o culto e o batismo (~10 min).

    Diferente das outras: fica minutos no ar, não segundos. Por isso diz o que
    vem a seguir em vez de só preencher — quem está assistindo em casa precisa
    saber que a transmissão não caiu, e "EM INSTANTES" responde isso sozinho.
    """
    im, d = nova(W, H)
    itens = [
        ("img", encaixar(png("tema-santificai-vos-solto-v1.png"),
                         round(W * 0.15)), 0),
        ("txt", "EM INSTANTES", fonte("ExtraBold", round(H * 0.088)), BRANCO,
         round(H * 0.07), 0),
        ("txt", "batismo nas águas", fonte("Medium", round(H * 0.044)),
         CREME, round(H * 0.025), 0),
        ("txt", "fique conosco", fonte("Medium", round(H * 0.030)), BRANCO,
         round(H * 0.055), H * 0.005),
    ]
    alt = _bloco(im.copy(), ImageDraw.Draw(Image.new("RGB", (W, H))), W, 0, itens)
    _bloco(im, d, W, round((H - alt) / 2 - H * 0.04), itens)

    lock = encaixar(png("lockup-19-anos-solto-v1.png"),
                    round(W * LOCKUP_RODAPE))
    im.paste(lock, ((W - lock.width) // 2, H - lock.height - round(H * 0.07)), lock)
    return im


def main() -> None:
    ap = argparse.ArgumentParser(description="Telas estáticas dos 19 Anos.")
    ap.add_argument("--vertical", action="store_true", help="1080x1920")
    a = ap.parse_args()
    W, H = (1080, 1920) if a.vertical else (1920, 1080)
    suf = "1080x1920" if a.vertical else "1920x1080"
    SAIDA.mkdir(parents=True, exist_ok=True)

    telas = {
        "tela-abertura": tela_abertura(W, H),
        "tela-versiculo": tela_versiculo(W, H),
        "tela-batismo": tela_titulo(
            W, H, "BATISMO NAS ÁGUAS",
            "testemunhos e profissão de fé", "domingo, 25 de outubro · 9h"),
        "tela-celebracao": tela_titulo(
            W, H, "CULTO DE CELEBRAÇÃO",
            "pelos 19 anos da PIBAC", "domingo, 25 de outubro · 18h"),
        "tela-espera": tela_espera(W, H),
        "tela-intervalo": tela_intervalo(W, H),
    }
    for nome, im in telas.items():
        p = SAIDA / f"{nome}-{suf}-v1.png"
        im.save(p)
        print(f"  ✓ {p.name}")
    print(f"\n  {len(telas)} telas em {SAIDA}\n")


if __name__ == "__main__":
    main()
