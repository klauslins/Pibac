# Telas estáticas — 19 Anos, 25/10/2026

1920×1080, para o telão e para a transmissão. Geradas por
`_META/automacao/telas-19-anos.py` — para refazer em qualquer tamanho é só
rodar de novo (`--vertical` dá 1080×1920).

**Ainda não são peças aprovadas.** Pela §2.2 só vai para
`05_EXPORTS/_PUBLISH-READY/` o que passou por aprovação.

| Tela | Quando entra |
|---|---|
| `tela-espera` | antes de começar, com a casa enchendo |
| `tela-abertura` | a arte da campanha inteira — abertura de cada culto |
| `tela-batismo` | título do momento da manhã |
| `tela-intervalo` | **o intervalo entre o culto e o batismo** |
| `tela-celebracao` | título do culto da noite |
| `tela-versiculo` | o versículo tema, para qualquer pausa |

## A tela de intervalo

É a única que fica **minutos** no ar, e isso muda o problema. Ela diz
"EM INSTANTES / batismo nas águas" em vez de só preencher, porque quem assiste
de casa precisa saber que a transmissão não caiu — card bonito e mudo por dez
minutos lê como stream travado.

**Na transmissão, não deixe uma imagem parada o tempo todo.** Os testemunhos
cobrem a maior parte do intervalo; para o que sobrar, alterne `tela-intervalo`
e `tela-versiculo` a cada 30–40 s. Duas imagens se revezando já bastam para o
quadro não parecer congelado. Se der tempo de animar, uma versão com o
lettering respirando de leve resolve melhor ainda.

## O fundo

Não é azul chapado: é o gradiente com grão que o Klaus baixou, tratado.

1. **A cor foi assentada no token.** O arquivo vinha em `#1576AC` — dois graus
   de matiz do nosso. O **centro** do quadro agora é `#1876A4`.
2. **O contraste interno foi reduzido a 85%.** Sem isso, as áreas claras do
   gradiente derrubam o branco abaixo de 4,5:1 e o texto perde legibilidade
   justo onde o fundo ilumina.
3. **Vinheta de 30%.** É o que as três referências fazem — canto escuro dá
   profundidade, e é onde o rodapé se apoia.

A vinheta deixa a *média* do quadro mais escura que o token, e isso é de
propósito: vinheta é luz, não cor. A marca é a base sobre a qual a peça é
construída, não a média dela. Tentei o contrário — normalizar a média depois
da vinheta — e o centro precisa clarear tanto para compensar que o branco cai
para 3,78:1.

Medido no fundo final: branco sobre a região mais clara dá **4,55:1**.

## As regras que valem aqui

- **Branco é informação, laranja é arte.** Laranja sobre o azul dá 2,01:1 —
  horário em laranja ninguém lê. Todo horário, data e endereço saiu em branco
  (5,04:1). Creme (3,99:1) só em corpo grande.
- **O lettering vem do PNG.** Está em curvas, não é fonte, e não se redesenha
  nem se gera por IA.
- **Archivo Expanded não está instalada** nesta máquina: o display saiu em
  Montserrat ExtraBold. Substituição registrada.
- **Josué 3:5** está na redação fixa da §2.10.

## Conferir antes de usar

- Se o batismo da manhã começa às 9h ou se 9h é a EBD — a `tela-batismo` diz
  "a partir das 9h" herdado da arte do evento.
