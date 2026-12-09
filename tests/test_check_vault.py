"""Тесты целостности LLM Wiki: проверка внутренних ссылок и локальных путей."""

import json
import os
import re
import unittest
import urllib.parse

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT_ROOT = PROJECT_ROOT

WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FENCE_RE = re.compile(r"^```.*$", re.MULTILINE)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def strip_code(text):
    text = FENCE_RE.sub("", text)
    text = INLINE_CODE_RE.sub("", text)
    return text


def iter_markdown_files(root):
    """Обходит только контент вики: скрытые папки и copilot/ (история, скиллы) не проверяются."""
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


def headings_of(path):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    heads = []
    for line in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            heads.append(normalize_heading(m.group(2)))
    return heads


def normalize_heading(text):
    lowered = text.strip().lower()
    cleaned = re.sub(r"[^\w\s-]", "", lowered)
    return cleaned.strip()


def wikilinks_of(text):
    result = []
    for m in WIKILINK_RE.finditer(text):
        raw = m.group(1).split("|")[0].strip()
        if "#" in raw:
            file_part, _, heading = raw.partition("#")
            result.append((file_part.strip(), heading.strip()))
        else:
            result.append((raw, None))
    return result


def md_links_of(text):
    result = []
    for m in MD_LINK_RE.finditer(text):
        target = m.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        result.append(target)
    return result


FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)

# Файлы проекта, которые не должны получать карточку статьи.
PROJECT_FILES = {
    "Readme.md",
    "Agents.md",
    "LLM_Wiki_Agentic_SE.md",
    "Benchmarks.md",
    "Catalog.md",
    "Installation.md",
    "Glossary.md",
    "doc/Project.md",
    "tests/test_check_vault.py",
}

# Служебные заметки: невидимы и недоступны пользователю системы.
INTERNAL_NOTES = [
    "Readme.md",
    "Agents.md",
    "Catalog.md",
    "Benchmarks.md",
    "Glossary.md",
    "Installation.md",
    "LLM_Wiki_Agentic_SE.md",
    "doc/Project.md",
]


def read_frontmatter(path):
    """Читает простой YAML-frontmatter (плоские скалярные значения)."""
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    text = text.lstrip("\ufeff")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        if ":" not in line or line.lstrip().startswith("-"):
            continue
        key, _, value = line.partition(":")
        value = value.strip().strip('"').strip("'")
        if value:
            data[key.strip()] = value
    return data


def article_cards(root):
    """Возвращает {относительный путь: frontmatter} для карточек статей."""
    cards = {}
    for path in iter_markdown_files(root):
        fm = read_frontmatter(path)
        if fm.get("type") == "article-card":
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            cards[rel] = fm
    return cards


def source_pdfs(root):
    sources = os.path.join(root, "sources")
    if not os.path.isdir(sources):
        return []
    return sorted(name for name in os.listdir(sources) if name.lower().endswith(".pdf"))


