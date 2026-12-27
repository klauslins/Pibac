#!/usr/bin/env python3
"""
Gera o PDF do relatório para a igreja a partir do markdown, na identidade da PIBAC.

Fonte do conteúdo: relatorio-site-e-google-v1.md (nesta pasta)
Fonte da marca:    ../../../00_BRAND/ (tokens, logo) — somente leitura

Cores e tipos vêm de 00_BRAND/tokens/tokens.json. Não escreva hex à mão aqui:
se uma cor mudar, ela muda no tokens.json e este script acompanha.

    python3 gerar-relatorio-pdf-v1.py
"""
import os, re, json, base64, asyncio, pathlib
import markdown
from playwright.async_api import async_playwright

AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[2]                      # .../05_DEV/Pibac
MARCA = REPO / "00_BRAND"
SRC = AQUI / "relatorio-site-e-google-v1.md"
OUT = AQUI / "relatorio-site-e-google-v1.pdf"

# ---------------------------------------------------------------- marca
tok = json.loads((MARCA / "tokens" / "tokens.json").read_text(encoding="utf-8"))


def _bruto(caminho):
    """Resolve um caminho pontuado no tokens.json (formato W3C design tokens)."""
    no = tok
    for p in caminho.split("."):
        no = no[p]
    return no["$value"]


def cor(*caminho):
    """Valor hex de uma cor, resolvendo apelidos do tipo {cor.neutra.tinta}."""
    v = _bruto("cor." + ".".join(caminho))
    while isinstance(v, str) and v.startswith("{"):
        v = _bruto(v.strip("{}"))
    return v


C = {
    "marca":    cor("marca", "primaria"),    # #007CC2 — bloco, barra, título grande
    "clara":    cor("marca", "clara"),
    "media":    cor("marca", "media"),
    "profunda": cor("marca", "profunda"),    # fundo escuro, barra, rodapé
    "terra":    cor("marca", "apoio"),       # detalhe: fio, selo, número
    "areia":    cor("neutra", "areia"),      # fundo claro padrão
    "tinta":    cor("neutra", "tinta"),      # TODO o texto
    "borda":    cor("neutra", "media"),
    "suave":    cor("texto", "suave"),       # legenda, crédito
}

logo_b64 = base64.b64encode(
    (MARCA / "logo" / "horizontal" / "svg" / "logo-h-completo-v1.svg").read_bytes()
).decode()

# ---------------------------------------------------------------- conteúdo
texto = re.sub(r"^---\n.*?\n---\n", "", SRC.read_text(encoding="utf-8"), flags=re.S)
texto = texto.replace("- [ ] ", "- ☐ ")

# o cabeçalho vira capa montada à mão; tira do fluxo do markdown
texto = texto.lstrip("\n")
texto, n = re.subn(r"^# A PIBAC no Google\n+###[^\n]+\n+\*\*[^\n]+\*\* · Akza\n+---\n",
                   "", texto)
assert n == 1, "o bloco de título do markdown mudou — a capa duplicaria"

# na tabela-resumo, a célula só com o marcador amarelo viraria vazia
texto = texto.replace("| \U0001f7e1 |", "| quando puder |")
# o selo já diz "urgente"; o título não precisa repetir
texto = texto.replace("1. Programação de Natal — urgente", "1. Programação de Natal")

corpo = markdown.markdown(texto, extensions=["tables", "sane_lists"])
corpo = corpo.replace("<td>quando puder</td>", '<td class="suave">quando puder</td>')
corpo = corpo.replace("<li>☐", '<li class="check">☐')

# marcadores de urgência: selo em terra, sem cor fora da paleta
corpo = corpo.replace("🔴 ", '<span class="selo">urgente</span>')
corpo = corpo.replace("🔴", '<span class="selo">urgente</span>')
corpo = corpo.replace("🟡 ", "").replace("🟡", "")
corpo = corpo.replace("⚠️", '<span class="selo selo-aviso">atenção</span>')

# "Parte 1/2/3" viram divisórias de capítulo
corpo = re.sub(r"<h1>(Parte \d) — (.+?)</h1>",
               r'<h1><span class="parte">\1</span>\2</h1>', corpo)

