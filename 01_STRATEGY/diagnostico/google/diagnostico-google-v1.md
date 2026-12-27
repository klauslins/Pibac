---
tipo: diagnostico
cliente: pibac
titulo: "Diagnóstico do Google — perfil da igreja e site"
usar_quando: for mexer no Perfil da Empresa no Google, no SEO do site ou nos metadados do Wix
status: ativo
atualizado: 2026-12-09
---

# Diagnóstico do Google — PIBAC

> Medido em **08/12/2026** contra o site no ar (`pibaguasclaras.org.br`), o
> `sitemap.xml`, a busca do Google e o perfil no Maps. Tudo aqui foi conferido na
> fonte; o que não deu para confirmar está marcado como tal.

---

## 1. O retrato: a igreja já é achada, mas se apresenta mal

Buscando **"igreja batista águas claras"** em Águas Claras/DF, a PIBAC aparece
**em primeiro lugar** no bloco de locais, com **4,8 (58 avaliações)**.

Isso é bom e é o ponto de partida: o problema **não** é visibilidade, é o que a
pessoa vê quando encontra.

### Onde a PIBAC está, perto de quem disputa a mesma busca

| Igreja | Nota | Avaliações |
|---|---|---|
| Batista Koinonia — Campus Norte | 4,8 | **559** |
| **Igreja Batista Filadélfia (Águas Claras)** | 4,9 | **219** |
| Primeira Igreja Batista em Guará | 4,8 | 193 |
| Primeira Igreja Batista de Brasília | 4,8 | 150 |
| Igreja Batista Permanecer | 5,0 | 29 |
| **PIBAC** | **4,8** | **58** |

A Filadélfia fica no mesmo bairro e tem **3,8× mais avaliações**. A nota da PIBAC
é ótima; o volume é o que está baixo. E as avaliações que o Google escolhe mostrar
são de **4 anos, 1 ano e 6 anos atrás** — o perfil parece parado.

---

## 2. O problema mais grave: 40 das 50 páginas têm o mesmo título

Coletei o `<title>` das 50 páginas do `sitemap.xml`, uma por uma:

```
40x  "Primeira Igreja Batista de Águas Claras"
```

O título é o texto azul clicável no Google e o sinal mais forte que a página
manda sobre o assunto dela. Com 40 títulos idênticos, quem busca
**"horário de culto igreja batista águas claras"** não recebe uma página que
diga isso — recebe uma lista de resultados iguais, e o Google não sabe qual
mostrar.

**Sintoma disso já visível:** no teste de busca, o primeiro resultado orgânico do
site não foi a home nem a agenda — foi **`/escala-de-servico`**, a escala interna
de voluntários.

➡️ Correção pronta para aplicar: **[`titulos-descricoes-propostos-v1.csv`](titulos-descricoes-propostos-v1.csv)**
— as 50 páginas com título e descrição novos, já dentro do limite de caracteres
(nenhum título acima de 60, nenhuma descrição acima de 160).

---

## 3. O Google está publicando o nome do pastor anterior

A página `/nosso-pastor` tem a foto certa (`Pr. Moisés.jpeg`), mas a
**descrição e o `og:description` nunca foram atualizados**:

```
description: "Pastor Sinval Marinho, pastor presidente da
              Primeira Igreja Batista de Águas Claras"
```

E é exatamente esse texto que o Google exibe hoje como sublink do site na busca
pelo nome da igreja. Conferido na página no ar, não só no snippet.

> O conteúdo visível está certo. O erro está no campo de SEO do Wix, que foi
> esquecido quando a página foi atualizada. **É o conserto mais urgente e mais
> barato da lista.**

---

## 4. Descrições trocadas entre ministérios

Não é só repetição — em nove páginas a descrição é de **outro** ministério:

| Página | O que a descrição diz hoje |
|---|---|
| `/carona-solidaria` | "TADEL na Primeira Igreja Batista…" |
| `/crer-centro-de-reabilitacao-emocional` | "TADEL na Primeira Igreja Batista…" |
| `/maosamigas` | "Cultos de Celebração…" |
| `/minmulheres` | "Cultos de Celebração…" |
| `/corpodiaconal` | "História da Primeira Igreja Batista…" |
| `/oracao-matutina` | "Pequenos grupos…" |
| `/pgm-roteiros` | "Coral Infantil…" |
| `/reflexoes-pastorais` | "Maratona de Leitura da Bíblia…" |
| `/projetos` | "Agenda da Primeira Igreja Batista…" |

