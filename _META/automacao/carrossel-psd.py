#!/usr/bin/env python3
"""Carrossel editorial da PIBAC, montado no Photoshop — 1080x1350 por lamina.

E o modelo descrito em `04_PRODUCTION/templates/carrossel-4x5/README.md`:
capa com titulo em 3D, laminas internas numeradas e chamada final. O texto
manda; a foto entra em duotone, como apoio.

Diferente do `carrossel.py` (colagem de fotos inteiras para registro de
culto), este aqui e para conteudo de ensino: uma ideia por lamina.

O que ele faz, nesta ordem:

1. le o conteudo de um JSON (ver `conteudo-exemplo.json` na pasta do template);
2. le as cores em `00_BRAND/tokens/tokens.json` — nenhum hex mora neste arquivo;
3. corta cada foto na proporcao do quadro e aplica o duotone da marca;
4. gera um script e manda o Photoshop montar o PSD com camadas editaveis;
5. confere se algum titulo quebrou de linha e avisa;
6. fatia a faixa em JPEGs, um por lamina.

Uso:

    carrossel-psd.py conteudo.json --campanha batismo-nov-2026

Saidas:

    04_PRODUCTION/<campanha>/fontes/<nome>-v<N>.psd
    05_EXPORTS/<campanha>/social/instagram/<nome>-01-v<N>.jpg ...

Ele se recusa a escrever por cima de uma versao que ja existe: suba o numero
em "versao" no JSON. `--destino PASTA` joga tudo numa pasta so, para teste.

Precisa de: Photoshop aberto (macOS), ffmpeg, e as fontes Archivo Expanded
(Bold e Black) e Montserrat Medium instaladas.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
TOKENS = RAIZ / "00_BRAND" / "tokens" / "tokens.json"

L, A = 1080, 1350  # uma lamina

# Quadros de foto de cada tipo de lamina: (x, y, largura, altura)
QUADROS = {
    "foto-bloco": [(95, 560, 890, 694)],
    "foto-topo": [(81, 0, 918, 752)],
    "dois-quadros": [(95, 560, 889, 326), (95, 928, 889, 326)],
}
TIPOS = ("texto", *QUADROS)


def cores() -> dict[str, str]:
    """Cores da marca, direto dos tokens. Resolve referencias `{a.b.c}`."""
    dados = json.loads(TOKENS.read_text(encoding="utf-8"))

    def valor(caminho: str) -> str:
        no = dados
        for parte in caminho.split("."):
            no = no[parte]
        v = no["$value"]
        return valor(v.strip("{}")) if v.startswith("{") else v.lstrip("#").upper()

    return {
        "azul": valor("cor.marca.primaria"),
        "claro": valor("cor.marca.clara"),
        "medio": valor("cor.marca.media"),
        "prof": valor("cor.marca.profunda"),
        "areia": valor("cor.neutra.areia"),
        "tinta": valor("cor.neutra.tinta"),
        # Branco puro nao e token: e a regra de 00_BRAND/cores/paleta.md para
        # texto sobre a cor principal (areia sobre o azul da 3,77:1 e reprova).
        "branco": "FFFFFF",
    }


def duotone(c: dict[str, str]) -> str:
    """Filtro do ffmpeg: preto vira tinta, cinza vira azul medio, branco vira areia."""

    def rgb(h: str) -> tuple[int, int, int]:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    t, m, a = rgb(c["tinta"]), rgb(c["medio"]), rgb(c["areia"])
    canais = []
    for nome, i in (("r", 0), ("g", 1), ("b", 2)):
        canais.append(
            f"{nome}='if(lt(val,128),{t[i]}+({m[i]}-{t[i]})*val/128,"
            f"{m[i]}+({a[i]}-{m[i]})*(val-128)/127)'"
        )
    return "format=gray,format=rgb24,lutrgb=" + ":".join(canais)


def preparar_foto(foto: dict, quadro: tuple, lut: str, destino: Path) -> None:
    """Corta a foto na proporcao do quadro, em volta do foco, e aplica o duotone.

    `foco` e o centro do recorte, em fracao da foto (0 a 1). `zoom` maior que 1
    aproxima. Sem foco, corta pelo centro.
    """
    origem = Path(foto["arquivo"])
    if not origem.is_absolute():
        origem = RAIZ / origem
    if not origem.exists():
        sys.exit(f"Foto nao encontrada: {origem}")
    _, _, w, h = quadro
    fx, fy = foto.get("foco", [0.5, 0.5])
    zoom = float(foto.get("zoom", 1))
    razao = w / h
    # maior recorte de proporcao w/h que cabe na foto, dividido pelo zoom
    cw = f"min(iw\\,ih*{razao})/{zoom}"
    ch = f"min(ih\\,iw/{razao})/{zoom}"
    x = f"max(0\\,min(iw-{cw}\\,iw*{fx}-{cw}/2))"
    y = f"max(0\\,min(ih-{ch}\\,ih*{fy}-{ch}/2))"
    filtro = f"crop={cw}:{ch}:{x}:{y},scale={w * 2}:{h * 2},eq=contrast=1.12,{lut}"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(origem), "-vf", filtro,
         "-q:v", "2", str(destino)],
        check=True,
    )


JSX = r"""
app.displayDialogs = DialogModes.NO;
var prevR = app.preferences.rulerUnits, prevT = app.preferences.typeUnits;
app.preferences.rulerUnits = Units.PIXELS; app.preferences.typeUnits = TypeUnits.PIXELS;
var C = __CORES__, D = __DADOS__;
var W = 1080, H = 1350, N = D.laminas.length + 2;
var BOLD = "ArchivoExpanded-Bold", BLACK = "ArchivoExpanded-Black", TXT = "Montserrat-Medium";
var BR = "\u0003", log = [];
var faltam = [], tem = {};
for (var f = 0; f < app.fonts.length; f++) tem[app.fonts[f].postScriptName] = true;
var precisa = [BOLD, BLACK, TXT];
for (var p = 0; p < precisa.length; p++) if (!tem[precisa[p]]) faltam.push(precisa[p]);
if (faltam.length) throw new Error("FONTE AUSENTE: " + faltam.join(", "));

