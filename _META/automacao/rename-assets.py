#!/usr/bin/env python3
"""
rename-assets.py
Akza — Pipeline de Comunicação v1.0

Renomeia arquivos em lote seguindo a convenção:
  [type]-[slug]-[variant]-v[N].[ext]

Remove acentos, espaços e caracteres especiais, e garante o sufixo de
versão. O alvo é um nome que o validar-projeto.py aceite sem reclamar:
rodar este script e depois o validador não deve deixar erro de
nomenclatura nem aviso de versão para os arquivos tocados.

O que ele NÃO resolve sozinho: nome que contém "final", "aprovado" ou
"novo" (regra 2.6). Apagar essas palavras automaticamente erraria —
"copy-obra-novo-templo" tem "novo" porque a obra se chama novo templo.
Esses arquivos são listados no fim, para alguém decidir.

Uso:
    # Ver o que seria renomeado (sem alterar nada):
    python3 _META/automacao/rename-assets.py --dry-run 06_MEDIA/fotos/originais/

    # Renomear de fato:
    python3 _META/automacao/rename-assets.py 04_PRODUCTION/lancamento-conteudo-ago-2026/fontes/

    # Renomear recursivamente:
    python3 _META/automacao/rename-assets.py --recursive 05_EXPORTS/

Dependências: nenhuma (apenas stdlib Python 3.8+)
"""

import os
import sys
import re
import argparse
import unicodedata
from pathlib import Path

# ─── Configuração ────────────────────────────────────────────────────────────

KNOWN_EXTENSIONS = {
    ".ai", ".psd", ".indd", ".fig",
    ".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg",
    ".mp4", ".mov", ".webm",
    ".mp3", ".wav", ".m4a", ".aac",
    ".pdf", ".tif", ".tiff", ".eps",
    ".docx", ".doc", ".md",
    ".ttf", ".otf", ".woff", ".woff2",
}

IGNORE_PATTERNS = ["._*", ".DS_Store", "*.tmp", "README.md", "AGENTS.md"]

# O validar-projeto.py exige este formato de versão (linha 225 de lá).
RE_VERSAO = re.compile(r"-v\d+$")

# O validador acusa estas como erro, mas trocá-las é decisão humana.
PALAVRAS_AMBIGUAS = ("final", "aprovado", "novo")


# ─── Helpers ──────────────────────────────────────────────────────────────────

def remove_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def slugify(text: str) -> str:
    """Converte qualquer string em slug válido para nome de arquivo.

    Todo caractere que não seja letra ou número vira hífen — inclusive
    parênteses, colchetes e vírgulas.

    Trocar por hífen em vez de apagar é o que evita colar palavras:
        "-HORIZONTAL (BRANCO)"  →  "horizontal-branco"   ✅
                                →  "horizontalbranco"    ❌ (bug antigo)
    """
    text = remove_accents(text).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return re.sub(r"-+", "-", text).strip("-")


def needs_rename(name: str) -> bool:
    """Retorna True se o nome do arquivo precisa ser normalizado."""
    return name != slugify(name.rsplit(".", 1)[0]) + ("." + name.rsplit(".", 1)[1] if "." in name else "")


def should_ignore(filename: str) -> bool:
    import fnmatch
    for pattern in IGNORE_PATTERNS:
        if fnmatch.fnmatch(filename, pattern):
            return True
    return False


def aplicar_versao(stem: str) -> str:
    """Garante o -vN que o validador cobra, sem mexer em quem já tem."""
    return stem if RE_VERSAO.search(stem) else f"{stem}-v1"


def proximo_livre(dst: Path) -> Path:
    """Em colisão real, sobe a versão em vez de pendurar um "-1".

    O "-1" antigo gerava nome que o validador acusava na sequência.
    """
    stem, ext = dst.stem, dst.suffix
    m = RE_VERSAO.search(stem)
    base = stem[: m.start()] if m else stem
    n = int(m.group()[2:]) if m else 1
    while dst.exists():
        n += 1
        dst = dst.parent / f"{base}-v{n}{ext}"
    return dst


