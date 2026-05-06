# Maps Lead Scanner

[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Автоматизированный инструмент для поиска локальных бизнесов на Яндекс.Картах, у которых **нет сайта** или **слабый сайт** — идеальные клиенты для веб-студий и фрилансеров.

> **Automated lead scanner for Yandex Maps.** Finds local businesses with no website, free builder subdomains, or outdated web presence — ready for outreach.

---

## Что делает?

1. **Сканирует** Яндекс.Карты через Playwright по заданной нише и городу
2. **Проверяет** сайты компаний: есть ли сайт вообще, на чём сделан (Tilda/Wix/бесплатный поддомен), насколько быстр
3. **Классифицирует** лиды: HIGH (нет сайта), MEDIUM (слабый сайт), LOW (современный сайт — не лид)
4. **Экспортирует** результаты в CSV, JSON и Markdown

---

## Быстрый старт

```bash
pip install maps-lead-scanner
playwright install chromium
```

```python
import asyncio
from maps_lead_scanner import YandexMapsScanner, check_website, classify, to_json

async def main():
    async with YandexMapsScanner(headless=True) as scanner:
        async for biz in scanner.search("ремонт обуви", "Калуга"):
            status = await check_website(biz.website_url) if biz.website_url else "no_website"
            lead = classify(biz, status)
            print(f"[{lead.priority}] {biz.name} — {lead.notes[:80]}...")

asyncio.run(main())
```

**Запуск примера:**

```bash
python examples/scan_city.py
```

---

## Классификация лидов

| Приоритет | Статус | Описание |
|-----------|--------|----------|
| 🔴 HIGH | `no_website` | Сайта нет вообще |
| 🔴 HIGH | `free_subdomain` | Сайт на бесплатном поддомене (`.clients.site`, `.tilda.ws`) |
| 🟠 MEDIUM | `builder_platform` | Сайт на Tilda/Wix — ограниченная платформа |
| 🟠 MEDIUM | `poor_quality` | Сайт есть, но медленный / устаревший / битый |
| ⚪ LOW | `modern` | Современный сайт — не лид |

---

## Требования

- Python 3.11+
- Chromium (устанавливается через `playwright install chromium`)

---

## Установка для разработки

```bash
git clone https://github.com/ivirus006/maps-lead-scanner
cd maps-lead-scanner
pip install -e ".[dev]"
playwright install chromium
pytest
```

---

## Архитектура

```
maps-lead-scanner/
├── pyproject.toml
├── README.md
├── src/maps_lead_scanner/
│   ├── __init__.py          # Public API
│   ├── models.py            # Business, Lead, ScanResult dataclasses
│   ├── scanner.py           # YandexMapsScanner (Playwright)
│   ├── website_checker.py   # Website quality assessment (httpx)
│   ├── classifiers.py       # Lead classification logic
│   └── export.py            # CSV, JSON, Markdown export
├── tests/
│   └── test_core.py
└── examples/
    └── scan_city.py
```

---

## Лицензия

MIT © Ivan Smirnov
