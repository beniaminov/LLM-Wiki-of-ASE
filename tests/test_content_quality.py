"""Тесты качества контента: карточки, PDF, язык заметок и синхронность скиллов."""

import hashlib
import json
import os
import re
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT_ROOT = PROJECT_ROOT
SOURCES_DIR = os.path.join(PROJECT_ROOT, "sources")
FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
ARXIV_RE = re.compile(r"^\d{4}\.\d{4,5}$")
CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")


def iter_markdown_files(root):
    """Обходит пользовательский контент: скрытые папки и copilot/ не проверяются."""
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root).replace(os.sep, "/")
        dirnames[:] = sorted(
            d
            for d in dirnames
            if not d.startswith(".") and not (rel == "." and d == "copilot")
        )
        for name in sorted(filenames):
            if name.endswith(".md"):
                yield os.path.join(dirpath, name)


def read_text(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def frontmatter_of(text):
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        if ":" not in line or line.lstrip().startswith("-"):
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value:
            data[key.strip()] = value
    return data


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def article_cards(root):
    cards = []
    for path in iter_markdown_files(root):
        text = read_text(path)
        fm = frontmatter_of(text)
        if fm.get("type") != "article-card":
            continue
        cards.append((os.path.relpath(path, root).replace(os.sep, "/"), fm, text))
    return cards


class ContentQualityTests(unittest.TestCase):
    def test_article_cards_have_complete_frontmatter(self):
        cards = article_cards(VAULT_ROOT)
        self.assertTrue(cards, "Не найдено ни одной карточки статьи")
        failures = []
        for rel_path, fm, _ in cards:
            missing = [
                key
                for key in ("arxiv", "title", "aliases", "authors", "year", "source_pdf", "tags")
                if not fm.get(key)
            ]
            if missing:
                failures.append(f"{rel_path}: нет полей {', '.join(missing)}")
                continue

            arxiv = unquote(fm["arxiv"])
            source = unquote(fm["source_pdf"])
            if not ARXIV_RE.match(arxiv):
                failures.append(f"{rel_path}: некорректный arXiv ID '{arxiv}'")
            expected_source = f"sources/{arxiv}.pdf"
            if source != expected_source:
                failures.append(
                    f"{rel_path}: source_pdf '{source}' не совпадает с '{expected_source}'"
                )
            if not os.path.isfile(os.path.join(VAULT_ROOT, source)):
                failures.append(f"{rel_path}: файл '{source}' не существует")

            try:
                authors = json.loads(fm["authors"])
            except json.JSONDecodeError:
                failures.append(f"{rel_path}: authors должен быть JSON-массивом")
            else:
                if not isinstance(authors, list) or not authors:
                    failures.append(f"{rel_path}: authors должен быть непустым массивом")
                elif not all(isinstance(a, str) and a.strip() for a in authors):
                    failures.append(f"{rel_path}: авторы должны быть непустыми строками")

            try:
                aliases = json.loads(fm["aliases"])
            except json.JSONDecodeError:
                failures.append(f"{rel_path}: aliases должен быть JSON-массивом")
            else:
                if not isinstance(aliases, list) or not aliases:
                    failures.append(f"{rel_path}: aliases должен быть непустым массивом")
                elif not all(isinstance(a, str) and a.strip() for a in aliases):
                    failures.append(f"{rel_path}: aliases должны быть непустыми строками")

            if not re.fullmatch(r"\d{4}", unquote(fm["year"])):
                failures.append(f"{rel_path}: year должен состоять из 4 цифр")

            tags = fm["tags"].strip()
            if not (tags.startswith("[") and tags.endswith("]") and tags[1:-1].strip()):
                failures.append(f"{rel_path}: tags должен быть непустым списком")
            else:
                for tag in (item.strip() for item in tags[1:-1].split(",")):
                    if tag and not re.fullmatch(r"[^\W\d][\w/-]*", tag, re.UNICODE):
                        failures.append(
                            f"{rel_path}: недопустимый тег Obsidian '{tag}' "
                            "(разрешены буквы, цифры, _, - и /)"
                        )

            h1 = [line for line in _.splitlines() if line.startswith("# ")]
            if not h1:
                failures.append(f"{rel_path}: отсутствует заголовок H1")

        self.assertEqual(failures, [], "Проблемы frontmatter карточек:\n" + "\n".join(failures))

    def test_article_card_titles_and_headings_are_russian(self):
        failures = []
        for rel_path, fm, text in article_cards(VAULT_ROOT):
            title = unquote(fm.get("title", ""))
            if not CYRILLIC_RE.search(title):
                failures.append(f"{rel_path}: title без русского текста")
            h1 = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), "")
            if not h1:
                failures.append(f"{rel_path}: нет H1")
            elif not CYRILLIC_RE.search(h1):
                failures.append(f"{rel_path}: H1 без русского текста")
        self.assertEqual(failures, [], "Заголовки не переведены:\n" + "\n".join(failures))

    def test_source_pdfs_are_valid(self):
        pdfs = sorted(name for name in os.listdir(SOURCES_DIR) if name.lower().endswith(".pdf"))
        self.assertTrue(pdfs, "В sources/ нет PDF")
        failures = []
        for name in pdfs:
            path = os.path.join(SOURCES_DIR, name)
            with open(path, "rb") as fh:
                header = fh.read(5)
            if header != b"%PDF-":
                failures.append(f"{name}: нет заголовка %PDF-")
            if os.path.getsize(path) < 10_000:
                failures.append(f"{name}: подозрительно малый размер")
        self.assertEqual(failures, [], "Проблемы PDF:\n" + "\n".join(failures))

    def test_user_notes_are_in_russian(self):
        failures = []
        for path in iter_markdown_files(VAULT_ROOT):
            text = read_text(path)
            cyrillic = len(CYRILLIC_RE.findall(text))
            latin = len(re.findall(r"[A-Za-z]", text))
            if cyrillic + latin < 50:
                continue
            if cyrillic / (cyrillic + latin) < 0.05:
                failures.append(
                    "%s: доля кириллицы %.1f%%"
                    % (os.path.relpath(path, VAULT_ROOT), 100 * cyrillic / (cyrillic + latin))
                )
        self.assertEqual(failures, [], "Заметки не на русском языке:\n" + "\n".join(failures))

    def test_no_stale_pdf_counts_in_current_docs(self):
        docs = [
            "Readme.md",
            "Agents.md",
            "Installation.md",
            "Catalog.md",
            "Benchmarks.md",
            "Glossary.md",
            "doc/Project.md",
        ]
        docs += [
            os.path.relpath(p, VAULT_ROOT).replace(os.sep, "/")
            for p in iter_markdown_files(os.path.join(VAULT_ROOT, "examples"))
        ]
        stale = re.compile(r"\b10\s+(?:PDF|карточ)", re.IGNORECASE)
        failures = []
        for rel_path in docs:
            text = read_text(os.path.join(VAULT_ROOT, rel_path))
            if rel_path == "Readme.md":
                text = text.split("## Журнал изменений")[0]
            for match in stale.finditer(text):
                failures.append(f"{rel_path}: устаревший счётчик «{match.group(0)}»")
        self.assertEqual(failures, [], "Устаревшие счётчики:\n" + "\n".join(failures))

    def test_skills_copies_are_in_sync(self):
        source = os.path.join(VAULT_ROOT, "copilot", "skills")
        copy = os.path.join(VAULT_ROOT, ".opencode", "skills")
        if not os.path.isdir(copy):
            self.skipTest(".opencode/skills отсутствует (например, после клонирования)")

        def relative_files(root):
            result = set()
            for dirpath, _, filenames in os.walk(root):
                for name in filenames:
                    result.add(os.path.relpath(os.path.join(dirpath, name), root))
            return result

        source_files = relative_files(source)
        copy_files = relative_files(copy)
        self.assertEqual(
            source_files,
            copy_files,
            "Набор файлов в copilot/skills и .opencode/skills различается",
        )

        failures = []
        for rel_path in sorted(source_files):
            with open(os.path.join(source, rel_path), "rb") as fh:
                source_hash = hashlib.sha256(fh.read()).hexdigest()
            with open(os.path.join(copy, rel_path), "rb") as fh:
                copy_hash = hashlib.sha256(fh.read()).hexdigest()
            if source_hash != copy_hash:
                failures.append(rel_path)
        self.assertEqual(failures, [], "Копии скиллов расходятся: " + ", ".join(failures))


if __name__ == "__main__":
    unittest.main(verbosity=2)