Mais **7 páginas sem descrição nenhuma** (`/blank`, `/juventude-farol`,
`/cópia-jovens-e-adolas`, `/galeria`, `/eventos`, `/sucessaopastoral`,
`/escala-de-servico`) e um erro de digitação em `/maratona`: *"daPrimeira"*.

---

## 5. "em Águas Claras" × "de Águas Claras"

O nome oficial é **Primeira Igreja Batista *de* Águas Claras**. Mas o
`<title>` da home — e por consequência o nome do site no Google — está como
**"em Águas Claras"**:

```
TITLE: Primeira Igreja Batista em Águas Claras
og:site_name: pibac
```

O briefing já tinha apontado isso. Segue errado no ar. (`og:site_name` em
minúscula também: aparece assim quando alguém compartilha o link.)

> **RESOLVIDO em 09/12/2026.** O `og:site_name` **não** vem de Informações do
> negócio → Nome (esse já estava certo). Vem de **Configurações → Configurações
> do site → Nome do site**, que estava como `pibac`. Trocado para `PIBAC`; a
> mudança propaga sem republicar e corrigiu de uma vez o sufixo `| pibac` em
> todas as páginas que usavam o título padrão. O `<title>` da home passou a
> "Primeira Igreja Batista de Águas Claras — PIBAC". Conferido no site no ar.

---

## 6. Dados estruturados com erro de país no telefone

> **RESOLVIDO em 09/12/2026.** A origem do `+61 30327987` era o campo **Telefone**
> em Configurações → Informações do negócio, preenchido como `+61 30327987` — o
> "+" colado faz o 61 de Brasília virar código da Austrália. Corrigido ali para
> `+55 61 3032-7987`, o que conserta o JSON-LD na origem **sem** precisar
> converter a home em marcação personalizada (que desligaria a atualização
> automática para sempre). O `jsonld-home-church-v1.json` fica como referência
> do bloco `Church` completo, caso a igreja queira adotá-lo depois. Conferido no
> site no ar.

O site manda para o Google um bloco `JSON-LD` descrevendo a igreja. Dois
problemas reais nele:

```json
"@type": "LocalBusiness",
"telephone": "+61 30327987"
```

1. **`+61` é o código da Austrália.** O certo é `+55 61 3032-7987`. Como está, o
   número não é interpretado como brasileiro.
2. **`LocalBusiness` é genérico.** Existe o tipo `Church` no schema.org, que é o
   que o Google usa para entender templo, horário de culto e denominação.
3. **Faltam `openingHours` e `geo`** (coordenadas) — justamente os campos que
   alimentam horário de culto e mapa no resultado de busca.

> **Resolvido em 09/12/2026.** O **(61) 99118-4691** é o número oficial: aparece no
> `AGENTS.md`, no Perfil da Empresa (conferido por dentro) e no rodapé do site — três
> fontes independentes. O fixo **3032-7987** só existe na marcação quebrada do site,
> junto com o `+61` da Austrália. O JSON-LD de substituição já usa o 99118-4691.
> Resta só perguntar à secretaria **se o fixo ainda existe** e deve ser listado como
> telefone adicional — não é bloqueio.

---

## 7. O perfil no Google: horários quase certos, um erro

Os horários do perfil estão **melhor do que eu esperava** — alguém configurou com
cuidado, inclusive os cultos:

| Agenda oficial (AGENTS.md) | Perfil no Google |
|---|---|
| Quarta · Manhã de Oração 8h–10h | dentro do bloco 08:00–17:00 ✅ |
| Quarta · Culto de Oração 19h30 | 19:30–21:00 ✅ |
| **Sábado · Embaixadores e Mensageiras do Rei 9h–11h** | **Fechado** ❌ |
| Domingo · EBD 9h–11h30 | 09:00–11:30 ✅ |
| Domingo · Culto de Celebração 18h–20h | 18:00–20:00 ✅ |

**Sábado aparece como "Fechado"**, mas tem EMR das 9h às 11h. Quem procurar a
igreja num sábado é informado de que ela está fechada.

### O que o perfil não tem

- **Nenhuma publicação (Google Posts).** É o espaço gratuito onde cabe o musical
  de Natal, a EBD de férias, o congresso. Hoje está vazio.
- **Nenhuma descrição da igreja** no campo "Sobre".
- **Atributos: parcialmente preenchidos** — *corrigido em 09/12/2026, eu havia
  registrado "nenhum atributo" e estava errado.* Conferido na aba **Sobre** do Maps:
  a **acessibilidade está completa** (entrada, banheiro, assento e estacionamento
  acessíveis para cadeira de rodas). Falta só a parte de **comodidades**, onde hoje
  consta apenas "banheiro" — ar-condicionado, Wi-Fi e espaço infantil estão vazios.

