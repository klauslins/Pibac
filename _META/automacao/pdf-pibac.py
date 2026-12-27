#!/usr/bin/env python3
"""Gera PDF da PIBAC a partir de Markdown, no design system da igreja.

Lê um subconjunto de Markdown — títulos, parágrafos, listas, caixas de
marcar, citação, régua e `código` — e desenha em A4 com os tokens de
`00_BRAND/tokens/tokens.json`.

Nota sobre tipografia: o token de display é Archivo Expanded, que **não está
instalada neste Mac** — só Montserrat está. Os títulos saem em Montserrat
ExtraBold, que é da mesma escola geométrica e é o que o próprio `logo.md`
registra como parentesco. Quando a Archivo for instalada, troque DISPLAY.

Uso:
    pdf-pibac.py entrada.md [saida.pdf] [--titulo "..."] [--subtitulo "..."]
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from fpdf import FPDF

RAIZ = Path(__file__).resolve().parents[2]
FONTES = Path.home() / "Library/Fonts"
LOGO = RAIZ / "00_BRAND/logo/horizontal/png/logo-h-completo-v1.png"

# 00_BRAND/tokens/tokens.json
MARCA = (0, 124, 194)
TINTA = (36, 45, 51)
SUAVE = (92, 114, 127)
AREIA = (239, 234, 228)
MEDIA = (171, 183, 196)

MARGEM = 20
LARGURA = 210 - 2 * MARGEM


class Pdf(FPDF):
    def __init__(self, titulo: str, subtitulo: str):
        super().__init__(format="A4", unit="mm")
        self.titulo_doc = titulo
        self.subtitulo_doc = subtitulo
        self.set_auto_page_break(auto=True, margin=22)
        self.set_margins(MARGEM, MARGEM, MARGEM)
        for nome, arq in [
            ("Mont", "Montserrat-Regular.ttf"),
            ("MontM", "Montserrat-Medium.ttf"),
            ("MontSB", "Montserrat-SemiBold.ttf"),
            ("MontB", "Montserrat-Bold.ttf"),
            ("MontXB", "Montserrat-ExtraBold.ttf"),
            ("MontI", "Montserrat-Italic.ttf"),
        ]:
            self.add_font(nome, "", str(FONTES / arq))

    def footer(self) -> None:
        if self.page_no() == 1:
            return
        self.set_y(-16)
        self.set_font("Mont", size=7.5)
        self.set_text_color(*MEDIA)
        self.cell(0, 5, "Primeira Igreja Batista de Águas Claras", align="L")
        self.cell(0, 5, str(self.page_no()), align="R")


def _tira_marcacao(t: str) -> str:
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)   # links
    return t.replace("`", "").replace("**", "").replace("*", "")


def _rico(pdf: Pdf, texto: str, base: str, tam: float, cor, altura: float) -> None:
    """Escreve com **negrito** e `código` destacados, quebrando por palavra."""
    partes = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", texto)
    pdf.set_text_color(*cor)
    for parte in partes:
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**"):
            pdf.set_font("MontSB", size=tam)
            conteudo, cor_p = parte[2:-2], TINTA
        elif parte.startswith("`") and parte.endswith("`"):
            pdf.set_font("MontM", size=tam - 0.6)
            conteudo, cor_p = parte[1:-1], MARCA
        else:
            pdf.set_font(base, size=tam)
            conteudo, cor_p = parte, cor
        pdf.set_text_color(*cor_p)
        for palavra in re.split(r"(\s+)", conteudo):
            if not palavra:
                continue
            w = pdf.get_string_width(palavra)
            if pdf.get_x() + w > pdf.w - MARGEM and palavra.strip():
                pdf.ln(altura)
                if palavra.isspace():
                    continue
            pdf.write(altura, palavra)
    pdf.ln(altura)


def capa(pdf: Pdf) -> None:
    pdf.add_page()
    pdf.set_fill_color(*MARCA)
    pdf.rect(0, 0, 210, 58, "F")
    if LOGO.exists():
        pdf.image(str(LOGO), x=MARGEM, y=16, w=52)
    pdf.set_xy(MARGEM, 74)
    pdf.set_font("MontXB", size=26)
    pdf.set_text_color(*TINTA)
    pdf.multi_cell(LARGURA, 10.5, pdf.titulo_doc, align="L")
    if pdf.subtitulo_doc:
        pdf.ln(2)
        pdf.set_x(MARGEM)
        pdf.set_font("MontM", size=11)
        pdf.set_text_color(*SUAVE)
        pdf.multi_cell(LARGURA, 6, pdf.subtitulo_doc, align="L")
    pdf.ln(3)
    pdf.set_fill_color(*MARCA)
    pdf.rect(MARGEM, pdf.get_y(), 24, 1.6, "F")
    pdf.ln(7)


def _juntar_paragrafos(linhas: list[str]) -> list[str]:
    """Junta as linhas de continuação de um parágrafo numa linha só.

    Markdown quebra parágrafo em linha em branco, não em fim de linha — mas o
    renderizador lia linha a linha, e com isso um **negrito** que atravessava
    duas linhas no fonte nunca casava com o padrão e saía com os asteriscos à
    mostra. Aconteceu com a pergunta 6 da pauta.

    Lista, título, citação, régua e bloco de código continuam linha a linha.
    """
    especiais = ("#", "- ", "> ", "```", "---", "|")
    saida: list[str] = []
    buffer = ""
    dentro_de_codigo = False
    for ln in linhas:
        if ln.startswith("```"):
            dentro_de_codigo = not dentro_de_codigo
        crua = dentro_de_codigo or ln.startswith(especiais) or not ln.strip()
        if crua:
            if buffer:
                saida.append(buffer); buffer = ""
            saida.append(ln)
        else:
            buffer = f"{buffer} {ln.strip()}".strip() if buffer else ln.strip()
    if buffer:
        saida.append(buffer)
    return saida


def renderizar(md: str, pdf: Pdf) -> None:
    linhas = _juntar_paragrafos(md.split("\n"))
    i = 0
    primeiro_h1 = True
    while i < len(linhas):
        ln = linhas[i].rstrip()

        if ln.startswith("# "):
            if primeiro_h1:          # o H1 já virou capa
                primeiro_h1 = False
                i += 1
                continue
            pdf.add_page()
            pdf.set_font("MontXB", size=18)
            pdf.set_text_color(*TINTA)
            pdf.multi_cell(LARGURA, 8, _tira_marcacao(ln[2:]), align="L")
            pdf.ln(3)

        elif ln.startswith("## "):
            if pdf.get_y() > 232:
                pdf.add_page()
            pdf.ln(4)
            pdf.set_font("MontB", size=13.5)
            pdf.set_text_color(*TINTA)
            pdf.multi_cell(LARGURA, 7, _tira_marcacao(ln[3:]), align="L")
            pdf.set_fill_color(*MARCA)
            pdf.rect(MARGEM, pdf.get_y() + 1, 18, 1.4, "F")
            pdf.ln(5)

        elif ln.startswith("### "):
            pdf.ln(2.5)
            pdf.set_font("MontSB", size=11)
            pdf.set_text_color(*MARCA)
            pdf.multi_cell(LARGURA, 6, _tira_marcacao(ln[4:]), align="L")
            pdf.ln(1)

        elif ln.startswith("> "):
            bloco = []
            while i < len(linhas) and linhas[i].startswith(">"):
                bloco.append(linhas[i].lstrip("> ").rstrip())
                i += 1
            i -= 1
            y0 = pdf.get_y()
            pdf.set_x(MARGEM + 6)
            pdf.set_font("MontI", size=10.5)
            pdf.set_text_color(*SUAVE)
            pdf.multi_cell(LARGURA - 6, 5.6, " ".join(b for b in bloco if b), align="L")
            pdf.set_fill_color(*MEDIA)
            pdf.rect(MARGEM, y0, 1.2, pdf.get_y() - y0 - 1, "F")
            pdf.ln(2.5)

        elif re.match(r"^- \[[ x]\] ", ln):
            pdf.set_x(MARGEM + 1)
            pdf.set_draw_color(*MEDIA)
            pdf.rect(MARGEM + 1, pdf.get_y() + 1.3, 3.2, 3.2, "D")
            pdf.set_x(MARGEM + 7)
            _rico(pdf, ln[6:], "Mont", 10, TINTA, 5.4)
            pdf.ln(0.6)

        elif ln.startswith("- "):
            pdf.set_fill_color(*MARCA)
            pdf.rect(MARGEM + 1.6, pdf.get_y() + 2.1, 1.6, 1.6, "F")
            pdf.set_x(MARGEM + 7)
            _rico(pdf, ln[2:], "Mont", 10, TINTA, 5.4)
            pdf.ln(0.6)

        elif ln.startswith("```"):
            bloco = []
            i += 1
            while i < len(linhas) and not linhas[i].startswith("```"):
                bloco.append(linhas[i]); i += 1
            y0 = pdf.get_y()
            alt = len(bloco) * 4.8 + 5
            pdf.set_fill_color(*AREIA)
            pdf.rect(MARGEM, y0, LARGURA, alt, "F")
            pdf.set_xy(MARGEM + 4, y0 + 2.5)
            pdf.set_font("MontM", size=8.6)
            pdf.set_text_color(*TINTA)
            for b in bloco:
                pdf.set_x(MARGEM + 4)
                pdf.cell(LARGURA - 8, 4.8, b, new_x="LMARGIN", new_y="NEXT")
            pdf.set_y(y0 + alt)
            pdf.ln(3)

        elif ln.strip() == "---":
            pdf.ln(2)
            pdf.set_draw_color(*MEDIA)
            pdf.line(MARGEM, pdf.get_y(), 210 - MARGEM, pdf.get_y())
            pdf.ln(4)

        elif re.fullmatch(r"\*\*.+\*\*", ln.strip()):
            # linha inteira em negrito: num roteiro é a pergunta, e ela
            # precisa saltar do corpo — senão some no meio do parágrafo
            if pdf.get_y() > 248:
                pdf.add_page()
            pdf.ln(2.2)
            pdf.set_x(MARGEM)
            pdf.set_font("MontB", size=11)
            pdf.set_text_color(*MARCA)
            pdf.multi_cell(LARGURA, 6, _tira_marcacao(ln.strip()), align="L")
            pdf.ln(1.2)

        elif ln.strip():
            pdf.set_x(MARGEM)
            _rico(pdf, ln.strip(), "Mont", 10, TINTA, 5.4)
            pdf.ln(1.8)

        i += 1


def main() -> None:
    ap = argparse.ArgumentParser(description="Markdown → PDF no padrão PIBAC.")
    ap.add_argument("entrada")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--titulo")
    ap.add_argument("--subtitulo", default="")
    a = ap.parse_args()

    md = Path(a.entrada).read_text(encoding="utf-8")
    titulo = a.titulo or next(
        (l[2:].strip() for l in md.split("\n") if l.startswith("# ")), "Documento")
    saida = Path(a.saida) if a.saida else Path(a.entrada).with_suffix(".pdf")

    pdf = Pdf(titulo, a.subtitulo)
    capa(pdf)
    renderizar(md, pdf)
    pdf.output(str(saida))
    kb = saida.stat().st_size / 1024
    print(f"\n  ✓ {saida}  ({pdf.page_no()} páginas, {kb:.0f} KB)\n")


if __name__ == "__main__":
    main()
