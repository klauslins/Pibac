# Placas de depoimento — gravação de 13/12/2026

Cartazes A4 **deitados** para as pessoas segurarem na frente da câmera,
na gravação dos depoimentos de fim de ano.

| Arquivo | Frase |
|---|---|
| `placa-gratidao-a4-deitada-v1.pdf` | Conte-nos o seu momento de gratidão deste ano. |
| `placa-obrigado-deus-a4-deitada-v1.pdf` | Conte-nos o seu momento de 'obrigado, Deus' deste ano. |

Cada um tem o `.png` ao lado, em 300 dpi, só para visualizar.

## Impressão

- **A4 deitado (297 × 210 mm), escala 100%** — no diálogo de impressão
  escolha "Tamanho real", **nunca** "Ajustar à página": ajustar encolhe a
  folha e cria margem branca extra.
- Papel comum serve. Se tiver papel um pouco mais encorpado (90 g ou mais),
  melhor: não transparece a mão de quem segura nem enruga no vídeo.
- Só tinta azul sobre branco — gasta pouco e não borra ao ser segurado.

## O que define o desenho

- Cor do texto: **#007CC2**, `cor.marca.primaria` do `00_BRAND/tokens/tokens.json`
- Fio acima da marca: **#AFD4E9**, `cor.marca.clara`
- Tipo: **Archivo Expanded Black**, `fonte.familia.display` + `fonte.peso.black`
- Entrelinha: **1.1**, `fonte.entrelinha.apertada`
- Corpo: calculado no render até encher a caixa de texto — está gravado no
  `font-size` de cada HTML. Mexeu na frase? Rode o render de novo em vez de
  chutar um número novo.

> **Pendência da marca:** o logo sai em `#009BDB` (é o que está exportado em
> `00_BRAND/logo/horizontal/svg/`), enquanto o texto é `#007CC2`. O próprio
> `tokens.json` registra que falta exportar do Illustrator a versão em
> `#007CC2`. Em peça pequena como esta não incomoda, mas a exportação continua
> pendente.

## Para refazer

```
python3 render-placa.py placa-gratidao-a4-deitada-v1.html
```

O script mede a linha mais larga, faz busca binária do maior corpo que cabe
sem quebrar linha, grava o `font-size` de volta no HTML e exporta PDF + PNG.