def safe_rename(src: Path, dst: Path, dry_run: bool) -> bool:
    """Renomeia com segurança, evitando colisões.

    Em disco que não distingue maiúscula (exFAT, APFS padrão do macOS),
    trocar só a caixa faz dst.exists() apontar para o PRÓPRIO src. A
    versão antiga comparava os caminhos como texto, não via que era o
    mesmo arquivo e inventava colisão: IMG-x.jpg virava img-x-1.jpg.
    Por isso aqui se pergunta ao sistema (samefile), e a troca de caixa
    passa por um nome intermediário, que é como o rename funciona nesses
    discos.
    """
    mesmo_arquivo = dst.exists() and os.path.samefile(src, dst)

    if dst.exists() and not mesmo_arquivo:
        dst = proximo_livre(dst)

    if dry_run:
        print(f"  [DRY-RUN] {src.name!r}\n           → {dst.name!r}")
        return True

    try:
        if mesmo_arquivo:
            tmp = src.parent / f".tmp-rename-{os.getpid()}-{src.name}"
            src.rename(tmp)
            tmp.rename(dst)
        else:
            src.rename(dst)
        print(f"  ✅ {src.name!r} → {dst.name!r}")
        return True
    except Exception as e:
        print(f"  ❌ Erro ao renomear {src.name!r}: {e}", file=sys.stderr)
        return False


# ─── Main ─────────────────────────────────────────────────────────────────────

def process_directory(directory: Path, recursive: bool, dry_run: bool,
                      com_versao: bool = True) -> tuple:
    renamed = 0
    skipped = 0
    errors = 0
    ambiguos = []

    pattern = "**/*" if recursive else "*"
    files = [f for f in directory.glob(pattern) if f.is_file()]

    for filepath in sorted(files):
        if should_ignore(filepath.name):
            continue
        if filepath.suffix.lower() not in KNOWN_EXTENSIONS:
            continue

        stem = filepath.stem
        ext = filepath.suffix.lower()
        new_stem = slugify(stem)
        if com_versao:
            new_stem = aplicar_versao(new_stem)
        new_name = f"{new_stem}{ext}"

        # "final", "aprovado", "novo": o validador acusa, mas quem decide
        # o nome certo é uma pessoa — aqui só se anota.
        if any(w in new_stem for w in PALAVRAS_AMBIGUAS):
            ambiguos.append(new_name)

        if new_name == filepath.name:
            skipped += 1
            continue

        new_path = filepath.parent / new_name
        ok = safe_rename(filepath, new_path, dry_run)
        if ok:
            renamed += 1
        else:
            errors += 1

    return renamed, skipped, errors, ambiguos


def main():
    parser = argparse.ArgumentParser(
        description="Renomeia arquivos para o padrão de nomenclatura Akza"
    )
    parser.add_argument("directory", help="Diretório a processar")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra o que seria renomeado sem fazer alterações")
    parser.add_argument("--recursive", action="store_true",
                        help="Processa subdiretórios recursivamente")
    parser.add_argument("--sem-versao", action="store_true",
                        help="Não acrescenta -v1 (o validador vai avisar)")
    args = parser.parse_args()

    directory = Path(args.directory)
    if not directory.exists():
        print(f"❌ Diretório não encontrado: {directory}", file=sys.stderr)
        sys.exit(1)

    mode = "DRY RUN" if args.dry_run else "RENOMEANDO"
    print(f"\n🔄 {mode} — {directory}")
    print(f"   Recursivo: {'sim' if args.recursive else 'não'}\n")

    renamed, skipped, errors, ambiguos = process_directory(
        directory, args.recursive, args.dry_run, com_versao=not args.sem_versao
    )

    print(f"\n📊 Resultado:")
    print(f"   ✅ Renomeados: {renamed}")
    print(f"   ⏭️  Já corretos: {skipped}")
    print(f"   ❌ Erros: {errors}")

    if ambiguos:
        print(f"\n   ⚠️  {len(ambiguos)} com 'final', 'aprovado' ou 'novo' no nome.")
        print("      O validador acusa pela regra 2.6, e a troca é sua: a palavra")
        print("      pode fazer parte do assunto ('novo templo'). Renomeie à mão.")
        for n in ambiguos[:10]:
            print(f"      • {n}")
        if len(ambiguos) > 10:
            print(f"      ... e mais {len(ambiguos) - 10}")

    if args.dry_run:
        print("\n   ⚠️  DRY RUN — nenhum arquivo foi alterado.")
        print("      Execute sem --dry-run para aplicar as alterações.")


if __name__ == "__main__":
    main()
