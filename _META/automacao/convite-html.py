#!/usr/bin/env python3
"""Convite diagramado (textura, vetores e arcos de foto), renderizado por Chromium.

PIL nao da conta de textura, profundidade e vetor. O desenho vive em HTML/CSS/SVG
e sai em pixel exato pelo Playwright. Cor e tipografia continuam saindo de
00_BRAND/tokens/tokens.json (§2.11); o contraste de cada papel de texto e
conferido contra o fundo antes de renderizar.

Uso: convite-html.py <modelo.html> <conteudo.json> <pasta-de-saida>
"""
import base64
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.expanduser("~/Library/Python/3.9/lib/python/site-packages"))
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# o duotone vem do gerador do carrossel: um lugar so, para o look nao divergir
_spec = importlib.util.spec_from_file_location(
    "carrossel_psd", os.path.join(os.path.dirname(os.path.abspath(__file__)), "carrossel-psd.py"))
_carrossel = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_carrossel)


def duotonar(origem, cache):
    """preto -> tinta, cinza -> azul medio, branco -> areia (o mesmo do carrossel)."""
    lut = _carrossel.duotone(_carrossel.cores())
    chave = hashlib.sha1((origem + lut).encode()).hexdigest()[:16]
    destino = os.path.join(cache, chave + ".jpg")
    if not os.path.exists(destino):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", origem,
                        "-vf", "eq=contrast=1.12," + lut, "-q:v", "2", destino], check=True)
    return destino