CSS = f"""
@page {{ size: A4; margin: 18mm 17mm 16mm 17mm; }}
@page :first {{ margin: 0; }}
* {{ box-sizing: border-box; }}
body {{
  font-family: Montserrat, "Helvetica Neue", Arial, sans-serif;
  font-size: 9.4pt; line-height: 1.62; color: {C['tinta']};
  margin: 0; -webkit-font-smoothing: antialiased;
}}

/* ---------- capa ---------- */
.capa {{
  background: {C['areia']}; height: 297mm; width: 210mm;
  padding: 30mm 22mm 20mm; page-break-after: always;
  display: flex; flex-direction: column;
}}
.capa img {{ width: 62mm; margin-bottom: auto; }}
.capa .fio {{ width: 26mm; height: 2.4pt; background: {C['terra']}; margin: 0 0 7mm; }}
.capa h1 {{
  font-family: "Archivo Expanded", Archivo, sans-serif; font-weight: 900;
  text-transform: uppercase; font-size: 31pt; line-height: 0.95;
  letter-spacing: -0.005em; color: {C['marca']}; margin: 0 0 6mm; padding: 0; border: none;
}}
.capa .sub {{
  font-size: 12.5pt; font-weight: 300; line-height: 1.42;
  color: {C['tinta']}; margin: 0 0 14mm; max-width: 125mm;
}}
.capa .meta {{
  font-family: "Archivo Expanded", Archivo, sans-serif; font-weight: 600;
  text-transform: uppercase; letter-spacing: 0.1em; font-size: 7.6pt;
  color: {C['suave']}; border-top: 0.6pt solid {C['borda']}; padding-top: 4mm;
}}

/* ---------- divisória de parte ---------- */
h1 {{
  font-family: "Archivo Expanded", Archivo, sans-serif; font-weight: 800;
  text-transform: uppercase; font-size: 16pt; line-height: 1.04;
  color: {C['marca']}; margin: 0 0 5mm; padding-top: 5mm;
  border-top: 2.6pt solid {C['marca']};
  page-break-before: always; page-break-after: avoid;
}}
h1 .parte {{
  display: block; font-size: 7.6pt; letter-spacing: 0.16em; font-weight: 600;
  color: {C['profunda']}; margin-bottom: 2.2mm;
}}
h1:first-of-type {{ page-break-before: avoid; }}

h2 {{
  font-family: Montserrat, sans-serif; font-weight: 700; font-size: 11.6pt;
  color: {C['profunda']}; margin: 8mm 0 2.6mm; line-height: 1.3;
  page-break-after: avoid;
}}
h2 em {{ font-style: normal; font-weight: 400; color: {C['suave']}; font-size: 9.4pt; }}
h3 {{
  font-family: Montserrat, sans-serif; font-weight: 600; font-size: 10pt;
  color: {C['tinta']}; margin: 5.5mm 0 2mm; line-height: 1.35;
  page-break-after: avoid;
}}
p {{ margin: 0 0 3mm; }}
strong {{ font-weight: 700; }}
em {{ font-style: italic; }}
hr {{ border: none; border-top: 0.6pt solid {C['borda']}; margin: 6mm 0; }}
a {{ color: {C['marca']}; text-decoration: none; }}
code {{
  font-family: "SF Mono", Menlo, monospace; font-size: 0.88em;
  background: {C['areia']}; padding: 0.3mm 1.1mm; border-radius: 1pt;
}}

ul {{ margin: 0 0 3.5mm; padding-left: 5mm; }}
li {{ margin-bottom: 1.5mm; }}
li::marker {{ color: {C['terra']}; }}
.check {{ list-style: none; margin-left: -5mm; }}

blockquote {{
  margin: 4mm 0; padding: 3.6mm 5mm; background: {C['areia']};
  border-left: 3pt solid {C['terra']}; page-break-inside: avoid;
}}
blockquote p {{ margin-bottom: 2mm; }}
blockquote p:last-child {{ margin-bottom: 0; }}

table {{
  width: 100%; border-collapse: collapse; margin: 4mm 0 5mm;
  font-size: 8.8pt; page-break-inside: avoid;
}}
th {{
  text-align: left; font-family: "Archivo Expanded", Archivo, sans-serif;
  font-size: 7pt; text-transform: uppercase; letter-spacing: 0.1em;
  color: {C['suave']}; font-weight: 600;
  border-bottom: 1.2pt solid {C['marca']}; padding: 0 3mm 1.8mm 0;
}}
td {{ padding: 2.3mm 3mm 2.3mm 0; border-bottom: 0.5pt solid {C['borda']}; vertical-align: top; }}
td:first-child, th:first-child {{ padding-left: 0; }}
tr:last-child td {{ border-bottom: none; }}

.selo {{
  display: inline-block; font-family: "Archivo Expanded", Archivo, sans-serif;
  font-size: 6.6pt; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.1em; color: {C['tinta']}; background: {C['terra']};
  padding: 0.7mm 2mm; border-radius: 1.5pt; margin-right: 2mm;
  vertical-align: 1.2pt;
}}
.selo-aviso {{ background: {C['profunda']}; color: #fff; }}

td.suave {{ color: {C['suave']}; }}
.rodape {{
  margin-top: 9mm; padding-top: 3mm; border-top: 0.6pt solid {C['borda']};
  font-size: 7.6pt; color: {C['suave']}; line-height: 1.5;
}}
"""

HTML = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>A PIBAC no Google</title><style>{CSS}</style></head><body>
<section class="capa">
  <img src="data:image/svg+xml;base64,{logo_b64}" alt="PIBAC">
  <div class="fio"></div>
  <h1>A PIBAC<br>no Google</h1>
  <p class="sub">O que mudou no site e no perfil —<br>e o que ainda depende de vocês.</p>
  <p class="meta">09 de dezembro de 2026 · preparado pela Akza</p>
</section>
{corpo}
<p class="rodape">Primeira Igreja Batista de Águas Claras · relatório preparado pela Akza ·
09 de dezembro de 2026.<br>Todas as mudanças descritas na Parte 1 foram conferidas no site e
no perfil publicados.</p>
</body></html>"""

tmp = AQUI / ".relatorio-render.html"
tmp.write_text(HTML, encoding="utf-8")


async def main():
    async with async_playwright() as pw:
        nav = await pw.chromium.launch()
        pag = await nav.new_page()
        await pag.goto(tmp.as_uri())
        await pag.wait_for_timeout(800)
        await pag.pdf(
            path=str(OUT), format="A4", print_background=True,
            display_header_footer=True, header_template="<div></div>",
            footer_template=(
                '<div style="width:100%;font-family:Helvetica,Arial,sans-serif;'
                f'font-size:6.8pt;color:{C["suave"]};padding:0 17mm;letter-spacing:0.06em;">'
                '<span style="float:left;text-transform:uppercase">A PIBAC no Google · 09/12/2026</span>'
                '<span style="float:right"><span class="pageNumber"></span>'
                '/<span class="totalPages"></span></span></div>'),
            margin={"top": "16mm", "bottom": "14mm", "left": "17mm", "right": "17mm"},
        )
        await nav.close()
    if not os.environ.get("MANTER_HTML"):
        tmp.unlink(missing_ok=True)
    print("PDF:", OUT, OUT.stat().st_size, "bytes")


asyncio.run(main())
