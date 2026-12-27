---
tipo: guia-de-pasta
cliente: pibac
titulo: 06_MEDIA
usar_quando: precisar saber o que vai, e o que nao vai, em 06_MEDIA/
status: ativo
atualizado: 2026-09-10
---

# 06_MEDIA — Banco de mídia


## O acervo — como está organizado

`fotos/tratadas/` guarda uma pasta por sessão, nomeada **`aaaa-mm-dd-evento`**.
`fotos/originais/` é reservada ao RAW da câmera e hoje está vazia:

```
2026-09-13-culto-celebracao/
2026-08-22-casa-viver/
2026-08-09-ebd/
```

A data é a de **captura**, lida do EXIF (`DateTimeOriginal`) — não a do arquivo.
As duas divergem: o cartão costuma ser descarregado de madrugada, às vezes no dia
seguinte. Ordenar por data de captura é o que faz a pasta responder "que domingo
foi esse" sem ninguém abrir nada.

Os nomes dos arquivos são os da câmera (`AKZ09228.jpg`) e ficam como estão: já
são minúsculos, sem acento, e preservam a sequência da captação.

> [!IMPORTANT]
> **Este acervo está fora do Git.** `06_MEDIA/` inteiro é arquivo de SSD: foto
> e vídeo, bruto e editado. O Git guarda o **catálogo** (`acervo.md`) e as
> **peças prontas** (`05_EXPORTS/`).
>
> A regra antiga versionava `videos/editados/` via LFS, e funcionava enquanto
> "editado" era um Reels de 13 MB por semana. Em 19/10/2026 uma só sessão de
> edição produziu 562 MB — mais da metade da cota gratuita de LFS do GitHub,
> em material que é export de trabalho, não peça publicada. A regra passou a
> ser a mesma para foto e vídeo.
> São 19 GB e o repositório é público — foto de culto tem rosto de gente, e
> criança só aparece com autorização (`AGENTS.md` §2.8). O acervo vive no SSD.

`_a-triar/` é quarentena: export de Photoshop, projeto de After Effects e PNG com
nome sem significado que estavam misturados às fotos. Nada foi apagado — está
tudo lá esperando triagem, com a origem registrada em `migracao-2026-09-17.csv`.

> **Matéria-prima audiovisual.** Foto, vídeo e áudio do cliente — o que foi
> captado e já está tratado.

> [!WARNING]
> **Parte desta pasta não sobe para o GitHub.** Material bruto de câmera são
> dezenas de GB e nunca é usado diretamente. Ele existe no SSD e no backup, mas
> o Git ignora. O que versionamos é o resultado tratado.

## O que está no Git e o que não está

| Subpasta | No Git? |
|---|---|
| `fotos/tratadas/` | ✅ sim |
| `fotos/tratadas/` | 🚫 não — acervo editado, fica no SSD |
| `fotos/originais/` | 🚫 não — RAW de câmera, fica no SSD |
| `videos/editados/` | 🚫 não — acervo editado, fica no SSD |
| `videos/motion/` | ✅ sim |
| `videos/brutos/` | 🚫 não — bruto de câmera, fica no SSD |
| `audio/narracoes/` | ✅ sim *(exceto `.wav` e `.aif`)* |
| `audio/trilhas/` | ✅ sim *(exceto `.wav` e `.aif`)* |

Áudio sobe comprimido (`.mp3`, `.m4a`). O `.wav` da sessão de gravação fica fora.

## O que NÃO vai aqui

| Isso | Vai em |
|---|---|
| Foto já aplicada em peça | `04_PRODUCTION/` ou `05_EXPORTS/` |
| Mockup de marca | `00_BRAND/mockups/` |
| Vídeo exportado para publicar | `05_EXPORTS/` |

A diferença: **06 é acervo, 05 é entrega.** A mesma foto pode viver nos dois —
tratada aqui, aplicada lá.

## Como nomear

Foto de captação leva a data do dia:

```
fotos/tratadas/foto-evento-nome-2026-09-22-v1.jpg
videos/editados/reels-porta-voz-apresentacao-v1.mp4
audio/narracoes/narracao-institucional-v1.mp3
```

## Direito de uso

> [!IMPORTANT]
> Foto de banco de imagem, trilha e fonte de terceiro têm licença. Antes de usar,
> confirme o direito e registre a origem. Verificação é humana — não delegue à IA.

📖 [`_META/NOMENCLATURA.md`](../_META/NOMENCLATURA.md)
