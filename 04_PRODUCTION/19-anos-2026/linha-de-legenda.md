# Vídeo dos batizados — overlays e linha de legenda

Edição de 24/10/2026, exibição em 25/10 na transmissão do culto da manhã.
1920×1080, **23,976 fps** — casado com o bruto da FX3. Nada aqui é render
fechado: são **camadas com alfa** para entrar na timeline por cima do seu corte.

> **O bruto é 4K (3840×2160) e os overlays são 1080p.** Numa sequência 4K eles
> entram com metade do tamanho: ou monte em 1080p, ou escale os overlays em
> 200%.

Os arquivos estão em
`06_MEDIA/videos/editados/2026-10-25-batismo-19-anos/overlays/`
(pasta no `.gitignore` — o acervo fica no SSD, fora do Git).

---

## A linha de legenda

**Uma linha, sem cartela.** Quem carrega a campanha são a moldura e o lower
third; a legenda é utilidade. Um retângulo atrás de cada fala deixaria a tela
pesada num vídeo que é, no fundo, o rosto de três pessoas falando.

| | Valor |
|---|---|
| Fonte | Montserrat SemiBold (600) |
| Corpo | 48 px |
| Entrelinha | 1,25 |
| Tracking | −5 (−0,005 em) |
| Cor | branco `#FFFFFF` |
| Contorno | 2 px preto, 92% |
| Sombra | 60%, ângulo 90°, distância 2, desfoque 10 |
| Alinhamento | centralizado |
| Máximo | **40 caracteres, uma linha** |

**Posição no quadro (centro vertical do texto):**

- Normal: **Y 971**
- Elevada, quando o lower third está no ar: **Y 755**

### Por que o contorno, se é minimalista

Sem cartela, a legibilidade passa a depender inteira da sombra — e sombra
projetada não cobre a borda *de cima* da letra. Contra a água do batistério
estourada sob refletor, que é branco quase puro, o topo das letras encosta no
fundo e some.

O contorno de 2 px resolve isso e, a 48 px, não lê como legenda contornada:
lê como texto limpo. Testei sobre branco puro, sobre cinza-água `#E8EEF2` e
sobre material real da igreja — ver `prova-legenda-e-lower-third.png`.

### A regra de elevação

Medido nos arquivos, não estimado:

| Peça | Ocupa |
|---|---|
| Moldura (topo-esquerda) | x 56–542, y 48–385 |
| Lower third | x 96–689, y 832–970 |
| Legenda no rodapé | y 928–1014 |

A legenda no rodapé e o lower third dividem a faixa y 928–970. **Enquanto o
lower third estiver no ar, suba a legenda para Y 755** — sobram 34 px de
folga. É o que transmissão faz quando o gerador de caracteres entra.

### Ritmo

- **17 caracteres por segundo.** Uma cartela cheia de 40 caracteres pede
  ~2,4 s na tela.
- Mínimo **1,2 s**, máximo **6,0 s**.
- Corte a cartela em junta de sentido, nunca no meio de um sintagma. Não
  termine linha em artigo, preposição, pronome sujeito ou clítico: *"sem
  nunca me / cobrar nada"* faz o olho parar no lugar errado.

---

## As peças

### A moldura — duas versões

PNG com alfa, fica o vídeo inteiro. Placa azul arredondada a 94% no canto
superior esquerdo.

| Arquivo | Conteúdo | Quando usar |
|---|---|---|
| `moldura-19-anos-selo-1920x1080-v1.png` | só o selo 19 Anos + PIBAC (486×105) | **nos depoimentos** |
| `moldura-19-anos-1920x1080-v1.png` | selo + lettering do tema (486×337) | no batistério e em plano aberto |

A escolha não é de gosto: o fundo cenográfico dos depoimentos **já é** o
lettering *Santificai-vos*. Com a moldura completa, o tema aparece duas vezes
no mesmo quadro e as duas versões brigam. Onde o fundo não carrega o tema, a
completa volta a fazer sentido.

A placa existe por um motivo: sem ela, testei sobre um quadro real e as
marcas sumiram dentro do banner de Missões que fica no fundo do templo. Com a
placa, a peça não depende do que está atrás.

### `lt-<nome>-v1.mov` — lower third

ProRes 4444 com alfa, 6 s. Entra deslizando pela esquerda em 0,7 s, segura e
sai em 5,0 s. Filete laranja, placa azul, nome em branco 50 px, função em
creme 25 px caixa alta.

**Os quatro já estão renderizados**, casados com os clipes:

| Clipe | Arquivo |
|---|---|
| `FX3-20261024_0335` | `lt-pr-moises-v1.mov` |
| `FX3-20261024_0337` | `lt-davi-v1.mov` |
| `FX3-20261024_0338` | `lt-maria-jose-v1.mov` |
| `FX3-20261024_0339` | `lt-carlos-darcio-v1.mov` |

O bruto está em `06_MEDIA/videos/brutos/2026-10-24-depoimentos-batismo/`, com
manifesto e hashes no `README.md` da pasta.

Para refazer qualquer um, ou corrigir grafia:

```
cd ~/OpenMontage/remotion-composer/projects/pibac-batismo
./render-nomes.sh "Maria Silva" "João Pereira" "Ana Costa"
```

Para quem tem função diferente, nome e papel separados por `|`:

```
./render-nomes.sh "Pr. Aurélio|pastor da PIBAC"
```

O script já põe o arquivo na pasta certa, trata acento no nome e **falha se o
render sair sem canal alfa** — que é o erro que entraria preto na timeline
sem ninguém perceber até a exibição.

### `encerramento-19-anos-alfa-v1.mov`

ProRes 4444 com alfa, 8 s. O azul entra dissolvendo, então ele pode ficar
sobre o fim do último depoimento em vez de entrar com corte seco. Ordem:
tema → estrelas → lockup → versículo, cada um com o seu tempo.

Versículo na redação fixa da §2.10, em branco:

> Santificai-vos, porque amanhã o Senhor fará maravilhas no meio de vós.
> Josué 3:5

---

## Legenda automática

`_META/automacao/legendar.py` transcreve o vídeo e escreve um SRT **já com as
regras acima aplicadas** — 40 caracteres, uma linha, corte em junta de
sentido. O Premiere importa o SRT e você só aplica o estilo.

```
/Users/klaus/OpenMontage/.venv/bin/python3 \
  _META/automacao/legendar.py depoimento-maria.mp4
```

Use `--modelo medium` (padrão) para fala real. O script corrige referências
bíblicas que o reconhecimento costuma errar, mas **confira os nomes próprios
e as citações antes de usar** — a §2.10 vale para legenda também.

Ele não substitui revisão: transcrição automática erra nome de pessoa com
frequência, e nome errado na tela num depoimento de batismo é o tipo de erro
que a igreja inteira vê.

---

## Os limites

**§2.9 — dado pessoal.** O que a pessoa contou de saúde, família ou dinheiro
não vira legenda só porque está no áudio. Se entrou no corte, tem que estar
coberto pela autorização assinada, item por item.

**§2.10 — versículo.** Qualquer citação na tela confere texto e referência na
RA antes de renderizar.

**§2.8 — menores.** Se algum dos três for menor de idade, a autorização é dos
responsáveis e tem que estar assinada antes da exibição, não depois.

**Autorização assinada dos três** em
`01_STRATEGY/_fontes/autorizacoes-de-imagem/` antes de a peça ir ao ar.