var d = app.documents.add(W * N, H, 72, D.arquivo, NewDocumentMode.RGB, DocumentFill.WHITE);
function col(hex){var c = new SolidColor(); c.rgb.hexValue = hex; return c;}
function px(v){return new UnitValue(v, "px");}
function R(x,y,w,h){return [[x,y],[x+w,y],[x+w,y+h],[x,y+h]];}
function grp(name){var g = d.layerSets.add(); g.name = name; return g;}
function rect(g,name,x,y,w,h,hex){var l = g.artLayers.add(); l.name = name; d.activeLayer = l; d.selection.select(R(x,y,w,h)); d.selection.fill(col(hex)); d.selection.deselect(); return l;}
function clouds(g,name,x,y,w,h,a,b,blur,veil,veilOp,sc){var l = g.artLayers.add(); l.name = name; d.activeLayer = l; d.selection.select(R(x,y,w,h)); d.selection.fill(col(a)); app.foregroundColor = col(a); app.backgroundColor = col(b); l.applyClouds(); d.selection.deselect(); if (sc) l.resize(sc, sc, AnchorPosition.MIDDLECENTER); d.selection.select(R(x,y,w,h)); if (blur) l.applyGaussianBlur(blur); if (veil) d.selection.fill(col(veil), ColorBlendMode.NORMAL, veilOp); d.selection.invert(); d.selection.clear(); d.selection.deselect(); return l;}
function txt(g,name,s,font,size,hex,x,y,o){o = o || {}; var l = g.artLayers.add(); l.kind = LayerKind.TEXT; l.name = name; var t = l.textItem;
  if (o.w){t.kind = TextType.PARAGRAPHTEXT; t.width = px(o.w); t.height = px(o.h || 700);}
  t.contents = s; t.font = font; t.size = px(size); t.color = col(hex);
  t.useAutoLeading = false; t.leading = px(o.lead || size); t.tracking = o.track || 0; t.hyphenation = false;
  t.justification = o.just || Justification.LEFT;
  t.position = [px(x), px(y + size)];
  var b = l.bounds;
  if (o.center) l.translate(x - (b[0].value + b[2].value) / 2, y - b[1].value); else l.translate(x - b[0].value, y - b[1].value);
  b = l.bounds;
  var alt = b[3].value - b[1].value;
  if (o.linhas && alt > o.linhas * (o.lead || size) + 30) log.push("AVISO " + g.name + "/" + name + ": o titulo quebrou de linha (altura " + Math.round(alt) + "). Encurte a linha.");
  return l;}
