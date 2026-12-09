---
type: system-note
visibility: internal
readonly: true
---
# LLM Wiki: Агентное проектирование программ (Agentic Software Engineering)

> **Метаданные базы знаний**
> * **Тематика:** Agentic Software Engineering (ASE / SE 3.0)
> * **Источники:** 13 препринтов arXiv.org (2020–2026); PDF хранятся локально в `sources/`
> * **Формат:** структурированный Markdown для Obsidian (внутренние ссылки, карточки статей)
> * **Режим работы:** локальное хранилище, внешняя LLM (без локальных моделей)

---

## Оглавление базы знаний

### Карточки статей (по одной на каждый PDF)

1. [[SASE]] — `2509.06216` · Agentic Software Engineering: Foundational Pillars and a Research Roadmap
2. [[Agentic Software]] — `2606.05608` · Agentic Software: How AI Agents Are Restructuring the Software Paradigm
3. [[Semi-Executable Stack]] — `2604.15468` · The Semi-Executable Stack
4. [[MAGE]] — `2608.25174` · Model-Based Agentic Software Engineering
5. [[Rethinking Software Engineering]] — `2604.10599` · Rethinking Software Engineering for Agentic AI Systems
6. [[LLM Agentic Systems]] — `2601.09822` · LLM-Based Agentic Systems for Software Engineering
7. [[AIDev]] — `2507.15003` · The Rise of AI Teammates in SE 3.0
8. [[Agyn]] — `2602.01465` · Agyn: Team-Based Autonomous Software Engineering
9. [[Self-Evolving Software Agents]] — `2604.27264` · Self-Evolving Software Agents
10. [[Agentic AI Evaluation]] — `2604.01437` · Reproducible, Explainable, and Effective Evaluations
11. [[Neurosymbolic AI - The 3rd Wave]] — `2012.05876` · Neurosymbolic AI: The 3rd Wave
12. [[Neurosymbolic AI - Current Trends]] — `2105.05330` · Neuro-Symbolic AI: Current Trends
13. [[Scallop]] — `2304.04812` · Scallop: A Language for Neurosymbolic Programming

### Справочные страницы

- [[Benchmarks]] — сравнительная таблица метрик и бенчмарков
- [[ASE Ontology]] — онтология понятий базы: определения и связи
- [[Catalog]] — каталог статей, карточек и локальных PDF
- [[Glossary]] — единый глоссарий терминов
- [[Installation]] — установка и работа с базой

---

## 1. Обзор парадигмы ASE

**Агентное проектирование программ (Agentic Software Engineering, ASE / SE 3.0)** — это дисциплина разработки программного обеспечения, в которой автономные агенты на базе больших языковых моделей (LLM) выступают полноправными участниками жизненного цикла разработки (SDLC).

* **Смена статуса кода:** Исходный код перестаёт быть дефицитным ручным артефактом и становится воспроизводимым расходным ресурсом. Главным объектом проектирования становится архитектура агентов, спецификации намерений и правила верификации.
* **Трансформация роли инженера:** Разработчик переходит от написания строк кода к проектированию намерений (*Intent Architect*), оркестрации команд агентов и проверке семантической корректности (*Verification-First Engineering*).
* **Двойственность SE for Humans / SE for Agents:** база знаний рассматривает обе модальности и их общие «столпы» — акторов, процессы, инструменты и артефакты.

---

## Карточки статей

Каждая карточка соответствует одному PDF в `sources/` и содержит: локальную ссылку на оригинал, идентификатор arXiv, авторов, аннотацию по тексту статьи, ключевые идеи и связи.

- [[SASE]] — ACE/AEE, CRP/MRP, уровни автономии SE 1.0–5.0, дорожная карта.
- [[Agentic Software]] — код как инструмент, переход к AaaS, Agentic Engineering.
- [[Semi-Executable Stack]] — расширение объекта SE, шестикольцевая модель.
- [[MAGE]] — проблемы репрезентации и авторитета, GEE, механизмы контроля.
- [[Rethinking Software Engineering]] — оркестрация, верификация, human-AI collaboration.
- [[LLM Agentic Systems]] — обзор мультиагентных систем по стадиям SDLC.
- [[AIDev]] — 456 535 реальных Agentic-PR, trust and utility gap.
- [[Agyn]] — ролевая команда агентов, 72.2% на SWE-bench 500.
- [[Self-Evolving Software Agents]] — BDI–LLM и автономная эволюция целей.
- [[Agentic AI Evaluation]] — воспроизводимость, TAR-траектории, 18 статей.
- [[Neurosymbolic AI - The 3rd Wave]] — пять ингредиентов NeSy, нейросимволический цикл, доверие и объяснимость.
- [[Neurosymbolic AI - Current Trends]] — таксономия Каутца, 8 измерений, 43 работы 2011–2020.
- [[Scallop]] — реляционная модель + Datalog + provenance-полукольца для дифференцируемого рассуждения.

## Нейросимволический слой

Три карточки образуют отдельную линию базы: от рамки «третьей волны» ([[Neurosymbolic AI - The 3rd Wave]]) и эмпирической карты направления ([[Neurosymbolic AI - Current Trends]]) к инженерной реализации — языку [[Scallop]]. В контексте ASE это слой, который отвечает за проверяемость и аудируемость агентных решений: нейросеть генерирует, символьная программа проверяет и объясняет. В терминах [[Semi-Executable Stack]] такие механизмы живут в кольцах 3–4 (оркестрация и контроли), а [[Rethinking Software Engineering]] прямо называет гибридные нейросимволические методы частью verification-first пайплайнов.

## Справочные страницы

- [[Benchmarks]] — SWE-bench 500, AIDev, оценка агентных систем.
- [[Catalog]] — полный список 13 статей с локальными PDF.
- [[ASE Ontology]] — онтология понятий: слои, определения, типизированные связи.
- [[Glossary]] — термины (SASE, MAGE, ACE/AEE, CRP/MRP, TAR, AaaS и др.).
- [[Installation]] — развёртывание и подключение внешней LLM.
- [examples/README.md](examples/README.md) — шаблоны всех типов запросов и инструкция запуска.

## Служебные файлы (не являются карточками)

- `Readme.md` — условия и правила запуска системы, план работ.
- `Agents.md` — правила работы AI-агентов.
- `doc/Project.md` — принятые решения проекта.
- `tests/test_check_vault.py` — тесты целостности базы.