TOKENS = os.path.join(RAIZ, "00_BRAND", "tokens", "tokens.json")
LOGOS = os.path.join(RAIZ, "00_BRAND", "logo", "horizontal", "png")
FONTES = os.path.expanduser("~/Library/Fonts")
FORMATOS = {"feed": (1080, 1350), "story": (1080, 1920), "quadrado": (1080, 1080)}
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
    la, lb = lum(hexa(a)), lum(hexa(b))
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def main():
    modelo = open(sys.argv[1], encoding="utf-8").read()
    conteudo = json.load(open(sys.argv[2], encoding="utf-8"))
    saida = sys.argv[3]
    os.makedirs(saida, exist_ok=True)
    t = tokens()
    areia, tinta = t("cor.neutra.areia"), t("cor.neutra.tinta")
    marca, profunda, apoio = (t("cor.marca.primaria"), t("cor.marca.profunda"),
                              t("cor.marca.apoio"))

    # (fundo, corpo, titulo grande, texto miudo)
    PAPEIS = {
        "areia": (areia, tinta, marca, profunda),
        "tinta": (tinta, "#FFFFFF", areia, t("cor.marca.clara")),
        "profunda": (profunda, "#FFFFFF", areia, "#FFFFFF"),
    }

    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        for item in conteudo:
            W, H = FORMATOS[item.get("formato", "feed")]
            rem = round(16 * W / 390)
            papel = item.get("papel", "areia")
            fundo, corpo, titulo, mini = PAPEIS[papel]

            for nome, cor, alvo in (("corpo", corpo, ALVO_CORRIDO),
                                    ("miudo", mini, ALVO_CORRIDO),
                                    ("titulo", titulo, ALVO_GRANDE)):
                r = contraste(cor, fundo)
                if r < alvo:
                    raise SystemExit("%s: %s em %s da %.2f:1, abaixo de %.1f:1"
                                     % (item["arquivo"], nome, cor, r, alvo))

            esc = float(item.get("escala", 1.0))
            fh = int(round(H * float(item.get("faixa", 0.34))))

            def monta(esc):
                def p(v):
                    return int(round(v * rem * esc))

                n = int(item.get("arcos", 5))
                gap = p(0.5)
                # uma foto por arco: cada uma cobre o seu retangulo, com foco proprio
                fotos = item.get("fotos") or [{"arquivo": item["foto"]}] * n
                if len(fotos) != n:
                    raise SystemExit("%s: %d arcos e %d fotos"
                                     % (item["arquivo"], n, len(fotos)))
                larg_arco = (W - gap * (n - 1)) / n
                pedacos = []
                cache = os.path.join(saida, "_duotone")
                os.makedirs(cache, exist_ok=True)
                for fo in fotos:
                    if not os.path.isabs(fo["arquivo"]):
                        fo = dict(fo, arquivo=os.path.join(RAIZ, fo["arquivo"]))
                    arq = (duotonar(fo["arquivo"], cache)
                           if item.get("duotone") else fo["arquivo"])
                    b64 = base64.b64encode(open(arq, "rb").read()).decode()
                    with Image.open(arq) as im:
                        prop = im.width / im.height
                    # cobre o arco inteiro: escala pelo lado que falta
                    if larg_arco / fh > prop:
                        lw = larg_arco
                        lh = lw / prop
                    else:
                        lh = fh
                        lw = lh * prop
                    ox = -(lw - larg_arco) * float(fo.get("foco_x", 0.5))
                    oy = -(lh - fh) * float(fo.get("foco_y", 0.5))
                    pedacos.append(
                        '<div class="arco"><img src="data:image/jpeg;base64,%s" '
                        'style="height:%.1fpx;width:%.1fpx;left:%.1fpx;top:%.1fpx;'
                        'transform:none"></div>' % (b64, lh, lw, ox, oy))
                arcos = "".join(pedacos)

                logo = os.path.join(LOGOS, item.get(
                    "logo", "logo-h-completo-v1.png" if papel == "areia" else "logo-h-branco-v1.png"))

                troca = {
                    "__W__": W, "__H__": H, "__F__": FONTES,
                    "__AREIA__": areia, "__TINTA__": tinta, "__MARCA__": marca,
                    "__PROFUNDA__": profunda, "__APOIO__": apoio,
                    "__FUNDO__": fundo, "__CORPO__": corpo, "__TITULO__": titulo, "__MINI__": mini,
                    "__CLARO__": "" if papel == "areia" else "claro",
                    "__LOGOSRC__": logo, "__LOGO__": p(9.0),
                    "__PADT__": p(2.4), "__PADX__": p(3.2), "__PADB__": p(1.6),
                    "__S2__": p(0.5), "__S3__": p(0.75), "__S4__": p(1.0),
                    "__S6__": p(1.5), "__S8__": p(2.0),
                    "__SOBRE__": p(0.78), "__TIT__": p(float(item.get("tit", 3.1))),
                    "__OFF__": p(float(item.get("off", 1.6))),
                    "__FIO__": p(5.0),
                    "__VW__": p(float(item.get("vw", 12.5))),
                    "__VERS__": p(0.80), "__REF__": p(0.60),
                    "__DIA__": p(float(item.get("dia_tam", 3.6))), "__MES__": p(0.95),
                    "__MESTOP__": p(float(item.get("mes_topo", 0.22))),
                    "__LOC__": p(0.86), "__NOTA__": p(float(item.get("nota_tam", 0.80))), "__NW__": p(22),
                    "__MD__": p(float(item.get("md", 6.5))),
                    "__MDTOP__": p(float(item.get("mdtop", 3.0))),
                    "__MDTXT__": item["marcadagua"],
                    "__RAMO__": p(float(item.get("ramo", 3.4))),
                    "__RX__": p(1.6), "__RY__": p(float(item.get("ramo_y", 14))),
                    "__FH__": fh, "__GAP__": gap, "__ARCO__": int(larg_arco / 2),
                    "__ARCOS__": arcos,
                    "__C_SOBRE__": item["sobretitulo"], "__T1__": item["titulo1"],
                    "__T2__": item["titulo2"], "__VERSO__": item["versiculo"],
                    "__REFER__": item["referencia"], "__C_DIA__": item["dia"],
                    "__C_MES__": item["mes"], "__C_HORA__": item["hora"],
                    "__END__": item["endereco"], "__C_NOTA__": item["nota"],
                }
                html = modelo
                for k, v in sorted(troca.items(), key=lambda kv: -len(kv[0])):
                    html = html.replace(k, str(v))
                return html

            tmp = os.path.join(saida, "_" + item["arquivo"] + ".html")
            pg = nav.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            for tentativa in range(10):
                open(tmp, "w", encoding="utf-8").write(monta(esc))
                pg.goto("file://" + os.path.abspath(tmp))
                pg.wait_for_timeout(260)
                sobra = pg.evaluate(
                    "() => {const q=document.querySelector('.quadro');"
                    "return q.scrollHeight - q.clientHeight;}")
                fora = pg.evaluate(
                    "() => {const q=document.querySelector('.quadro');"
                    "const cs=getComputedStyle(q); const r=q.getBoundingClientRect();"
                    "const e=r.left+parseFloat(cs.paddingLeft)-1;"
                    "const d=r.right-parseFloat(cs.paddingRight)+1; let pior=0;"
                    "q.querySelectorAll('*').forEach(n=>{if(!n.textContent.trim())return;"
                    "const b=n.getBoundingClientRect(); if(!b.width)return;"
                    "pior=Math.max(pior, e-b.left, b.right-d);}); return Math.round(pior);}")
                if sobra <= 0 and fora <= 0:
                    break
                esc *= 0.94
            if sobra > 0 or fora > 0:
                raise SystemExit("%s: transborda %d px na vertical e %d px na margem"
                                 % (item["arquivo"], max(sobra, 0), max(fora, 0)))
            pg.screenshot(path=os.path.join(saida, item["arquivo"]))
            pg.close()
            os.remove(tmp)
            print("%-52s %dx%d  papel %s  faixa %d px" %
                  (item["arquivo"], W, H, papel, fh))
        nav.close()


if __name__ == "__main__":
    main()
