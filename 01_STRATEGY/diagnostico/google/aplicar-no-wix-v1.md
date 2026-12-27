---
tipo: checklist
cliente: pibac
titulo: "Aplicar no Wix — ordem de execução"
usar_quando: já tiver o acesso ao Wix em mão e for mexer
status: ativo
atualizado: 2026-12-09
---

# Aplicar no Wix — ordem de execução

> **EXECUTADO em 09/12/2026.** O roteiro abaixo foi aplicado inteiro no painel do
> Wix e cada item foi conferido lendo o site no ar, não o painel. Resultado:
> **44 páginas** com título e descrição próprios (antes, 40 delas dividiam o
> mesmo título), **5 páginas internas fora do índice**, **nome do site** de
> `pibac` para `PIBAC` e **telefone** corrigido de `+61 30327987` (código da
> Austrália) para `+55 61 3032-7987`. O que foi publicado em cada URL está na
> coluna `status` do CSV. Sobrou um item: `/galeria` (ver fim deste arquivo).
>
> **Cinco erros meus foram corrigidos durante a execução**, todos descobertos
> lendo as páginas da própria igreja antes de publicar — estão anotados linha a
> linha na coluna `observacao` do CSV: `/juventude-farol`, `/maosamigas`, `/ct`,
> `/cópia-jovens-e-adolas` e as três "duplicatas" que não eram duplicatas
> (`/projetos`, `/mensal`, `/eventos`).

> Companheiro de [`diagnostico-google-v1.md`](diagnostico-google-v1.md).
> Os textos novos estão em [`titulos-descricoes-propostos-v1.csv`](titulos-descricoes-propostos-v1.csv).
> Caminhos conferidos na documentação do Wix (links no fim).

---

## Antes de abrir o editor: use o editor em massa, não página por página

Eu tinha estimado ~2 h de digitação. **Erra menos e demora menos pelo painel**, não
pelo editor:

> **Painel do site → SEO & GEO → Ferramentas e configurações → Configurações de SEO
> → (tipo de página) → aba "Editar por página"**

Essa aba lista as páginas do mesmo tipo e deixa trocar **title tag e meta
description sem abrir cada página**. É onde as 40 páginas devem ser feitas.

O caminho pelo editor (`Páginas e Menu → ⋯ ao lado da página → SEO básico`) serve
para uma página isolada — use só para as correções urgentes do passo 1.

**Limites que o próprio Wix adota:** title abaixo de 60 caracteres, description
entre 50 e 160. O CSV já respeita os dois.

---

## Passo 1 — As três urgências (15 minutos)

- [ ] **`/nosso-pastor`** — trocar a description que ainda nomeia o pastor anterior por:
      `Conheça o Pr. Moisés Ferreira, pastor presidente da Primeira Igreja Batista de Águas Claras.`
      *(é o texto que o Google publica hoje na busca pelo nome da igreja)*
- [ ] **Home** — title de `Primeira Igreja Batista em Águas Claras` para
      `Primeira Igreja Batista de Águas Claras — PIBAC`
- [ ] **Nome do site** — `og:site_name` está como `pibac` minúsculo. Fica em
      *Painel → Configurações → Informações comerciais → Nome da empresa*.
      Trocar para `PIBAC`.

> 💡 **Sobre o "em" → "de" da home: a evidência ficou mais forte em 09/12.**
> A igreja homônima de Salvador se chama, no Waze, *"Primeira Igreja Batista **Em**
> Águas Claras"*. Ou seja: o site da PIBAC usa nos títulos exatamente a forma que a
> outra igreja usa — **ajudando o Google a confundir as duas**. Somado ao CNPJ, ao
> Perfil da Empresa e ao rodapé do próprio site, que usam "de", a troca deixou de ser
> só padronização: é desambiguação. A decisão formal do nome continua sendo da
> liderança, mas não há evidência nenhuma do lado do "em".

## Passo 2 — As 40 páginas (pelo "Editar por página")

- [ ] Aplicar a coluna `title_novo` e `description_nova` do CSV nas 40 linhas
      marcadas `SUBSTITUIR`
- [ ] Publicar

