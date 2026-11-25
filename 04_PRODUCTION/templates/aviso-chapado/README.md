# Aviso em fundo chapado

Modelo de aviso e chamada curta: fundo de uma cor só, ou foto com película da
marca em gradiente. Feito para o que precisa ser lido em dois segundos — "hoje
não haverá culto", "mudança de horário", "inscrições abertas".

Primeira peça: *hoje não haverá culto de oração*, 25/11/2026.

```bash
python3 _META/automacao/aviso-peca.py \
  04_PRODUCTION/templates/aviso-chapado/exemplo-aviso-sem-culto.json \
  05_EXPORTS/_PUBLISH-READY
```

Formatos: `feed` 1080×1350, `story` 1080×1920, `quadrado` 1080×1080. No story o
texto fica entre 250 e 1670 px — fora disso a interface do Instagram cobre.

Para peça com textura, vetor ou diagramação composta, use o
[convite em arcos](../convite-arcos/README.md), que roda em HTML.

---

## A regra de fundo, que vem da paleta

De `00_BRAND/cores/paleta.md`, não de gosto:

| Uso | Fundo | Texto |
|---|---|---|
| Convite, chamada, evento | marca `#007CC2` | **branco puro** |
| Texto, informação, reflexão | areia `#EFEAE4` | tinta; marca nos títulos |
| Slide, rodapé, barra | profunda `#475E6B` | branco |

**Sobre a marca, só branco.** A areia dá 3,77:1 e reprova; a clara dá 2,88:1.
A hierarquia vem de corpo, peso e tracking — nunca de cor. O script recusa salvar
se algum papel de texto ficar abaixo de 4,5:1 (3,0:1 no título grande).

## Foto de fundo com película

```json
"foto": "06_MEDIA/fotos/tratadas/.../AKZ06962.jpg",
"modo": "multiplicar",
"desfoque": 0.022,
"veu_degrau": 0.35
```

A opacidade da película **não é escolhida**: ela sobe até o texto bater 4,5:1
contra o pior pixel da faixa onde o texto cai, e o topo fica um degrau abaixo —
é o que faz o gradiente.

Use `"modo": "multiplicar"`. Em opacidade normal o pixel claro da foto atravessa
e, como branco sobre a marca já está em 4,5044:1, qualquer clareada reprova. Em
multiply o pixel mais claro possível passa a ser a própria cor da película.

`desfoque` é fração da largura (0,022 ≈ 24 px em 1080), não pixel solto: a mesma
peça em outro formato mantém o borrão.

---

## Campos do JSON

| Campo | O que é |
|---|---|
| `arquivo` | nome do PNG de saída (§2.3) |
| `formato` | `feed`, `story`, `quadrado` |
| `fundo` | `marca`, `areia`, `profunda` ou `tinta` |
| `logo` | arquivo em `00_BRAND/logo/horizontal/png/` — a branca em fundo escuro |
| `sobretitulo` | linha pequena em caixa alta, tracking largo |
| `titulo` | o que a pessoa lê primeiro, em Archivo Expanded |
| `versiculo` / `referencia` | **confira em RA** (§2.10) |
| `destaque` / `subdestaque` | data e complemento |
| `nota` | lista de parágrafos |
| `foto` / `modo` / `desfoque` / `veu_min` / `veu_degrau` / `foco_y` | fundo de foto |

## Regras que valem aqui

- **Foto de membro não entra em commit** — repositório público, histórico
  permanente.
- **Criança ou adolescente só com autorização assinada** (§2.8). Plano de costas
  resolve: ninguém fica identificável.
- **Nada de hex, corpo ou espaçamento na mão** (§2.11).
- Aviso de ausência fecha melhor apontando o próximo encontro do que só na
  negativa — mas a informação do próximo encontro é dado da igreja: confirme
  antes, não invente (§2.7).
