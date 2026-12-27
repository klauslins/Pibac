"""S-Log3 / S-Gamut3.Cine -> Rec.709. Construida pela curva publicada da Sony
e pela matriz derivada das primarias, nao por tentativa."""
import numpy as np

def slog3_para_linear(x):
    """x = codigo 0..1 ; devolve refletancia linear"""
    corte = 171.2102946929/1023.0
    alto = (10.0**((x*1023.0 - 420.0)/261.5)) * (0.18 + 0.01) - 0.01
    baixo = (x*1023.0 - 95.0)*0.01125000/(171.2102946929 - 95.0)
    return np.where(x >= corte, alto, baixo)

def rgb_para_xyz(prim, branco):
    xr,yr = prim[0]; xg,yg = prim[1]; xb,yb = prim[2]
    M = np.array([[xr/yr, xg/yg, xb/yb],
                  [1.0,   1.0,   1.0],
                  [(1-xr-yr)/yr, (1-xg-yg)/yg, (1-xb-yb)/yb]])
    xw,yw = branco
    W = np.array([xw/yw, 1.0, (1-xw-yw)/yw])
    S = np.linalg.solve(M, W)
    return M * S

D65 = (0.3127, 0.3290)
SGAMUT3CINE = [(0.76600, 0.27500), (0.22500, 0.80000), (0.08900, -0.08700)]
REC709      = [(0.640, 0.330),     (0.300, 0.600),     (0.150, 0.060)]
M = np.linalg.inv(rgb_para_xyz(REC709, D65)) @ rgb_para_xyz(SGAMUT3CINE, D65)
print("matriz S-Gamut3.Cine -> Rec.709 (linhas somam ~1):")
for l in M: print("   ", " ".join(f"{v:+.4f}" for v in l), f"  soma {l.sum():.4f}")

GANHO = 1.286      # poe o cinza 18% no lugar certo depois da curva
BRANCO = 6.0       # ponto branco em linear: ~4,7 diafragmas acima do cinza 18%

def tom(x, branco=BRANCO, pe=0.012):
    """Reinhard com ponto branco: o que passa de `branco` e que vira 1,0.
    Com branco=0,92 (o erro da v1) tudo acima de 0,92 linear estourava."""
    x = np.maximum(x, 0.0)
    y = x*(1.0 + x/(branco*branco))/(1.0 + x)
    y = np.maximum(y - pe, 0.0)/(1.0 - pe)
    return np.minimum(y, 1.0)

def oetf709(y):
    y = np.clip(y, 0, 1)
    return np.where(y < 0.018, 4.5*y, 1.099*np.power(y, 0.45) - 0.099)

N = 33
eixo = np.linspace(0, 1, N)
linhas = []
for b in eixo:
    for g in eixo:
        for r in eixo:
            lin = slog3_para_linear(np.array([r, g, b]))
            lin = M @ lin
            lin = np.maximum(lin, 0.0)
            v = oetf709(tom(lin * GANHO))
            linhas.append(v)
dados = np.clip(np.array(linhas), 0, 1)
with open("lut-slog3-sgamut3cine-rec709-v2.cube", "w") as f:
    f.write("TITLE \"S-Log3 S-Gamut3.Cine para Rec.709 - PIBAC v2\"\n")
    f.write(f"LUT_3D_SIZE {N}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n")
    for v in dados: f.write(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
print(f"\nLUT gravada: {N}^3 = {len(dados)} pontos")
# conferencias de sanidade
for nome, cv in (("preto", 0.0), ("18% cinza S-Log3", 0.41), ("alta +2 diaf", 0.60), ("alta +4 diaf", 0.75), ("branco", 1.0)):
    lin = M @ slog3_para_linear(np.array([cv,cv,cv])); v = oetf709(tom(np.maximum(lin,0)*GANHO))
    print(f"   {nome:18s} entrada {cv:.2f} -> saida {v[0]:.3f} ({v[0]*255:.0f}/255)")