### Titularidade: RESOLVIDA em 09/12/2026

**Dona do perfil: `contato@pibaguasclaras.org.br`** — conta do **Google Workspace da
igreja**, no domínio próprio `pibaguasclaras.org.br`. Confirmado pelo selo
**"Você gerencia este Perfil da Empresa"** e pelo painel de gestão completo
(Editar perfil · Avaliações · Fotos · Posts · Desempenho · Anunciar).

Em 08/12 eu havia descartado `agenciaakaza@gmail.com` e `pibactv@gmail.com`, nenhuma das
duas é dona. O perfil nunca esteve num gmail — está no Workspace do domínio.

> ✅ **RISCO FECHADO em 09/12/2026.**
> A assinatura do Workspace está cancelada (*"O administrador cancelou sua assinatura"*), e a lista
> **Pessoas e acesso** mostrava **uma única conta** — ponto único de falha: se ela fosse suspensa,
> o perfil ficaria órfão, com as 58 avaliações e o 1º lugar na busca local.
>
> **Feito:** `pibactv@gmail.com` foi convidada como **Proprietário**, o convite foi aceito, e a lista
> agora mostra duas contas — `contato@` como Proprietário principal e `pibactv@` como Proprietário.
> A titularidade não depende mais do Workspace.
>
> Observações do caminho, para quem repetir: `business.google.com/invitations` **dá 404**; o aceite
> chega por e-mail de `businessprofile-noreply@google.com` e leva a
> `myaccount.google.com/brandaccounts/.../accept`. Enquanto o convite estiver **PENDENTE**, não há
> proteção nenhuma — só vale depois do aceite.

### Link de avaliação — para o QR code

```
https://g.page/r/CZ2DQWdkIYYvEBM/review
```

Verificado por cálculo, não por leitura de tela: o código decodifica para
`09` + `9d8341676421862f` + `1013`, e `9d8341676421862f` é o CID do perfil
(`3424461281774633885`) em little-endian — o mesmo que eu havia derivado do Maps em 08/12.
O caractere após `Wdk` é **`I` maiúsculo**; as variantes com `l` e `1` não batem com o CID.

O próprio Google gera o **QR code** pronto em *Solicitar avaliações*.

## 7-B. Executado no perfil em 09/12/2026

Com acesso de proprietário, três edições foram enviadas. **Todas entraram em revisão do
Google** (a tela avisa ~10 min) — ficam como `PENDENTE` até serem aprovadas:

| # | Campo | Antes | Depois | Fonte do dado |
|---|---|---|---|---|
| 1 | **Sábado** | Fechado | **09:00–11:00** | `AGENTS.md:61` — Embaixadores e Mensageiras do Rei, 9h–11h |
| 2 | **Descrição** ("Sobre") | vazia | 638 de 750 caracteres | visão e missão no texto oficial do `AGENTS.md`, agenda fixa, fundação em 2007 (site) |
| 3 | **Site** | `http://www.pibaguasclaras.org.br/` | `https://www.pibaguasclaras.org.br/` | testado: o `http` só redireciona para o `https` |

Nenhum outro dia de horário foi tocado — conferido campo a campo antes de salvar.

### O que NÃO foi feito, e por quê

- **Horário de Natal.** O Google está pedindo (card "Prepare-se para: Natal"), mas a
  programação de 24 e 25/12 não está em lugar nenhum da base. `AGENTS.md` §2.7 proíbe
  inventar horário. **#CONFIRMAR com a secretaria** — e é urgente, o Natal é em duas semanas.
- **Atributos** (acessibilidade, estacionamento, cadeira de rodas, ar-condicionado). São fatos
  sobre o prédio que ninguém registrou. **#CONFIRMAR** — de preferência com quem conhece o templo.
- **Google Posts** e **fotos**: dependem, respectivamente, da programação de Natal e da sessão
  de fotos descrita em `briefing-fotos-google-v1.md`.

---

## 8. Endereço errado circulando em outro site

O diretório **batistaperto.com.br** lista a PIBAC com o endereço
**"Avenida Araucarias 305 Lj - 05/06/23-26"**, que não é a Rua Jerivá, 5.

O Google cruza endereço, nome e telefone entre sites para confiar na ficha. Dado
divergente em diretório enfraquece essa confiança. Vale pedir correção.

---

## 9. Páginas que só fazem peso

