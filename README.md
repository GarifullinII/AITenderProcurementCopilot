# AI Tender/Procurement Copilot

Production-like LLM/RAG система для автоматизации обработки клиентских заявок, ответов поставщиков и подготовки коммерческих предложений.

## Идея

AI Tender/Procurement Copilot помогает менеджерам по закупкам и продажам быстрее обрабатывать входящие запросы клиентов.

Система принимает письмо клиента, PDF/Excel-документы, извлекает товарные позиции, находит похожие товары и прошлые сделки через RAG, анализирует ответы поставщиков, считает маржу deterministic Python-логикой и формирует черновик коммерческого предложения для human review.

## MVP-сценарий

Один воспроизводимый поток:

```text
client email + PDF + Excel
  -> parse
  -> extract items
  -> retrieve similar products/deals/suppliers
  -> analyze 2 supplier responses
  -> calculate margin
  -> generate proposal draft
  -> human review
## Procurement AI Copilot

Current focus: parser layer MVP for `email + PDF + XLSX`.

### Run demo

```bash
./venv/bin/python scripts/parse_demo.py
```

The demo auto-generates sample input files in `data/samples/` and writes parsed artifacts to `data/parsed/`.

### Run tests

```bash
./venv/bin/python -m unittest discover -s tests -v
```
