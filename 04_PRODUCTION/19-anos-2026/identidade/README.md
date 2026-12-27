# Identidade dos 19 Anos — sistema de campanha

**Vale para 25/10/2026 e acaba ali.** Esta é uma camada temporária sobre a
marca, não uma marca nova. Depois do fim de semana, arquive — não migre nada
disto para `00_BRAND/`.

Tudo aqui foi **medido** nos arquivos de arte originais
(`PAINEL_TEMPLO_PIBAC_2026.ai`, `PAINEL_AREA EXTERNA_PIBAC_2026.ai`,
`camiseta-versiculo-frente-_Final_Pibac.ai`), não estimado de print.

---

## A paleta

| | Valor | Para quê |
|---|---|---|
| Azul campanha | `#1876A4` | fundo |
| Laranja | `#FE8100` | lettering e destaque |
| Creme | `#E7E9A8` | estrelas, referência bíblica |
| Branco | `#FFFFFF` | todo texto informativo |

`#4D80AB` aparece nos mockups de camiseta — **é a cor do tecido, não da
identidade.** Não use como cor de peça.

## Por que isso ainda parece PIBAC

O azul da campanha tem matiz **199,7°**; o da marca, **201,6°**. Menos de dois
graus de distância. Não é outro azul — é o azul da marca escurecido e
levemente dessaturado, para o laranja ter espaço.

E o laranja está a **169,2°** do azul, quase exatamente o complementar. É daí
que vem o salto: não é um laranja qualquer, é o oposto do azul da casa.

## A regra de contraste, que é a única rígida aqui

| Sobre o azul | Razão | Veredito |
|---|---|---|
| Branco | 5,04:1 | passa AA em texto normal |
| Creme | 3,99:1 | só texto grande |
| **Laranja** | **2,01:1** | **reprova em qualquer tamanho** |

O laranja sobre o azul não tem contraste para ser lido. Num painel de 4 metros
isso não importa — ninguém *lê* o lettering, reconhece. **Numa animação de
celular, importa muito**: tela pequena, movimento e compressão de vídeo comem
o pouco contraste que existe.

Então:

- **Laranja é arte.** O lettering, o "19", ornamento. Nunca horário, data,
  endereço ou instrução.
- **O que precisa ser lido vai em branco.** Hora do culto, data, local.
- **Creme só em corpo grande.** Serve para a referência bíblica, não para
  legenda.

## As fontes

Extraídas dos próprios `.ai`, não deduzidas de olho:

| Fonte | Onde | Situação |
|---|---|---|
| **Pretty Boy Medium** | nos quatro arquivos | **versão DEMO da Fontspring** |
| Irzuley Regular | só na camiseta v4 | instalada |
| Source Serif Variable | só na camiseta v4 | aberta, da Adobe |

O único texto que continua vivo em algum arquivo é a palavra **"Anos"**, no
painel do templo. Todo o resto já está em curvas.

### O lettering não é nenhuma delas

Comparei "Santi" renderizado nas três contra a arte: Pretty Boy é serifada,
Irzuley é uma condensada gótica, e o lettering é pincel. Nenhuma bate.

Como o lettering está em curvas, **o arquivo não registra o que o produziu** —
pode ser desenho à mão ou uma fonte de pincel que foi convertida antes de
salvar. Não dá para afirmar qual, e por isso não dá para redigitar.

Na prática a regra é a mesma do §2.12 do `AGENTS.md` para a marca: **não se
redesenha, não se vetoriza automaticamente, não se gera por IA.** Use os
arquivos de `assets/`; se precisar de outro tamanho, volte ao `.ai`.

Se alguém souber qual fonte foi usada, vale registrar aqui — com ela, as
animações poderiam usar texto vivo em vez de raster.

### Licença da Pretty Boy — decidido

Os arquivos instalados se chamam `fontspring-demo-prettyboy-*.otf`, e o nome
embutido nos `.ai` é `FONTSPRINGDEMO-PrettyBoyMediumRegular`, ou seja, a
versão demo da Fontspring.

**Decisão de Klaus, em 23/10/2026: a campanha sai como foi feita.** O material
dos 19 Anos — painéis, camisetas e as animações — usa a fonte no estado atual.

Registrado aqui para que não se reabra a cada peça nova. Se um dia a igreja
quiser regularizar, o ponto de troca é pequeno: a Pretty Boy só aparece no
lockup "19 Anos", e o único texto vivo em todo o material é a palavra "Anos".

## As camadas, em `assets/`

Separadas de propósito, porque numa animação elas não entram juntas:

| Arquivo | O que é | Em animação |
|---|---|---|
| `lettering-santificai-vos-v1.png` | só o lettering laranja | o herói — entra por último e sozinho |
| `estrelas-e-referencia-v1.png` | estrelas creme + JOSUÉ 3:5 | brilham em tempos diferentes do lettering |
| `lockup-19-anos-v1.png` | "19 Anos" + marca PIBAC | assinatura, entra e fica |

Todas em PNG com alfa real, extraídas do painel do templo (o arquivo de maior
resolução). O alfa foi conferido compondo sobre branco, tinta e laranja.

**Se precisar de mais resolução**, re-extraia do `.ai` em escala maior — não
amplie o PNG.

## Tipografia

O `tokens.json` da marca pede Archivo Expanded no display e Montserrat no
texto. **A Archivo não está instalada neste Mac**; só Montserrat está. Em peça
de campanha isto raramente pesa, porque o display é o lettering desenhado —
mas se precisar de título tipografado, use Montserrat ExtraBold e registre a
substituição.

## O que falta

- O lettering em vetor. Hoje temos raster extraído. Para animar traço a traço
  (desenhar a letra em tempo real) é preciso o caminho vetorial do `.ai`.
- As estrelas separadas umas das outras, se a animação for fazê-las brilhar em
  sequência. Hoje estão numa camada só.