| Página | Situação |
|---|---|
| `/blank` | página vazia, criada por acidente — **apagar** |
| `/cópia-jovens-e-adolas` | cópia de outra página, com acento na URL — **apagar** |
| `/covid-19` | orientações de quarentena de 2020 — **arquivar** |
| `/culto-de-celebrao` | erro de digitação na URL (falta "çã") |
| `/vdeos-pastorais` | erro de digitação na URL (falta "í") |
| `/escala-de-servico`, `/guiasmi`, `/pesquisa-ministerios` | páginas internas que não deviam disputar busca — **noindex** |

> ⚠️ **Trocar uma URL que já está no Google exige redirecionamento 301.** Se
> apagar e recriar sem redirecionar, a página perde o histórico e vira erro 404
> para quem tem o link salvo. No Wix isso fica em *SEO → Redirecionamentos de
> URL*. Os dois slugs com erro de digitação (`celebrao`, `vdeos`) **não são
> urgentes** — só mexer junto com o redirecionamento.

Também vale notar: o **menu do site não lista** Coral Infantil, CRER, TADEL,
PGMs, Mãos Amigas nem Carona Solidária, mas ainda lista **"COVID-19: Ações como
Igreja"**. Página que não está no menu o Google trata como menos importante.

---

## 10. O que fazer, na ordem

### Esta semana — conserto, custa só tempo de digitação

1. ~~**`/nosso-pastor`**: trocar a descrição que nomeia o pastor anterior.~~ **FEITO 09/12.**
2. ~~**Home**: `<title>` de "em" para "de" Águas Claras; `og:site_name` para `PIBAC`.~~ **FEITO 09/12.**
3. **Sábado no perfil do Google**: abrir 9h–11h (EMR). *(5 min — depende do acesso)* **ainda pendente: o acesso ao Perfil da Empresa não foi resolvido.**
4. ~~**As 40 páginas sem título próprio**: aplicar o CSV.~~ **FEITO 09/12 — 44 páginas no ar, conferidas uma a uma no site.**
5. **noindex** aplicado em cinco: `/escala-de-servico`, `/guiasmi`,
   `/pesquisa-ministerios`, `/covid-19` e `/blank`. **Nenhuma página foi
   apagada** — noindex tira do Google e é reversível; apagar no Wix não é.
   Se quiser mesmo apagar `/blank`, é uma decisão sua.
   **`/cópia-jovens-e-adolas` saiu da lista de remoção**: não é cópia
   descartável, é a página viva dos Embaixadores e Mensageiras do Rei, com
   horário próprio e link no menu. Ganhou título e descrição; o slug com acento
   foi mantido porque a página está indexada e o Wix não oferece 301 aqui.
6. **`/galeria` continua sem descrição.** É página do app Álbuns de fotos e não
   aparece no painel de SEO (as 50 "Páginas principais" não a incluem).

### Este mês — o que move o ponteiro

6. **Resolver a titularidade do Perfil da Empresa.** Confirmado em 08/12 que nem a conta
   da agência nem a da igreja (`pibactv@gmail.com`) são donas — ver item 7. Perguntar à
   secretaria em qual e-mail o perfil foi criado é o primeiro passo. **Trava os itens 7 a 9.**
7. **Campanha de avaliações.** É a maior diferença contra a Filadélfia e a coisa
   mais barata de corrigir: 58 → 150 muda o bloco de locais. Um QR code no boletim
   e no mural levando direto ao link de avaliação resolve. *(sem gastar nada)*
8. **Descrição e atributos do perfil**, e **uma publicação por semana** — o
   material já existe pronto em `05_EXPORTS/`, é só reaproveitar.
9. **Corrigir o JSON-LD**: `Church`, `+55 61`, `openingHours`, `geo`.
10. **Pedir correção do endereço** no batistaperto.com.br.

### Verificar antes de prometer qualquer coisa

- A igreja tem **Google Search Console**? Não achei `google-site-verification` no
  HTML, mas o Wix verifica por outro caminho, então isso **não prova nada**.
  Sem o Search Console não há como medir o resultado de nada acima. Conferir dentro do
  painel do Wix, em *SEO & GEO*, assim que houver acesso.
- Qual telefone é o oficial (item 6).

---

## Fontes

- `sitemap.xml` + `pages-sitemap.xml` (50 páginas, `lastmod` 07/12/2026)
- `<title>`, `description`, `og:*` e `JSON-LD` de todas as 50 páginas
- `robots.txt`
- Busca do Google (`hl=pt-BR`, `gl=br`) para *igreja batista águas claras* e para
  o nome exato da igreja
- Perfil no Google Maps, incluindo a lista completa de horários
- Agenda oficial: `AGENTS.md` §1
