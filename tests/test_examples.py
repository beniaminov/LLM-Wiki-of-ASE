"""Тесты структуры шаблонов запросов в examples/."""

import os
import re
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES_DIR = os.path.join(PROJECT_ROOT, "examples")

TEMPLATE_FILES = [
    "01-qa.md",
    "02-compare.md",
    "03-edit-card.md",
    "04-add-article.md",
    "05-refactor-links.md",
    "06-audit.md",
    "07-integrity-check.md",
]

REQUIRED_SECTIONS = [
    "## Когда использовать",
    "## Переменные",
    "## Шаблон запроса",
    "## Ожидаемый результат",
    "## Как проверить",
]

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
PLACEHOLDER_RE = re.compile(r"\{\{([^{}]+)\}\}")
TABLE_VAR_RE = re.compile(r"^\|\s*`\{\{([^{}]+)\}\}`", re.MULTILINE)
REQUEST_BLOCK_RE = re.compile(r"## Шаблон запроса.*?```text\r?\n(.*?)```", re.DOTALL)


def read_text(name):
    path = os.path.join(EXAMPLES_DIR, name)
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def read_frontmatter(text):
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


class ExampleTemplateTests(unittest.TestCase):
    def test_all_templates_exist(self):
        for name in TEMPLATE_FILES:
            self.assertTrue(
                os.path.isfile(os.path.join(EXAMPLES_DIR, name)),
                f"Отсутствует шаблон: examples/{name}",
            )

    def test_frontmatter_and_unique_ids(self):
        seen = {}
        for name in TEMPLATE_FILES:
            text = read_text(name)
            fm = read_frontmatter(text)
            self.assertEqual(
                fm.get("type"),
                "prompt-template",
                f"{name}: type должен быть prompt-template",
            )
            for key in ("id", "title", "readonly"):
                self.assertTrue(fm.get(key), f"{name}: отсутствует поле {key}")
            self.assertIn(
                fm.get("readonly"),
                ("true", "false"),
                f"{name}: readonly должен быть true или false",
            )
            template_id = fm.get("id")
            self.assertNotIn(
                template_id, seen, f"{name}: дубль id '{template_id}' (уже есть в {seen.get(template_id)})"
            )
            seen[template_id] = name

        self.assertEqual(len(TEMPLATE_FILES), 7, "Ожидается ровно 7 шаблонов")

    def test_required_sections_present(self):
        for name in TEMPLATE_FILES:
            text = read_text(name)
            for section in REQUIRED_SECTIONS:
                self.assertIn(
                    section, text, f"{name}: отсутствует раздел «{section}»"
                )

    def test_placeholders_balanced_and_declared(self):
        for name in TEMPLATE_FILES:
            text = read_text(name)
            self.assertEqual(
                text.count("{{"),
                text.count("}}"),
                f"{name}: несбалансированные фигурные скобки {{...}}",
            )
            used = set(PLACEHOLDER_RE.findall(text))
            declared = set(TABLE_VAR_RE.findall(text))
            self.assertTrue(declared, f"{name}: в таблице «Переменные» нет ни одной переменной")
            undeclared = used - declared
            self.assertEqual(
                undeclared,
                set(),
                f"{name}: переменные используются, но не описаны в таблице: "
                + ", ".join(sorted(undeclared)),
            )

    def test_request_block_is_present(self):
        for name in TEMPLATE_FILES:
            text = read_text(name)
            match = REQUEST_BLOCK_RE.search(text)
            self.assertIsNotNone(
                match, f"{name}: не найден блок ```text после «## Шаблон запроса»"
            )
            block = match.group(1).strip()
            self.assertGreater(len(block), 40, f"{name}: блок запроса слишком короткий")

    def test_no_arxiv_links(self):
        # Запрещены именно ссылки на arxiv.org, а не упоминание «не запрашивай arxiv.org».
        link_re = re.compile(r"https?://(?:www\.)?arxiv\.org|arxiv\.org/(?:abs|pdf)", re.IGNORECASE)
        for name in TEMPLATE_FILES:
            text = read_text(name)
            self.assertIsNone(
                link_re.search(text),
                f"{name}: шаблон не должен содержать ссылок на arxiv.org",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
