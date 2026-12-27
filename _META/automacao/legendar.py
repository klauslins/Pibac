#!/usr/bin/env python3
"""Transcreve um vídeo e escreve um SRT já no padrão de legenda da PIBAC.

O ganho não é transcrever — é entregar o SRT com as quebras certas. Legenda
boa não é texto corrido fatiado: ela quebra em unidade de sentido, cabe em
duas linhas e fica tempo suficiente na tela para ser lida. O Premiere importa
este SRT e só falta aplicar o estilo.

As regras estão em 04_PRODUCTION/19-anos-2026/linha-de-legenda.md.

Uso:
    legendar.py video.mp4 [saida.srt] [--modelo medium]

Precisa do faster-whisper, que está em /Users/klaus/OpenMontage/.venv:
    /Users/klaus/OpenMontage/.venv/bin/python3 legendar.py video.mp4
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

LINHA = 40        # caracteres por linha
LINHAS = 1        # legenda de uma linha só, minimalista
CPS = 17.0        # caracteres por segundo — ritmo de leitura adulto
MIN_S = 1.2
MAX_S = 6.0

# O Whisper erra nome bíblico e vocabulário de igreja com frequência, porque
# são raros no treino. Corrigir aqui é mais barato que corrigir na timeline.
CORRECOES = {
    r"\bprimeira testemunha de ci[êe]ncia\b": "1 Tessalonicenses",
    r"\bjosu[ée] tr[êe]s cinco\b": "Josué 3:5",
    r"\bsantificai[- ]?v[óo]s\b": "Santificai-vos",
    r"\bpibaque?\b": "PIBAC",
    r"\bbatizandos?\b": lambda m: m.group(0),
}

# Palavra que não deve terminar uma linha: ela pede o que vem depois, e
# quebrar ali faz o olho parar no lugar errado. Pronome sujeito entra aqui
# porque separá-lo do verbo ("que eu / entendi") é a quebra que mais
# atrapalha a leitura.
PRESAS = {
    "o","a","os","as","um","uma","uns","umas","de","do","da","dos","das",
    "em","no","na","nos","nas","por","pelo","pela","para","pra","com","sem",
    "e","ou","mas","que","se","ao","aos","à","às","meu","minha","seu","sua",
    "este","esta","esse","essa","aquele","aquela","não","é",
    "eu","tu","ele","ela","nos","vos","eles","elas","voce","voces",
    # clíticos: grudam no verbo que vem depois ("sem nunca me / cobrar nada")
    "me","te","lhe","lhes","mim","ti",
}

# Palavra que é bom ter no COMEÇO de uma linha: ela abre oração, então a
# quebra ali cai numa junta natural da frase. Sem isto o critério só
# equilibra o comprimento das linhas, e comprimento igual não é leitura boa.
ABREM = {
    "que","porque","mas","quando","se","para","pra","por","e","entao",
    "ai","dai","como","onde","ate","desde","embora","pois","antes","depois",
}


def _sem_acento(s: str) -> str:
    n = unicodedata.normalize("NFKD", s)
    return "".join(c for c in n if not unicodedata.combining(c))


# Os dois conjuntos são comparados contra palavra já sem acento, então eles
# também precisam estar sem acento — senão "não", "é" e "às" nunca casam e a
# regra silenciosamente não vale para as palavras mais comuns da língua.
PRESAS = {_sem_acento(w) for w in PRESAS}
ABREM = {_sem_acento(w) for w in ABREM}


def _corrigir(t: str) -> str:
    for padrao, troca in CORRECOES.items():
        t = re.sub(padrao, troca, t, flags=re.IGNORECASE)
    return t


def _quebrar(texto: str) -> str:
    """Divide em até duas linhas equilibradas, sem deixar palavra presa no fim."""
    if len(texto) <= LINHA:
        return texto
    palavras = texto.split()
    melhor, nota_melhor = None, None
    for i in range(1, len(palavras)):
        a, b = " ".join(palavras[:i]), " ".join(palavras[i:])
        if len(a) > LINHA or len(b) > LINHA:
            continue
        # menor nota ganha: equilíbrio, menos os bônus de junta natural
        nota = abs(len(a) - len(b))
        if _sem_acento(palavras[i - 1].lower().strip(".,;:!?")) in PRESAS:
            nota += 40
        if _sem_acento(palavras[i].lower().strip(".,;:!?")) in ABREM:
            nota -= 25
        if palavras[i - 1].endswith((",", ".", ";", ":", "?", "!")):
            nota -= 12
        if nota_melhor is None or nota < nota_melhor:
            melhor, nota_melhor = (a, b), nota
    if melhor is None:            # não cabe em duas linhas: corta no limite
        return texto
    return melhor[0] + "\n" + melhor[1]


def _nota_corte(palavras, i: int, k: int, cabe_ate: int) -> float:
    """Quão boa é a junta entre palavras[k-1] e palavras[k]. Menor é melhor.

    Numa legenda de uma linha só, o fim da cartela é a única quebra que
    existe — então ele carrega sozinho o peso que, em duas linhas, a quebra
    interna dividia. Cortar entre sujeito e verbo aqui é pior do que lá.

    O desperdício é contado em CARACTERES, não em palavras: contado em
    palavras ele ficava barato demais, e o bônus de início de oração puxava
    a cartela para três palavras ("Minha mãe orou") só porque a próxima
    começava com "por".
    """
    ant = palavras[k - 1].word.strip()
    prox = palavras[k].word.strip()
    corrido = lambda a, b: len(" ".join(x.word.strip() for x in palavras[a:b]))
    nota = float(corrido(i, cabe_ate) - corrido(i, k))
    if ant.endswith((".", "?", "!")):
        nota -= 100
    elif ant.endswith((",", ";", ":")):
        nota -= 30
    if _sem_acento(ant.lower().strip(".,;:!?")) in PRESAS:
        nota += 40
    if _sem_acento(prox.lower().strip(".,;:!?")) in ABREM:
        nota -= 25
    return nota


def _agrupar(palavras) -> list[tuple[float, float, str]]:
    """Fatia a fala em cartelas de uma linha, cortando em junta de sentido."""
    limite = LINHA * LINHAS
    cartelas: list[tuple[float, float, str]] = []
    i, n = 0, len(palavras)

    while i < n:
        # até onde cabe, por caractere e por duração
        j, texto = i, ""
        while j < n:
            prov = (texto + " " + palavras[j].word.strip()).strip()
            if j > i and (len(prov) > limite
                          or palavras[j].end - palavras[i].start > MAX_S):
                break
            texto, j = prov, j + 1
            if palavras[j - 1].word.strip().endswith((".", "?", "!")):
                break

        # dentro do que cabe, escolhe a melhor junta — nunca cartela de 1 palavra
        corte = j
        if j < n:
            candidatos = range(max(i + 1, j - 5), j + 1)
            corte = min(candidatos, key=lambda k: _nota_corte(palavras, i, k, j))

        bloco = palavras[i:corte]
        t = re.sub(r"\s+", " ", _corrigir(" ".join(p.word.strip() for p in bloco)))
        if t.strip():
            cartelas.append((bloco[0].start, bloco[-1].end, t.strip()))
        i = corte

    return cartelas


def _tc(seg: float) -> str:
    ms = int(round(seg * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Vídeo → SRT no padrão PIBAC.")
    ap.add_argument("entrada")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--modelo", default="medium")
    a = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper não encontrado. Rode com "
                 "/Users/klaus/OpenMontage/.venv/bin/python3")

    entrada = Path(a.entrada)
    saida = Path(a.saida) if a.saida else entrada.with_suffix(".srt")

    print(f"  transcrevendo {entrada.name} (modelo {a.modelo})…", flush=True)
    modelo = WhisperModel(a.modelo, device="cpu", compute_type="int8")
    segmentos, _ = modelo.transcribe(
        str(entrada), language="pt", word_timestamps=True, vad_filter=True)

    palavras = [p for s in segmentos for p in (s.words or [])]
    if not palavras:
        sys.exit("  nenhuma fala reconhecida.")

    linhas, n = [], 0
    for ini, fim, texto in _agrupar(palavras):
        dur = max(MIN_S, min(MAX_S, max(fim - ini, len(texto) / CPS)))
        n += 1
        linhas.append(f"{n}\n{_tc(ini)} --> {_tc(ini + dur)}\n{_quebrar(texto)}\n")

    saida.write_text("\n".join(linhas), encoding="utf-8")
    print(f"\n  ✓ {saida}  ({n} cartelas)\n")
    print("  Confira os nomes próprios e as referências bíblicas antes de usar —")
    print("  a §2.10 vale também para legenda.\n")


if __name__ == "__main__":
    main()
