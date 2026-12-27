#!/usr/bin/env python3
"""Cor do material do batismo dos 19 anos (FX3, S-Log3).

Quatro ambientes, quatro tratamentos. Nao e preciosismo: medido no log, o
meio-tom varia de 122 a 184 entre eles, e a area aberta e azul.

  A  depoimento 24/10        sala com fundo pintado, luz controlada
  B  culto 25/10 manha       salao com janelas
  C1 piscina / tenda         sombra de tenda com ceu aberto -> azul
  C2 area aberta             parede branca no sol -> azul e muito mais claro

CADEIA
  A  : primaria no log  ->  curva casada com o video aprovado
       (`testemunhos-batismo-19-anos-v1.mp4`, que nasceu destes mesmos clipes)
  B/C: primaria no log  ->  LUT S-Log3/Rec.709  ->  curva do look  ->  gama da cena

Por que A e diferente: naquele plano quase nao ha pixel neutro (fundo pintado,
blusa creme), entao medir balanco ali supercorrige e esverdeia. Como existe um
video ja aprovado feito do mesmo clipe, ele vira o alvo direto.

Conferencia (p1 / p50 / p99 de luminancia):
  video aprovado      30 /  72 / 200
  depoimento (esta)   25 /  71 / 198
"""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
LUT  = f"{REPO}/06_MEDIA/videos/_lut/lut-slog3-sgamut3cine-rec709-v2.cube"
CFG  = json.load(open(f"{AQUI}/cor-batismo-19-anos.json"))

AMBIENTE = {}
for n in ("0335","0337","0338","0339"):                     AMBIENTE[n] = "A-depoimento"
for n in ("0346","0347","0353","0356","0358","0362",
          "0386","0397","0398"):                            AMBIENTE[n] = "B-culto"
for n in ("0402","0403","0404","0405","0406","0407","0408",
          "8890","8891","8892","8893","8894","8895","8896",
          "8897","8898","8899","8900","8901"):              AMBIENTE[n] = "C1-piscina"
for n in ("0409","0410","0411","0412"):                     AMBIENTE[n] = "C2-area-aberta"

def filtro(clipe):
    """Devolve a cadeia de cor do ffmpeg para o clipe (so o numero, ex '0407')."""
    amb = AMBIENTE[clipe]
    c = CFG[amb]
    if amb == "A-depoimento":
        return f"format=gbrp16le,{c['primaria']},{c['curva']},format=yuv420p"
    return (f"format=gbrp16le,{c['primaria']},lut3d='{LUT}',{c['look']},"
            f"eq=gamma={c['gamma']:.4f},format=yuv420p")

if __name__ == "__main__":
    for n in ("0338","0346","0407","0412"):
        print(f"{n}  ->  {AMBIENTE[n]}")