> Prioridade dentro do passo 2, se for fatiar: **`/agenda-semanal`** primeiro
> (é o que as pessoas procuram), depois `/culto-de-celebrao`, `/participe`,
> `/contato`, `/conheca`. Essas cinco já mudam a cara do resultado.

## Passo 3 — Limpeza

- [ ] **Apagar** `/blank` e `/cópia-jovens-e-adolas`
- [ ] **Arquivar** `/covid-19` (e tirar do menu — ainda está lá)
- [ ] **Noindex** em `/escala-de-servico`, `/guiasmi`, `/pesquisa-ministerios`
      *(no SEO da página, em "Avançado" → permitir que buscadores indexem: desligar)*
- [ ] **Resolver as 4 dúvidas** marcadas `#CONFIRMAR` no CSV: `/mensal`,
      `/galeria`, `/eventos`, `/projetos` — parecem duplicatas, mas só alguém da
      igreja sabe

> ⚠️ **Não troque slug agora.** `/culto-de-celebrao` e `/vdeos-pastorais` têm erro
> de digitação na URL, mas já estão indexados. Trocar sem **redirecionamento 301**
> (*SEO & GEO → Redirecionamentos de URL*) perde o histórico e quebra link salvo.
> Deixe para uma rodada própria.

## Passo 4 — Dados estruturados da home

- [ ] Substituir o bloco `LocalBusiness` (com `+61`, código da Austrália) pelo
      arquivo [`jsonld-home-church-v1.json`](jsonld-home-church-v1.json) — tipo
      `Church`, telefone `+55`, horários e coordenadas incluídos

Caminho: *SEO & GEO → Ferramentas e configurações → Configurações de SEO →
(tipo de página) → Editar, ao lado de "Marcação de dados estruturados" →
**Converter em marcação personalizada***.

> ⚠️ **Duas pegadinhas antes de clicar:**
> 1. Converter em personalizada **desliga a marcação automática do Wix** para
>    aquela página. Vira manual para sempre — se o endereço mudar, ninguém atualiza
>    sozinho. É o preço de consertar o telefone; vale, mas é decisão sua.
> 2. **O telefone do arquivo é o WhatsApp (61) 99118-4691 — e isso já está
>    confirmado** (09/12/2026): bate no `AGENTS.md`, no Perfil da Empresa conferido
>    por dentro e no rodapé do site. O fixo 3032-7987 só existe na marcação quebrada,
>    junto com o `+61` da Austrália. **Pode aplicar.** Resta só perguntar se o fixo
>    ainda existe e deve entrar como número adicional.
>
> Antes de publicar, rode o teste: no mesmo painel tem **"Testar no Google"**.

---

## O que não depende do Wix — RESOLVIDO em 09/12/2026

Esta seção estava toda em aberto. Agora:

- [x] **Acesso ao perfil** — a dona é `contato@pibaguasclaras.org.br` (Workspace da
      igreja). Uma **segunda proprietária** foi adicionada (`pibactv@gmail.com`),
      porque a assinatura do Workspace está cancelada.
- [x] **Sábado 09:00–11:00** — aplicado e **já no ar no Maps**.
- [x] **Descrição no campo "Sobre"** — aplicada, 638/750 caracteres.
- [x] **Link de avaliação para o QR code:** `https://g.page/r/CZ2DQWdkIYYvEBM/review`
      *(o `I` é maiúsculo — verificado decodificando o código, que bate com o CID
      `3424461281774633885` em little-endian)*. O Google gera o QR pronto.
- [~] **Atributos** — a acessibilidade **já estava completa** (eu havia registrado
      "nenhum atributo" e estava errado). Faltam só comodidades: ar-condicionado,
      Wi-Fi, espaço infantil.
- [ ] **Publicações (Google Posts)** — seguem em zero. Dependem da programação de Natal.
- [ ] **Horário de Natal** — o Google está pedindo. **#CONFIRMAR com a secretaria.**

**Link do perfil, testado:** <https://maps.google.com/?cid=3424461281774633885>

---

## Não é divergência: é outra igreja, em Salvador

Eu tinha registrado isso como "dois perfis da PIBAC". **Estava errado.** Fui abrir
os dois e são igrejas diferentes, com o mesmo nome, em cidades diferentes —
porque **Águas Claras é bairro em Brasília/DF e também em Salvador/BA**.