function place(g,name,file,x,y,w,h){var desc = new ActionDescriptor(); desc.putPath(charIDToTypeID("null"), new File(file)); desc.putEnumerated(charIDToTypeID("FTcs"), charIDToTypeID("QCSt"), charIDToTypeID("Qcsa")); executeAction(charIDToTypeID("Plc "), desc, DialogModes.NO);
  var l = d.activeLayer; l.name = name; var b = l.bounds; l.resize(w / (b[2].value - b[0].value) * 100, h / (b[3].value - b[1].value) * 100, AnchorPosition.MIDDLECENTER); b = l.bounds; l.translate(x - b[0].value, y - b[1].value); l.move(g, ElementPlacement.INSIDE); return l;}
function circle(g,name,cx,cy,r,hex,wd,op){var l = g.artLayers.add(); l.name = name; d.activeLayer = l; var pts = []; for (var a = 0; a < 160; a++){var th = a / 160 * 2 * Math.PI; pts.push([cx + r * Math.cos(th), cy + r * Math.sin(th)]);} d.selection.select(pts, SelectionType.REPLACE, 0, true); d.selection.stroke(col(hex), wd, StrokeLocation.CENTER); d.selection.deselect(); l.opacity = op; return l;}
var J = Justification.LEFTJUSTIFIED;
function titulo(g, linhas, hex, x, y, w){return txt(g, "titulo", linhas.join(BR), BOLD, 102, hex, x, y, {w: w, h: 420, lead: 90, track: -40, just: J, linhas: linhas.length});}
function corpo(g, s, hex, x, y, w, size, lead){return txt(g, "corpo", s, TXT, size, hex, x, y, {w: w, h: 320, lead: lead, just: J});}

// ---- capa
var ox = 0, g = grp("lamina-1-capa");
rect(g, "fundo-areia", ox, 0, W, H, C.areia);
clouds(g, "textura-azul", ox + 58, 73, 969, 1211, C.azul, C.claro, 14, C.azul, 62, 320);
txt(g, "arroba", D.arroba, TXT, 25, C.branco, ox + 542, 164, {center: true, track: 40});
var tit = txt(g, "titulo", D.capa.titulo.join("\r"), BLACK, 148, C.branco, ox + 542, 474, {center: true, lead: 121, track: -40, just: Justification.CENTER, linhas: D.capa.titulo.length});
var tb = tit.bounds; if (tb[2].value - tb[0].value > 1060) log.push("AVISO capa: titulo com " + Math.round(tb[2].value - tb[0].value) + " px de largura; o limite e 1060.");
var ex = tit.duplicate(); ex.name = "extrusao"; ex.textItem.color = col(C.tinta); ex.rasterize(RasterizeType.TEXTCONTENTS); ex.move(tit, ElementPlacement.PLACEAFTER);
var passos = [1, 2, 4, 8, 16, 15];
for (var i = 0; i < passos.length; i++){var cp = ex.duplicate(); cp.translate(-passos[i], passos[i]); ex = cp.merge();}
ex.name = "extrusao";
if (D.capa.versiculo) txt(g, "versiculo", D.capa.versiculo, TXT, 30, C.branco, ox + 213, 948, {w: 666, h: 300, lead: 34, just: J});

