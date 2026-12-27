# LUTs de camera

## lut-slog3-sgamut3cine-rec709-v2.cube

Conversao **S-Log3 / S-Gamut3.Cine -> Rec.709** para o material da **Sony FX3**.

Nao veio da Sony: foi construida aqui, em `_META/automacao/` (gerador `fazer_lut.py`), a
partir da curva publicada do S-Log3 e da matriz derivada das primarias do S-Gamut3.Cine e
do Rec.709. 33x33x33 pontos.

**Conferencias que ela passa:**

| entrada | saida |
|---|---|
| preto (codigo 0) | 0 / 255 |
| cinza 18% (codigo 0,41) | 104 / 255 |
| alta +2 diafragmas | 195 / 255 |
| alta +4 diafragmas | 250 / 255 |
| branco (codigo 1,0) | 255 / 255 |

**A v1 foi descartada e por que.** Ela usava ponto branco 0,92 na curva de tom. Como o
S-Log3 guarda luz muito acima de 1,0 em linear, tudo acima de 0,92 era esmagado em 255:
no clipe 0405 isso dava **41,9% do quadro estourado**. A v2 usa ponto branco 6,0 — cerca de
4,7 diafragmas acima do cinza 18% — e o estouro cai para **menos de 0,1%** no material do
depoimento. O bruto nunca estourou: o codigo maximo da camera nesses clipes e 224.

As tres linhas da matriz somam 1,0000 — ou seja, cinza neutro continua neutro.

**Como usar no ffmpeg:**

    -vf "lut3d='.../lut-slog3-sgamut3cine-rec709-v2.cube'"

Ela entrega uma base Rec.709 correta, **sem look**. A cor de cada peca entra por cima
disso, e fica registrada no roteiro da peca.

**Serve para:** todo bruto da FX3 gravado em S-Log3 / S-Gamut3.Cine. Os clipes vem com
`color_transfer` e `color_primaries` marcados como *unknown* no arquivo, entao a camera nao
declara o log — quem sabe e quem gravou.
