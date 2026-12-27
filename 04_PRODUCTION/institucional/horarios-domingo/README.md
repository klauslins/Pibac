# Story — Horários de domingo

Há **dois modelos** da mesma peça. Os dois dizem exatamente a mesma coisa e
carregam o mesmo fio condutor; o que muda é a construção.

Duração: **20s**, cinco painéis.

| Modelo | Arquivo | Como é |
|---|---|---|
| **Carrossel** (atual) | `story-horarios-domingo-carrossel-v1.mp4` | 70% de cima com duas fileiras de fotos correndo em sentidos opostos, sem parar; 30% de baixo em areia com a informação |
| Emenda | `story-horarios-domingo-v1.mp4` | Foto cheia de quadro, 15 planos costurados por velocidade |

O carrossel é o modelo preferido: o texto não briga com a foto, o movimento é
contínuo sem depender de emenda, e as fotos aparecem com brilho natural em vez
de escurecidas para carregar tipo por cima.

---

## O modelo carrossel

Divisão fixa em 70/30. As fotos nunca cortam — duas fileiras de cards 3:4
deslizam a 3,4 px/quadro em sentidos opostos do primeiro ao último quadro. São
24 fotos, listadas em `fontes/fotos-usadas-carrossel.txt`.

**Página branca.** Cards arredondados (raio 30) flutuando nela; o branco dos
vãos entre as fotos é o mesmo da página inteira. Não há blocos de fundo — o
que separa a zona das fotos da zona do texto é uma linha fina de 2px em
neutra.média, alinhada à margem do texto, com 34px de ar acima dela (maior que
o vão entre os cards, senão ela lê como mais um vão e some).

**Contraste.** Sobre branco todas as razões sobem: marca 4,50:1 (passa em texto
normal, não só grande, ao contrário dos 3,77:1 que dava sobre areia), tinta
14,0:1, texto suave 5,09:1. A peça inteira passa em AA.

**Uma gramática só nos quatro painéis: herói → régua → detalhe.** Tudo
alinhado à esquerda na mesma margem e encostado na base do painel.

| Painel | Herói | Detalhe | Entra em |
|---|---|---|---|
| Abertura | DOMINGO | DIA DO SENHOR | 0 |
| 1º tempo | 9H · das 9h às 11h30 | ESCOLA BÍBLICA DOMINICAL | 260 |
| 2º tempo | 18H · das 18h às 20h | CULTO DE CELEBRAÇÃO | 540 |
| Versículo | Salmo 118.24 | SALMO 118.24 · RA | 800 |
| Fecho | TEM LUGAR PRA VOCÊ | endereço e site | 1030 |

### O versículo

> "Este é o dia que o SENHOR fez; regozijemo-nos e alegremo-nos nele."
> — **Salmo 118.24**, RA

A igreja usa a **RA — Almeida Revista e Atualizada** (confirmado 18/10/2026; o
`AGENTS.md` §2.10 trazia isso como `#CONFIRMAR` e foi atualizado). Na RA o nome
divino é impresso em caixa alta, e a peça mantém assim.

O build do versículo é comprimido de propósito (~0,8s): as linhas revelam em
sequência, porque um versículo pede leitura linha a linha, mas o painel não
pode chegar vazio como os outros não chegam.

O nome do culto é linha de detalhe em 42px, não em 25px ao lado do numeral: ele
diz O QUE é e precisa de peso. A faixa de horas flui logo depois do numeral, na
mesma linha — ancorada na margem direita ela abria um buraco no meio da linha.

**A saída do painel é dissolve, não só rolagem.** A rolagem sozinha tinha dois
defeitos no fundo branco: a letra era cortada em cima pela borda do recorte —
e, sem fronteira de cor entre a zona das fotos e a do texto, esse corte lia
como falha e não como máscara; e o detalhe do painel que saía passava logo
acima do herói que entrava, de modo que por ~0,3s "dois encontros, o dia
inteiro" parecia rótulo do 9H. Duas correções: o fade corre **adiantado** em
relação ao deslocamento (zera na metade do percurso, não no fim), e a borda de
cima do recorte é **esfumada** por máscara de 56px. A linha fina fica fora do
recorte — dentro dele a máscara apagaria ela junto.