| | `@pib.aguasclaras` | `@pibaguasclaras` |
|---|---|---|
| Nome | PIB de Águas Claras | PIB Águas Claras |
| Seguidores | 1.020 | 1.277 |
| Lema | "A serviço de Deus e do próximo!" | "Uma Igreja que Ama" |
| Pastor presidente | — | **Gerson São Miguel** |
| YouTube | — | **@pibacssa** (ssa = Salvador) |
| **Quem é** | **a nossa, Brasília/DF** | **a de Salvador/BA** |

Confirmação cruzada: na busca do Google por "igreja batista águas claras" o Waze
devolveu *"Primeira Igreja Batista Em Águas Claras — R. Benedito Jenkis, 364,
Águas Claras, **Salvador - BA**, (71) 3309-0074"*. É a mesma igreja de Salvador.

### Por que isso importa mais do que a minha versão errada importava

Não tem nada para "escolher" nem para arrumar internamente — o perfil da PIBAC é
o `@pib.aguasclaras` e ponto. **O problema é que o Google está misturando as duas
igrejas**, e exibiu o Instagram da de Salvador como se fosse o da nossa na busca
pelo nome exato.

Isso eleva a importância de dois itens que já estavam na lista, de "boa prática"
para "é o que separa a PIBAC da homônima":

- **O `sameAs` do JSON-LD** ([`jsonld-home-church-v1.json`](jsonld-home-church-v1.json))
  — ele amarra o site ao Instagram, Facebook e YouTube certos. É o sinal mais
  direto que o Google tem para não confundir. O arquivo já está com os da nossa
  (`pib.aguasclaras`, `pibaguasclarasdf`, `pibactv`) — **estava certo, mantenha**.
- **`addressRegion: DF` e as coordenadas** no mesmo arquivo — hoje a marcação
  antiga não tem `geo` nenhum, então nada no site diz ao Google *qual* Águas
  Claras é essa.

Nada a confirmar com a secretaria aqui. Era erro meu de leitura.

---

## Fontes dos caminhos

- [Adding SEO Title Tags and Meta Descriptions to Your Pages](https://support.wix.com/en/article/adding-seo-title-tags-and-meta-descriptions-to-your-pages)
- [Customizing Your Page's SEO Settings in the SEO Panel](https://support.wix.com/en/article/customizing-your-pages-seo-settings-in-the-seo-panel)
- [Adding Structured Data Markup to Your Site's Pages](https://support.wix.com/en/article/adding-structured-data-markup-to-your-sites-pages-2546962)
- [Creating Local Business Markup for Your Site's Homepage](https://support.wix.com/en/article/creating-local-business-markup-for-your-sites-homepage)
- [Adding Your Site's Business Information](https://support.wix.com/en/article/adding-your-sites-business-information)


---

## O que ficou de fora (09/12/2026)

- **`/galeria`** — única página que não consegui alcançar. Está no ar com título
  `FOTOS | PIBAC` e **sem meta descrição**. Não aparece no painel de SEO: a lista
  "Páginas principais" tem exatamente 50 itens e ela não está entre eles, nem em
  "Galerias Pro" (que configura os itens da galeria, não a página). É página do
  app **Álbuns de fotos** — a descrição dela provavelmente se edita dentro do
  app, no editor do site.
- **Nenhuma página foi apagada.** Onde o plano dizia "apagar", apliquei
  **noindex**: tira do Google, é reversível, e apagar no Wix não é. Se a igreja
  quiser mesmo apagar `/blank`, é decisão dela.
- **Blog** — o site tem posts, categorias, tags e páginas de arquivo, cada um com
  seu próprio tipo de página no painel de SEO. Nada disso foi tocado; é uma
  frente separada.
- **Perfil da Empresa no Google** — continua sem acesso resolvido. As quatro
  perguntas para a secretaria seguem abertas em
  [`aprovacoes-perfil-google-v1.md`](aprovacoes-perfil-google-v1.md).
- **E-mail do negócio no Wix** está como `ul2214@gmail.com`, um gmail pessoal, e
  não `contato@pibaguasclaras.org.br` (que é o publicado no site). Não mexi: esse
  campo pode estar ligado a notificações e cobrança. Vale confirmar com quem
  administra a conta.