class VaultIntegrityTests(unittest.TestCase):
    def test_expected_notes_exist(self):
        expected = [
            "SASE.md",
            "MAGE.md",
            "Agyn.md",
            "Benchmarks.md",
            "Catalog.md",
            "Installation.md",
        ]
        for name in expected:
            self.assertTrue(
                os.path.isfile(os.path.join(VAULT_ROOT, name)),
                f"Отсутствует ожидаемая заметка: {name}",
            )

    def test_all_wikilinks_resolve(self):
        failures = []
        checked = 0
        for path in iter_markdown_files(VAULT_ROOT):
            with open(path, "r", encoding="utf-8") as fh:
                text = fh.read()
            text = strip_code(text)
            base_dir = os.path.dirname(path)
            for file_part, heading in wikilinks_of(text):
                checked += 1
                if file_part == "":
                    heads = headings_of(path)
                    if heading is None or normalize_heading(heading) not in heads:
                        failures.append(f"{path}: битая якорная ссылка [[#{heading}]]")
                else:
                    note_path = None
                    for candidate_dir in (base_dir, VAULT_ROOT):
                        candidate = os.path.normpath(
                            os.path.join(candidate_dir, file_part + ".md")
                        )
                        if os.path.isfile(candidate):
                            note_path = candidate
                            break
                    if note_path is None:
                        failures.append(f"{path}: битая ссылка [[{file_part}]]")
                    elif heading is not None and normalize_heading(heading) not in headings_of(
                        note_path
                    ):
                        failures.append(
                            f"{path}: битая якорная ссылка [[{file_part}#{heading}]] -> {note_path}"
                        )
        self.assertGreater(checked, 0, "Скрипт проверки не нашел ни одной ссылки")
        self.assertEqual(
            failures,
            [],
            "Найдены битые ссылки:\n" + "\n".join(failures),
        )

    def test_all_local_md_links_exist(self):
        failures = []
        for path in iter_markdown_files(VAULT_ROOT):
            with open(path, "r", encoding="utf-8") as fh:
                text = fh.read()
            text = strip_code(text)
            base_dir = os.path.dirname(path)
            for target in md_links_of(text):
                clean = target.split("#")[0].strip()
                if not clean:
                    continue
                link_path = os.path.normpath(os.path.join(base_dir, clean))
                if not os.path.isfile(link_path):
                    failures.append(f"{path}: битая markdown-ссылка -> {link_path}")
        self.assertEqual(failures, [], "Найдены битые markdown-ссылки:\n" + "\n".join(failures))

    def test_every_source_pdf_has_exactly_one_card(self):
        pdfs = source_pdfs(VAULT_ROOT)
        self.assertTrue(pdfs, "В папке sources/ нет PDF-файлов")
        cards = article_cards(VAULT_ROOT)
        self.assertTrue(cards, "Не найдено ни одной карточки статьи (type: article-card)")

        by_source = {}
        for rel_path, fm in cards.items():
            source = fm.get("source_pdf", "")
            by_source.setdefault(source, []).append(rel_path)

        failures = []
        expected_sources = {f"sources/{name}" for name in pdfs}
        for source in sorted(expected_sources):
            found = by_source.get(source, [])
            if len(found) != 1:
                failures.append(
                    f"{source}: ожидалась ровно 1 карточка, найдено {len(found)}"
                )
        for source, rel_paths in sorted(by_source.items()):
            if source not in expected_sources:
                failures.append(
                    f"{', '.join(rel_paths)}: source_pdf '{source}' не является PDF из sources/"
                )
        self.assertEqual(failures, [], "Нарушено соответствие PDF ↔ карточка:\n" + "\n".join(failures))

    def test_cards_do_not_target_project_files(self):
        cards = article_cards(VAULT_ROOT)
        failures = [rel for rel in cards if rel in PROJECT_FILES]
        self.assertEqual(
            failures,
            [],
            "Карточки статей не должны создаваться для служебных файлов проекта: "
            + ", ".join(failures),
        )

    def test_arxiv_ids_are_unique_and_catalogued(self):
        cards = article_cards(VAULT_ROOT)
        failures = []
        seen = {}
        for rel_path, fm in sorted(cards.items()):
            arxiv = fm.get("arxiv", "").strip()
            if not re.fullmatch(r"\d{4}\.\d{4,5}", arxiv):
                failures.append(f"{rel_path}: некорректный arxiv '{arxiv}'")
                continue
            if arxiv in seen:
                failures.append(f"{rel_path}: дубль arXiv {arxiv} (уже есть в {seen[arxiv]})")
            seen[arxiv] = rel_path

        catalog_path = os.path.join(VAULT_ROOT, "Catalog.md")
        with open(catalog_path, "r", encoding="utf-8") as fh:
            catalog = fh.read()
        catalog_ids = re.findall(r"`(\d{4}\.\d{4,5})`", catalog)
        if len(catalog_ids) != len(set(catalog_ids)):
            failures.append("Catalog.md: повторяющиеся arXiv ID")
        for arxiv in seen:
            if arxiv not in catalog_ids:
                failures.append(f"arXiv {arxiv}: карточка есть, но ID отсутствует в Catalog.md")
        for arxiv in catalog_ids:
            if arxiv not in seen:
                failures.append(f"arXiv {arxiv}: есть в Catalog.md, но нет карточки статьи")

        self.assertEqual(failures, [], "Проблемы с arXiv ID:\n" + "\n".join(failures))

    def test_cards_are_linked_from_hub(self):
        hub = os.path.join(VAULT_ROOT, "LLM_Wiki_Agentic_SE.md")
        with open(hub, "r", encoding="utf-8") as fh:
            hub_text = fh.read()
        failures = []
        for rel_path in article_cards(VAULT_ROOT):
            name = os.path.splitext(os.path.basename(rel_path))[0]
            if f"[[{name}]]" not in hub_text:
                failures.append(f"{rel_path}: карточка не добавлена в оглавление хаба")
        self.assertEqual(failures, [], "Карточки вне оглавления:\n" + "\n".join(failures))

    def test_internal_notes_are_marked(self):
        failures = []
        for rel in INTERNAL_NOTES:
            path = os.path.join(VAULT_ROOT, rel)
            if not os.path.isfile(path):
                failures.append(f"{rel}: служебная заметка отсутствует")
                continue
            fm = read_frontmatter(path)
            if fm.get("visibility") != "internal":
                failures.append(f"{rel}: отсутствует visibility: internal")
            if fm.get("readonly") != "true":
                failures.append(f"{rel}: отсутствует readonly: true")
            if fm.get("type") == "article-card":
                failures.append(f"{rel}: служебная заметка не должна быть article-card")
        self.assertEqual(
            failures,
            [],
            "Служебные заметки размечены неверно:\n" + "\n".join(failures),
        )

    def test_no_cards_for_internal_notes(self):
        cards = article_cards(VAULT_ROOT)
        failures = [rel for rel in cards if rel in INTERNAL_NOTES]
        self.assertEqual(
            failures,
            [],
            "Нельзя создавать карточки статей на служебные заметки: "
            + ", ".join(failures),
        )

    def _obsidian_json(self, rel_name):
        path = os.path.join(VAULT_ROOT, ".obsidian", rel_name)
        if not os.path.isfile(path):
            self.skipTest(f"Нет .obsidian/{rel_name} (например, в песочнице)")
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    def test_internal_notes_hidden_from_search(self):
        app = self._obsidian_json("app.json")
        filters = set(app.get("userIgnoreFilters", []))
        missing = [rel for rel in INTERNAL_NOTES if rel not in filters]
        self.assertEqual(
            missing,
            [],
            "Служебные заметки не исключены из поиска/графа Obsidian: "
            + ", ".join(missing),
        )

    def test_internal_notes_excluded_from_qa(self):
        data = self._obsidian_json(os.path.join("plugins", "copilot", "data.json"))
        # Плагин Copilot хранит значения в URL-кодировке и декодирует их при чтении.
        exclusions = [
            urllib.parse.unquote(item.strip())
            for item in str(data.get("qaExclusions", "")).split(",")
            if item.strip()
        ]
        self.assertIn("copilot", exclusions, "Папка copilot/ должна быть исключена из QA")
        self.assertIn(
            "[visibility:internal]",
            exclusions,
            "Служебные заметки должны исключаться из QA по свойству visibility:internal",
        )

    def test_internal_notes_hidden_in_file_explorer(self):
        appearance = self._obsidian_json("appearance.json")
        self.assertIn(
            "hide-internal-notes",
            appearance.get("enabledCssSnippets", []),
            "CSS-сниппет скрытия служебных заметок не включён",
        )
        css_path = os.path.join(
            VAULT_ROOT, ".obsidian", "snippets", "hide-internal-notes.css"
        )
        self.assertTrue(os.path.isfile(css_path), "Отсутствует CSS-сниппет скрытия заметок")
        with open(css_path, "r", encoding="utf-8") as fh:
            css = fh.read()
        missing = [rel for rel in INTERNAL_NOTES if f'data-path="{rel}"' not in css]
        self.assertEqual(
            missing,
            [],
            "В CSS-сниппете не скрыты служебные заметки: " + ", ".join(missing),
        )

    def test_agent_policy_covers_internal_notes(self):
        path = os.path.join(VAULT_ROOT, "Agents.md")
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("## 6. Служебные заметки (internal)", text)
        missing = [rel for rel in INTERNAL_NOTES if f"`{rel}`" not in text]
        self.assertEqual(
            missing,
            [],
            "В политике Agents.md не перечислены служебные заметки: "
            + ", ".join(missing),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
