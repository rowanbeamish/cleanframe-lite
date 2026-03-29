# CleanFrame Lite

> Paste messy data → get clean, analysis-ready output in seconds

---

## The Problem

Most analysis doesn’t start with modelling.

It starts with:

- inconsistent column names
- numbers stored as text
- broken dates
- random nulls
- duplicate rows

And analysts burn 30–60 minutes fixing it every time.

---

## The Idea

A minimal, local-first tool that:

- accepts raw CSV data
- applies a small set of deterministic cleaning rules
- returns a clean dataset ready for analysis

No configuration. No pipelines. No overengineering.

---

## Scope (v1)

This is intentionally constrained.

### Input

- CSV upload

### Output

- cleaned dataset preview
- summary stats
- downloadable CSV

---

## Cleaning Rules

Hardcoded. Opinionated. Fast.

### Column Names

- lowercase
- spaces → underscores
- special characters removed

### String Cleanup

- trims whitespace
- normalises empty values to null

### Null Handling

- `""`, `"N/A"`, `"null"`, `"None"` → null

### Type Inference

- numeric detection → converted
- date detection → standardised

### Deduplication

- exact duplicate rows removed

---

## Why This Exists

Not to be a platform.

Not to replace dbt / pandas / SQL.

This exists to:

> remove the friction between “I have data” and “I can actually use it”

---

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