// ---- laminas internas
for (var k = 0; k < D.laminas.length; k++){
  var s = D.laminas[k]; ox = (k + 1) * W; g = grp("lamina-" + (k + 2));
  if (s.tipo == "texto"){
    rect(g, "fundo", ox, 0, W, H, C.prof);
    clouds(g, "nuvem-azul", ox, 0, W, H, C.azul, C.prof, 90);
    for (var q = 0; q < 4; q++) circle(g, "circulo-" + (q + 1), ox + 540, 130 + q * 375, 368, C.areia, 2, 45);
    titulo(g, s.titulo, C.branco, ox + 99, 465, 886);
    corpo(g, s.corpo, C.branco, ox + 99, 465 + 70 + (s.titulo.length - 1) * 90 + 58, 884, 40, 44);
  } else if (s.tipo == "foto-topo"){
    rect(g, "fundo", ox, 0, W, H, C.azul);
    place(g, "foto", s.fotos[0], ox + 81, 0, 918, 752);
    titulo(g, s.titulo, C.branco, ox + 98, 817, 886);
    corpo(g, s.corpo, C.branco, ox + 98, 817 + 70 + (s.titulo.length - 1) * 90 + 59, 884, 39, 41);
  } else {
    rect(g, "fundo", ox, 0, W, H, C.areia);
    if (s.tipo == "foto-bloco") place(g, "foto", s.fotos[0], ox + 95, 560, 890, 694);
    else { place(g, "quadro-1", s.fotos[0], ox + 95, 560, 889, 326); place(g, "quadro-2", s.fotos[1], ox + 95, 928, 889, 326); }
    titulo(g, s.titulo, C.azul, ox + 95, 150, 892);
    corpo(g, s.corpo, C.tinta, ox + 95, 150 + 70 + (s.titulo.length - 1) * 90 + 58, 890, 39, 41);
  }
}

// ---- chamada
ox = (N - 1) * W; g = grp("lamina-" + N + "-chamada");
clouds(g, "textura-azul", ox, 0, W, H, C.azul, C.claro, 14, C.azul, 62, 320);
txt(g, "arroba", D.arroba, TXT, 25, C.branco, ox + 542, 164, {center: true, track: 40});
var tc = txt(g, "titulo", D.chamada.titulo.join("\r"), BOLD, 112, C.branco, ox + 147, 347, {lead: 104, track: -40});
var cb = tc.bounds; if (cb[2].value - ox > 1000) log.push("AVISO chamada: titulo chega a " + Math.round(cb[2].value - ox) + " px; o limite e 1000.");
txt(g, "corpo", D.chamada.corpo.join("\r"), TXT, 37, C.branco, ox + 150, cb[3].value + 52, {w: 780, h: 200, lead: 42});

