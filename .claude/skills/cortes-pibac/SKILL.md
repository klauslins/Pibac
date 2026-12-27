---
name: cortes-pibac
description: Corta a pregação do culto no YouTube da PIBAC em posts de Instagram. Use toda semana, ou quando pedirem corte, reels, clipe de pregação ou "o culto de domingo".
---

# Cortes da pregação

Três cortes de 30 a 90 segundos por semana, a partir do Culto de Celebração.
A ferramenta está em `/Users/klaus/OpenMontage/projects/pibac-cortes/`.

```bash
cd /Users/klaus/OpenMontage
P=".venv/bin/python projects/pibac-cortes/cortes.py"
```

## 1. Achar o culto

```bash
$P descobrir --so-celebracao
```

Os cultos vivem em `/streams` do canal **PIBAC TV**, não em `/videos` — a aba
de vídeos parece parada e engana. O Culto de Celebração é o de domingo à noite
e dura ~2h10.

## 2. Transcrever e ler

```bash
$P transcrever <video_id>
```

Gera `leitura.md` em blocos de 45s com marca de tempo. **Leia de verdade.** A
pregação costuma começar depois da metade do culto; o começo é louvor e avisos.

## 3. Achar a pregação

```bash
$P capitulos <video_id>
```

O culto tem ~2h14 e a pregação é parte dele. Isso desenha o mapa do culto por
minuto, acha o maior bloco de fala entre os louvores e aponta as pistas de
abertura da mensagem. Use o `--de` que ele sugere no passo seguinte.

É palpite, não veredito: o bloco começa onde o louvor acaba, e entre isso e a
pregação cabem leitura e oração.

## 4. Reduzir o campo

```bash
$P sugerir <video_id> --de 69:00 --quantos 10
```

Separa as janelas que começam e terminam em frase fechada dentro de 30–90s e
descarta o que não é fala corrida. Escreve `candidatos.md`.

Os números (`muletas`, `vocab`) são sinais crus, **não nota de qualidade** —
não existe nota aqui de propósito. Eles dizem o que vale ler.

## 5. Escolher os trechos

Esta é a parte que exige julgamento, e é por isso que não é automática.

Um bom corte:

- **Se entende sozinho.** Quem nunca ouviu o sermão tem que entender. Se o
  trecho depende de algo dito dez minutos antes, não serve.
- **Começa numa afirmação, não numa conjunção.** "O Brasil não será alcançado
  porque..." serve. "E aí, irmãos, como eu dizia..." não.
- **Termina num pensamento fechado.** Nunca corte no meio da frase.
- **Tem uma ideia só.** Dois pontos num corte de 60s não cabem.

Descarte: digressão (o pregador comentando futebol), aviso de agenda, piada
interna, qualquer coisa que envelheça na semana seguinte.

Confira o tempo exato no `transcricao.json` antes de cortar — a `leitura.md` é
agrupada em blocos, e o começo da frase pode estar alguns segundos antes do
carimbo do bloco.

## 6. Escrever a chamada

O texto grande do topo do post. Quem rola o feed lê isso com o vídeo ainda
parado — é ele que decide se a pessoa assiste.

Tire das palavras do próprio pregador, não invente slogan. Curto: três a cinco
palavras, que é o que cabe em duas linhas no tamanho grande.

## 7. Cortar

```bash
$P recortar <video_id> --de 76:27 --ate 77:35 \
   --nome deus-ja-iniciou --chamada "Deus já está fazendo"
```

`--de/--ate` aceitam `MM:SS` ou `H:MM:SS`. O nome é slug, vira o nome do
arquivo. Se a ferramenta reclamar de janela fora de 30–90s, o trecho
provavelmente está mal escolhido, não o limite errado.

## 7b. Quando o culto inteiro não deve virar corte

Antes de escolher trecho, veja de quem é a mensagem e sobre quem ela fala.
Há cultos que não rendem corte nenhum, e isso não é falha da ferramenta.

**Pregador convidado de outro ministério.** O consentimento para publicar não é
da PIBAC — é dele e da organização dele.

**Mensagem sobre pessoas em situação vulnerável.** Dependência química, situação
de rua, doença, acolhimento. A §2.9 do `AGENTS.md` proíbe expor situação de
saúde em peça pública, e testemunho só vai ao ar com consentimento explícito e
registrado. Se as pessoas de quem se fala não são membros da PIBAC, ninguém
dentro da igreja pode consentir por elas.

**Pessoas citadas pelo nome.** Mesmo primeiro nome, mesmo dito do púlpito.

Caso real — 18/10/2026: mensagem do Pastor Aurélio sobre a Cristolândia, com
um coral de pessoas em recuperação presente e dois nomes citados. O pipeline
rodou inteiro e produziu candidatos; nenhum podia ser publicado. O caminho ali
seria uma peça sobre o ministério, com texto, sem rosto e sem nome.

## 8. O portão da §2.8 — obrigatório

```bash
$P revisar <pasta>
```

Monta uma folha de contato. **Olhe quadro a quadro:** há criança ou adolescente
reconhecível? Não há autorização de imagem arquivada em
`01_STRATEGY/_fontes/autorizacoes-de-imagem/`, então qualquer menor em quadro
impede o corte. Se houver, escolha outro trecho — reenquadrar raramente
resolve, porque a plateia aparece em plano aberto.

Só depois disso edite `corte.json` e marque `aprovado_para_publicar: true`.

A ferramenta nunca marca isso sozinha, e não deve passar a marcar.

## 9. Conferir a legenda

O relatório lista `legendas_suspeitas` — cartelas que parecem referência
bíblica estragada pelo reconhecimento de fala. O Whisper já transformou
"1 Tessalonicenses 5:23" em "Primeira testemunha de Ciência 5, 23".

A §2.10 do `AGENTS.md` vale aqui: a versão da igreja é a **RA (Almeida Revista
e Atualizada)**. Referência errada num post é erro que fica. Quando achar um
caso novo, adicione ao dicionário `CORRECOES` em `cortes.py` — assim ele não
volta na semana seguinte.

## 10. Escrever a legenda do post

```bash
$P legenda <pasta>
```

Monta `legenda-post.md` com a fala do corte, o esqueleto da skill
`comunicacao-pibac` (ABERTURA → CORPO → FECHO) e os blocos fixos.

Escreva o CORPO: duas a três linhas que desenvolvem a ideia, sem repetir a
abertura e sem frase de aquecimento. Para o FECHO, prefira uma frase do
próprio pregador a uma criada por você — ela já é o ponto alto do corte.

**Não cite versículo que o pregador não citou.** Se ele remete a um texto lido
antes sem nomear, a legenda também não nomeia. E toda referência que a
ferramenta levantar precisa ser conferida na RA antes de publicar.

## 11. Entregar

Copie o aprovado para o repositório:

```
05_EXPORTS/pregacao/social/instagram/corte-<nome>-<AAAA-MM-DD>-v1.mp4
```

E rode `_META/automacao/validar-projeto.py`.