**A faixa é um painel rolante.** O bloco que sai sobe para fora dela no mesmo
movimento em que o próximo sobe por baixo, os dois recortados pela borda —
painel de aeroporto. Foi o que resolveu os dois defeitos que perseguiam a
peça: não sobra vão em branco entre um horário e outro, e dois textos nunca
desenham por cima um do outro.

**Contraste** (`00_BRAND/cores/paleta.md`): o numeral em marca sobre areia dá
3,77:1 — passa em texto grande, que é o caso a 172px. Todo texto pequeno vai em
tinta sobre areia, 11,7:1. Nada de texto corrido em azul.

**Área segura:** os ~250px de baixo do Story são onde o Instagram desenha a
barra de mensagem. A informação mora no topo da faixa (1404–1680), nunca
embaixo dela.

**O odômetro entra já girando.** Parado ele exibiria "0H" na abertura do bloco
da EBD, e "9H" ao lado de CULTO DE CELEBRAÇÃO na virada — horário que não
existe. O giro começa antes do painel assentar.

---

## O modelo emenda

Peça de motion para Stories (1080×1920, 15s, 60fps) anunciando os dois
encontros de domingo. Não é campanha: é peça institucional permanente, pode
rodar em qualquer semana do ano.

## O que a peça diz

| Bloco | Conteúdo |
|---|---|
| Abertura | DOMINGO — "dois encontros, o dia inteiro" |
| 1º tempo | ESCOLA BÍBLICA DOMINICAL — **9H** — 9h às 11h30 |
| 2º tempo | CULTO DE CELEBRAÇÃO — **18H** — 18h às 20h |
| Fecho | TEM LUGAR PRA VOCÊ — Rua Jerivá, nº 5, Águas Claras |

Horários conforme a agenda fixa de domingo registrada no `AGENTS.md`.

## O fio condutor

**O relógio do domingo andando.** O numeral é um odômetro só, de ponta a
ponta: rola até 9 na EBD e segue de 9 até 18 no culto, com o carry visível.
A peça não mostra dois horários soltos — mostra o dia passando entre eles.

Esse device é exclusivo desta peça. A da Feira Missionária usa onda; esta usa
relógio. Não repetir movimento entre peças.

## Como foi feito

Remotion, pelo OpenMontage (`projects/pibac-domingo-horarios`). A fonte está
em `fontes/remotion-horarios-domingo-v1.tsx` — cópia de referência; o projeto
que renderiza vive no OpenMontage.

Recursos usados da biblioteca `src/fluid`:

- `RollingNumber` — o odômetro das horas
- `RackFocus` — a foto sai de foco de verdade (duas cópias cruzando) enquanto
  o número rola, e volta quando o plano troca
- `MaskedWords` — todo o texto nasce de dentro de máscara e sai por ela
- `StreakBlur` — o borrão direcional das emendas
- `Flood` — a virada azul da marca, entrando de fora do quadro
- `Camera` / `Layer` / `Stage`

Montagem: 15 planos costurados por velocidade, não por corte. Na emenda o
plano que sai acelera e borra na direção do movimento e o que entra já chega
andando e desacelera — o olho lê um movimento, não um corte.

Cores e tipos saem de `00_BRAND/tokens/tokens.json`. Nenhum hex escrito à mão.

## Fotos

19 fotos do acervo, listadas em `fontes/fotos-usadas.txt`, de três domingos
(04/10, 13/09 e a EBD de 11/10).

**Nenhuma criança ou adolescente identificável entra na peça** (`AGENTS.md`
§2.8) — não há autorização de imagem arquivada. A triagem excluiu toda foto
com menor reconhecível, inclusive a sessão `2026-08-09-ebd` inteira.

> Atenção: a pasta `06_MEDIA/fotos/tratadas/2026-08-09-ebd` está com nome
> errado. O conteúdo é a **formatura de juniores**, não EBD. Renomear.
