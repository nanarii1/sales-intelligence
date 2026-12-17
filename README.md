# Sales Intelligence

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square) [![CI](https://github.com/nanarii1/sales-intelligence/actions/workflows/test.yml/badge.svg)](https://github.com/nanarii1/sales-intelligence/actions/workflows/test.yml)

![Closed-won revenue by sales channel](media/revenue-by-channel.jpg)

A self-contained sales analytics project that transforms a synthetic CRM export into a decision-support dashboard.

**Python · SQLite/SQL · ETL · JavaScript · HTML/CSS · Business Intelligence**

## What it measures

| KPI | Definition |
|---|---|
| Won revenue | Sum of closed-won opportunity value |
| Win rate | Won deals / (won + lost deals); undefined when no deals closed |
| Open pipeline | Sum of open opportunity value |
| Average won deal | Won revenue / number of won deals |

Explore performance by month, channel and product. The dashboard supports filters without a server or third-party chart library.


### Interactive filtering and CSV export

The dashboard supports combined month, channel and product filters. Export CSV downloads exactly the aggregate rows matching the active selection, with counts and integer-cent values.

## Architecture

```mermaid
flowchart LR
    CSV[CRM CSV] --> Python[Validate & normalize]
    Python --> SQL[SQLite aggregates]
    SQL --> JSON[Aggregated JSON]
    JSON --> Dashboard[Interactive dashboard]
```

## Run locally

Python 3.10+; no extra dependencies.

```bash
python data/generate.py
python pipeline.py
python -m unittest discover -s tests -v
```

Open [docs/index.html](docs/index.html) in your browser after cloning. Output also includes [docs/report.json](docs/report.json). The committed example uses 240 generated opportunities and reports metrics in USD. The date is a synthetic opportunity reporting date, not a real CRM close date. All monetary calculations use integer cents before display rounding.

## Analysis questions

- Which channel delivers the highest realized revenue?
- Which product has the strongest closed-opportunity conversion?
- How does open pipeline change by month?

The data is fictional, not an actual sales forecast or company performance report. A production implementation would include owner permissions, currencies, lead/cohort definitions and scheduled refreshes.

**Portfolio note:** independent learning project for Mariana Bernardes, initially developed with AI assistance for review and practice. No employer data or code is used.

**PT-BR:** pipeline de vendas com SQL, análise de KPIs, validação de dados e dashboard interativo.