// ---- grao, guias, salvar
var gr = d.artLayers.add(); gr.name = "grao"; d.activeLayer = gr; d.selection.selectAll(); d.selection.fill(col("808080")); d.selection.deselect(); gr.applyAddNoise(14, NoiseDistribution.GAUSSIAN, true); gr.blendMode = BlendMode.OVERLAY; gr.opacity = 55;
try { d.backgroundLayer.remove(); } catch (e) {}
for (var u = 1; u < N; u++) d.guides.add(Direction.VERTICAL, px(u * W));
var po = new PhotoshopSaveOptions(); po.layers = true;
d.saveAs(new File(D.psd), po, false);
// depois do saveAs a variavel do documento nao e confiavel: pegar de novo pelo nome
app.activeDocument = app.documents.getByName(D.arquivo + ".psd");
var jo = new JPEGSaveOptions(); jo.quality = 12;
app.activeDocument.saveAs(new File(D.faixa), jo, true);
app.preferences.rulerUnits = prevR; app.preferences.typeUnits = prevT;
log.push("OK " + app.activeDocument.name + " com " + N + " laminas");
log.join("\n");
"""


def photoshop() -> str:
    apps = sorted(Path("/Applications").glob("Adobe Photoshop 20*"))
    if not apps:
        sys.exit("Photoshop nao encontrado em /Applications.")
    return apps[-1].name


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("conteudo", type=Path, help="JSON com o texto e as fotos")
    ap.add_argument("--campanha", help="pasta da campanha, ex.: batismo-nov-2026")
    ap.add_argument("--destino", type=Path, help="pasta unica de saida (teste)")
    args = ap.parse_args()
    if not args.campanha and not args.destino:
        ap.error("informe --campanha ou --destino")

    dados = json.loads(args.conteudo.read_text(encoding="utf-8"))
    nome, versao = dados["nome"], int(dados.get("versao", 1))
    arquivo = f"{nome}-v{versao}"
    if args.destino:
        pasta_psd = pasta_jpg = args.destino.resolve()
    else:
        pasta_psd = RAIZ / "04_PRODUCTION" / args.campanha / "fontes"
        pasta_jpg = RAIZ / "05_EXPORTS" / args.campanha / "social" / "instagram"
    psd = pasta_psd / f"{arquivo}.psd"
    if psd.exists():
        sys.exit(f"Ja existe {psd}. Suba \"versao\" no JSON em vez de sobrescrever.")
    pasta_psd.mkdir(parents=True, exist_ok=True)
    pasta_jpg.mkdir(parents=True, exist_ok=True)

    c = cores()
    lut = duotone(c)
    tmp = Path(tempfile.mkdtemp(prefix="carrossel-psd-"))
    laminas = []
    for i, lam in enumerate(dados["laminas"], start=2):
        tipo = lam["tipo"]
        if tipo not in TIPOS:
            sys.exit(f"Lamina {i}: tipo '{tipo}' nao existe. Use um de {', '.join(TIPOS)}.")
        quadros = QUADROS.get(tipo, [])
        fotos = lam.get("fotos", [])
        if len(fotos) != len(quadros):
            sys.exit(f"Lamina {i} ({tipo}) pede {len(quadros)} foto(s); vieram {len(fotos)}.")
        prontas = []
        for j, (foto, quadro) in enumerate(zip(fotos, quadros), start=1):
            saida = tmp / f"l{i}-foto{j}.jpg"
            preparar_foto(foto, quadro, lut, saida)
            prontas.append(str(saida))
        laminas.append({"tipo": tipo, "titulo": lam["titulo"], "corpo": lam["corpo"],
                        "fotos": prontas})

    faixa = tmp / "faixa.jpg"
    js_dados = {
        "arquivo": arquivo, "psd": str(psd), "faixa": str(faixa),
        "arroba": dados["arroba"], "capa": dados["capa"],
        "laminas": laminas, "chamada": dados["chamada"],
    }
    # json.dumps escapa tudo que nao e ASCII: o script chega inteiro ao Photoshop
    jsx = JSX.replace("__CORES__", json.dumps(c)).replace("__DADOS__", json.dumps(js_dados))
    script = tmp / "montar.jsx"
    script.write_text(jsx, encoding="ascii")

    app = photoshop()
    r = subprocess.run(
        ["osascript", "-e", f'tell application "{app}" to do javascript file "{script}"'],
        capture_output=True, text=True,
    )
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode != 0 or not psd.exists() or not faixa.exists():
        sys.exit("O Photoshop nao terminou a montagem. Nada foi exportado.")

    n = len(laminas) + 2
    for i in range(n):
        saida = pasta_jpg / f"{nome}-{i + 1:02d}-v{versao}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(faixa), "-vf",
             f"crop={L}:{A}:{i * L}:0", "-q:v", "1", str(saida)],
            check=True,
        )
    print(f"PSD:   {psd}")
    print(f"JPEGs: {pasta_jpg}/{nome}-01..{n:02d}-v{versao}.jpg")
    if "AVISO" in r.stdout:
        print("Ha avisos acima: confira as laminas antes de usar.")


if __name__ == "__main__":
    main()
