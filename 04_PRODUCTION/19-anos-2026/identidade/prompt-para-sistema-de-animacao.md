# Prompt para a sessão do sistema de animação

Copie daqui para baixo.

---

Preciso de uma animação de abertura para o **telão da igreja**, com a
identidade dos 19 Anos da PIBAC. O design system já está montado — leia antes
de começar:

```
/Volumes/Jessé_Lima/05_DEV/Pibac/04_PRODUCTION/19-anos-2026/identidade/README.md
/Volumes/Jessé_Lima/05_DEV/Pibac/04_PRODUCTION/19-anos-2026/identidade/tokens-19-anos.json
```

## Formato

1920×1080, 30fps, cerca de 18 a 22 segundos. Projeção em telão, vista de longe
— tudo precisa ser grande. Sem áudio.

## Estrutura: quadros separados, um de cada vez

Não é tudo se montando numa tela só. Cada parte tem o seu momento, aparece,
respira e sai antes da próxima entrar:

1. **A marca da igreja**
2. **O tema** — o lettering "Santificai-vos"
3. **19 Anos** — a idade, com a marca
4. **O versículo**

As transições entre os quadros devem ser **sóbrias**: um esmaecimento calmo
para o azul de fundo entre um e outro. Nada de varredura, giro, estouro ou
efeito chamativo. É abertura de culto, não vinheta de TV — a base tem que ser
digna, e o ritmo, lento.

Dentro de cada quadro pode haver movimento (uma entrada suave, uma respiração
de escala, um brilho que floresce). O que não pode é movimento entre quadros.

## Os arquivos

Em `04_PRODUCTION/19-anos-2026/identidade/assets/`:

| Arquivo | Tamanho | O que é |
|---|---|---|
| `lettering-santificai-vos-v1.png` | 1921×1685 | o lettering laranja |
| `estrelas-e-referencia-v1.png` | 1921×1685 | estrelas + "JOSUÉ 3:5" |
| `lockup-19-anos-v1.png` | 1921×1685 | "19 Anos" + marca, no quadro compartilhado |
| `lockup-19-anos-solto-v1.png` | 1921×235 | o mesmo lockup, recortado justo |

**Atenção ao alinhamento:** os três de 1921×1685 compartilham o mesmo quadro e
recompõem a arte original quando sobrepostos com a MESMA transformação. Se
precisar deles juntos, não recorte nenhum. O `-solto` é para quando o lockup
aparece sozinho e precisa de posição própria.

A marca permanente da igreja está em
`00_BRAND/logo/horizontal/png/` — use `logo-h-branco-v1.png` sobre o azul.

**Não existe ainda** o "19 Anos" separado da marca da igreja: no lockup eles
são uma peça só, e não há vão limpo para cortar por programa. Se o quadro 3
precisar dos dois separados, recorte à mão no `.ai`:
`~/Downloads/PAINEL_TEMPLO_PIBAC_2026..ai`.

## Paleta

| | | |
|---|---|---|
| Azul campanha | `#1876A4` | fundo |
| Laranja | `#FE8100` | lettering e ornamento |
| Creme | `#E7E9A8` | estrelas, referência bíblica |
| Branco | `#FFFFFF` | texto que precisa ser lido |

## A regra que não se quebra

**Laranja sobre o azul dá 2,01:1 de contraste.** Não serve para texto lido, em
tamanho nenhum. Num painel de 4 metros ninguém lê o lettering — reconhece. Num
telão com projetor, o contraste piora ainda mais.

Então: **laranja é arte** (lettering, ornamento). **Branco é texto** (o
versículo, qualquer informação). Creme só em corpo grande.

Branco sobre o azul: 5,04:1. Creme: 3,99:1.

## O versículo

Redação **fixa**, definida no `AGENTS.md` §2.10 da igreja. Use exatamente
assim, sem trocar por outra tradução:

> Santificai-vos, porque amanhã o Senhor fará maravilhas no meio de vós.
>
> Josué 3:5

Em branco, grande o bastante para ler do fundo do templo.

## Tipografia

- **Montserrat** está instalada e é a fonte de texto da igreja.
- **Archivo Expanded** é o token de display, mas **não está instalada** nesta
  máquina. Se precisar de display tipografado, use Montserrat ExtraBold e
  registre a substituição.
- O lettering "Santificai-vos" **não é fonte**. Está em curvas, não
  corresponde a nenhuma fonte do arquivo, e não pode ser redigitado. Use o PNG.
  Mesma regra do §2.12 que vale para a marca: não se redesenha, não se
  vetoriza automaticamente, não se gera por IA.

## Entrega

MP4 em `06_MEDIA/videos/editados/`, nomeado
`abertura-19-anos-telao-v1.mp4`. Essa pasta está no `.gitignore` — o acervo
fica no SSD, fora do Git.
