# -*- coding: utf-8 -*-
"""Резервное копирование хранилища LLM_Wiki_ASE в zip-архив.

Пример:
    python scripts/backup.py
    python scripts/backup.py --dest D:\Backups --keep 30
"""

import argparse
import os
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
SKIP_SUFFIXES = {".zip", ".pyc"}


def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".git")
        )
        for name in sorted(filenames):
            if Path(name).suffix.lower() in SKIP_SUFFIXES:
                continue
            yield Path(dirpath) / name


def main() -> int:
    parser = argparse.ArgumentParser(description="Резервная копия LLM_Wiki_ASE")
    parser.add_argument(
        "--dest",
        default=r"D:\LLM_Wiki_ASE_backups",
        help="папка для архивов (по умолчанию D:\\LLM_Wiki_ASE_backups)",
    )
    parser.add_argument(
        "--keep", type=int, default=14, help="сколько последних архивов хранить"
    )
    args = parser.parse_args()

    dest = Path(args.dest)
    if dest.resolve().is_relative_to(ROOT.resolve()):
        print("Ошибка: папка архивов не должна находиться внутри хранилища.", file=sys.stderr)
        return 2
    dest.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive = dest / f"LLM_Wiki_ASE_{stamp}.zip"

    count = 0
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in iter_files(ROOT):
            zf.write(path, path.relative_to(ROOT).as_posix())
            count += 1

    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        if bad is not None:
            print(f"Ошибка: повреждён файл в архиве: {bad}", file=sys.stderr)
            return 3

    archives = sorted(
        dest.glob("LLM_Wiki_ASE_*.zip"), key=lambda p: p.stat().st_mtime, reverse=True
    )
    for old in archives[args.keep:]:
        old.unlink()

    size_mb = archive.stat().st_size / (1024 * 1024)
    print(f"Архив: {archive}")
    print(f"Файлов: {count}; размер: {size_mb:.2f} МБ; сохранено копий: {len(archives[:args.keep])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
