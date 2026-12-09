---
type: system-note
visibility: internal
readonly: true
---
# Каталог ключевых статей arXiv.org

> [!info] Локальные источники
> PDF-файлы всех статей лежат в папке `sources/`. Карточки статей содержат аннотации и ключевые идеи, извлечённые из этих файлов. Внешние запросы к arxiv.org при работе с базой не используются.

| № | Статья | arXiv | Карточка | Локальный PDF |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Agentic Software Engineering: Foundational Pillars and a Research Roadmap** (Hassan et al.) | `2509.06216` | [[SASE]] | [PDF](sources/2509.06216.pdf) |
| 2 | **Agentic Software: How AI Agents Are Restructuring the Software Paradigm** (Zhenfeng Cao) | `2606.05608` | [[Agentic Software]] | [PDF](sources/2606.05608.pdf) |
| 3 | **The Semi-Executable Stack: Agentic Software Engineering and the Expanding Scope of SE** (Feldt et al.) | `2604.15468` | [[Semi-Executable Stack]] | [PDF](sources/2604.15468.pdf) |
| 4 | **Model-Based Agentic Software Engineering** (Davis et al.) | `2608.25174` | [[MAGE]] | [PDF](sources/2608.25174.pdf) |
| 5 | **Rethinking Software Engineering for Agentic AI Systems** (Mamdouh Alenezi) | `2604.10599` | [[Rethinking Software Engineering]] | [PDF](sources/2604.10599.pdf) |
| 6 | **LLM-Based Agentic Systems for Software Engineering: Challenges and Opportunities** (Tang, Runkler) | `2601.09822` | [[LLM Agentic Systems]] | [PDF](sources/2601.09822.pdf) |
| 7 | **The Rise of AI Teammates in Software Engineering (SE) 3.0: How Autonomous Coding Agents Are Reshaping Software Engineering** (Li et al.) | `2507.15003` | [[AIDev]] | [PDF](sources/2507.15003.pdf) |
| 8 | **Agyn: A Multi-Agent System for Team-Based Autonomous Software Engineering** (Benkovich, Valkov) | `2602.01465` | [[Agyn]] | [PDF](sources/2602.01465.pdf) |
| 9 | **Self-Evolving Software Agents** (Robol, Giorgini) | `2604.27264` | [[Self-Evolving Software Agents]] | [PDF](sources/2604.27264.pdf) |
| 10 | **Reproducible, Explainable, and Effective Evaluations of Agentic AI for Software Engineering** (Li, Storhaug) | `2604.01437` | [[Agentic AI Evaluation]] | [PDF](sources/2604.01437.pdf) |
| 11 | **Neurosymbolic AI: The 3rd Wave** (Garcez, Lamb) | `2012.05876` | [[Neurosymbolic AI - The 3rd Wave]] | [PDF](sources/2012.05876.pdf) |
| 12 | **Neuro-Symbolic Artificial Intelligence: Current Trends** (Sarker et al.) | `2105.05330` | [[Neurosymbolic AI - Current Trends]] | [PDF](sources/2105.05330.pdf) |
| 13 | **Scallop: A Language for Neurosymbolic Programming** (Li, Huang, Naik) | `2304.04812` | [[Scallop]] | [PDF](sources/2304.04812.pdf) |

## Проверка согласованности

- Все 13 идентификаторов arXiv уникальны и соответствуют заголовкам локальных PDF.
- Для каждого PDF в `sources/` существует ровно одна карточка (`type: article-card`).
- Карточек на служебные файлы проекта (`Readme.md`, `Agents.md`, `doc/Project.md` и т. п.) нет.
- Проверка автоматизирована в `tests/test_check_vault.py`.

## Представления Bases

- [bases/Articles.base](bases/Articles.base) — интерактивный каталог: все статьи, группировка по годам, тематические срезы (мультиагентные системы, эмпирика и оценка, нейросимволический слой) и вид «Карточки». Фильтр `type: article-card` исключает служебные заметки.

## Связанные страницы

- [[Benchmarks]] — метрики и результаты, сверенные с локальными PDF.
- [[Glossary]] — единый глоссарий терминов.
- [[Installation]] — как добавить новую статью в базу.
