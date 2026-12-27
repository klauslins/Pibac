---
tipo: referencia
cliente: pibac
titulo: Pix da Campanha da Construção 2027 — "Meu Metro Quadrado"
usar_quando: precisar conferir se um QR Code ou link de Pix que chegou é mesmo o da campanha, antes de pôr em peça ou repassar
status: ativo
atualizado: 2026-12-20
---

# Pix da campanha — recebedor conferido

Código recebido do cliente em 20/12/2026 e validado campo a campo.

| Campo | Valor |
|---|---|
| Chave Pix | CNPJ `09.392.888/0001-20` |
| Nome no código | `PRIMEIRA_IGREJA_BATISTA_D` (cortado no limite de 25 caracteres do campo 59) |
| Cidade | `BRASILIA` |
| Identificação (campo 02) | `Campanha_construcao` |
| txid | `qMQnmYZW0fQlcaw0M7G0FGq58` |
| Valor | **sem valor fixo** — quem doa digita a quantia |
| CRC16 | `92B8` |

**Como foi conferido (não por semelhança):**

- O **dígito verificador do CNPJ fecha**, e o CNPJ é o mesmo já conferido na
  Receita Federal e registrado em `01_STRATEGY/briefing-cliente.md`.
- O **CRC16 calculado bate com o do código** — ou seja, o texto não foi editado
  depois de gerado. É exatamente aí que mora a fraude de troca de QR em
  campanha de igreja: o golpista troca a chave e esquece de recalcular o CRC.

Chegou junto um link de retaguarda do Banco do Brasil
(`pagamentospix.apps.bb.com.br/fallback`), que é a página aberta quando o QR é
tocado num aparelho sem o app do banco. O parâmetro dele traz só
`{"opr":"PIXQRC","id":"b306d505-…"}` — um id interno do BB. **Não dá para provar
pelo texto que esse link e este código são o mesmo QR**; chegaram juntos, mas
quem confirma isso é quem gerou, no internet banking.

## Este QR é estático — não rastreia doador

Pediram um rastreio do Pix para cair no painel de acompanhamento dos líderes com
a comprovação. **Este código não faz isso**, e dá para afirmar pela estrutura:

- Num QR **dinâmico** (o único que vincula pagamento a pessoa) o campo 26 traz
  uma **URL** no subcampo `25`, no lugar da chave. Aqui o campo 26 traz a chave
  (`01`) e texto livre (`02`) — é **estático**.
- Não há campo `54` (valor), e o txid `qMQnmYZW…` é **fixo**: todo mundo que
  pagar cai no mesmo identificador.

Ou seja: o dinheiro entra na conta do CNPJ, mas **não entra no placar sozinho**.
Alguém precisa olhar o extrato e lançar. Em 20/12/2026 o placar do site marcava
`R$ 0` e `0 de 500 m²`.

O site tem `oferta.html`, onde quem oferta **em dinheiro** avisa a tesouraria,
que confirma ao receber — e é isso que alimenta o placar. Não há área de
liderança linkada na home, e não há nada neste repositório sobre painel,
rastreio de Pix ou acesso de líderes.

> **Em andamento:** o Klaus trata a API Pix direto com o **gerente do BB, que é
> membro da igreja**. Combinado em 20/12/2026, para tratar no fim de semana —
> provavelmente na própria igreja. Isso encurta o caminho:
> a credencial precisa sair em nome da igreja, e o gerente é quem abre o
> processo pelo lado do banco.

Para rastrear por doador seria preciso **cobrança por pessoa pela API Pix do BB**
(um txid por carnê), o que exige credencial registrada em developers.bb.com.br e
decisão de quem responde pela igreja. Não é configuração de QR impresso.

**Em peça, preferir o site da campanha** (`metroquadrado.pibaguasclaras.org.br`),
que é o que está no QR da cartela do vídeo: ele reúne cadastro, carnê e Pix num
lugar só e deixa a secretaria saber quem participou. Um QR de Pix direto recebe
o dinheiro mas não registra o irmão na campanha.

O campo de valor estar vazio combina com o discurso gravado pelo pastor
("dentro do seu limite", "meio metro, a décima parte") — não força valor único.
