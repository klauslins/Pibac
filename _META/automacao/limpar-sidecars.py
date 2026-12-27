#!/usr/bin/env python3
"""
limpar-sidecars.py
Akza — Pipeline de Comunicação v1.0

Manda os arquivos ._* (sidecars do macOS) para a Lixeira.

O macOS cria um "._nome" ao lado de cada arquivo tocado em disco exFAT,
que é o caso do SSD Jessé_Lima. Eles não são do projeto, voltam sozinhos
a cada edição, e atrapalham em dois lugares:

  - o validador os acusa como lixo (centenas de avisos de uma vez);
  - o After Effects tenta importá-los e falha.

O Git já os ignora (ver a última seção do .gitignore, onde a regra "._*"
precisa se repetir para não perder das negações de fontes/). Esta limpeza
é do disco, e é periódica: limpar não resolve de vez, eles voltam.

Uso:
    python3 _META/automacao/limpar-sidecars.py
    python3 _META/automacao/limpar-sidecars.py --dry-run   # só lista
    python3 _META/automacao/limpar-sidecars.py /outro/caminho

NUNCA usa rm. Manda para a Lixeira pelo Finder, de onde dá para
restaurar — o SSD não tem backup. Esvaziar a Lixeira é decisão humana,
e este script não esvazia.

Dependências: nenhuma (stdlib + osascript do macOS)
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Lotes porque o AppleScript tem limite de tamanho de evento.
LOTE = 120


def achar_sidecars(raiz: Path):
    """Todos os ._* do projeto, menos os de dentro de .git/.

    O macOS cria sidecar até em .git/._index. São lixo como os outros,
    mas .git é o histórico: não se mexe nele por conveniência.
    """
    return sorted(
        p for p in raiz.rglob('._*')
        if p.is_file() and '.git' not in p.relative_to(raiz).parts
    )


def para_lixeira(caminhos):
    """Devolve (ok, mensagem_de_erro). Usa o Finder, nunca rm."""
    itens = ', '.join(
        'POSIX file "%s"' % str(c).replace('\\', '\\\\').replace('"', '\\"')
        for c in caminhos
    )
    r = subprocess.run(
        ['osascript', '-e', 'tell application "Finder" to delete {%s}' % itens],
        capture_output=True, text=True,
    )
    return r.returncode == 0, r.stderr.strip()


def main():
    ap = argparse.ArgumentParser(description='Manda os ._* para a Lixeira.')
    ap.add_argument('raiz', nargs='?', default=None,
                    help='pasta a limpar (padrão: a raiz do projeto)')
    ap.add_argument('--dry-run', action='store_true',
                    help='só mostra o que seria mandado, sem mexer em nada')
    args = ap.parse_args()

    # O script mora em _META/automacao/, então a raiz do projeto é dois acima.
    raiz = Path(args.raiz).resolve() if args.raiz else Path(__file__).resolve().parents[2]
    if not raiz.is_dir():
        print(f'❌ não é uma pasta: {raiz}')
        return 1

    print(f'📂 Projeto: {raiz}')
    print('🔍 Procurando sidecars ._* ...')
    alvos = achar_sidecars(raiz)

    if not alvos:
        print('✅ Nenhum sidecar. Nada a fazer.')
        return 0

    peso = sum(p.stat().st_size for p in alvos)
    print(f'   🔎 {len(alvos)} sidecars, {peso / 1048576:.1f} MB')

    if args.dry_run:
        for p in alvos[:20]:
            print(f'   • {p.relative_to(raiz)}')
        if len(alvos) > 20:
            print(f'   ... e mais {len(alvos) - 20}')
        print('\n(--dry-run: nada foi movido)')
        return 0

    falhou = 0
    for i in range(0, len(alvos), LOTE):
        lote = alvos[i:i + LOTE]
        ok, err = para_lixeira(lote)
        if not ok:
            falhou += len(lote)
            print(f'   ⚠️  lote {i // LOTE + 1} falhou: {err[:200]}')
        print(f'   {min(i + LOTE, len(alvos))}/{len(alvos)}', flush=True)

    restam = len(achar_sidecars(raiz))
    print()
    if falhou:
        print(f'⚠️  {falhou} não foram movidos.')
    print(f'✅ Lixeira: {len(alvos) - falhou} arquivos. Ainda no projeto: {restam}')
    print('   Estão na Lixeira e dão para restaurar. Esvaziar é decisão sua.')
    return 1 if falhou else 0


if __name__ == '__main__':
    sys.exit(main())
