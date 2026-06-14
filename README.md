# Text to SQL

A web app that converts natural language queries into SQL statements instantly.

## Features
- Natural language to SQL conversion
- Supports SELECT, WHERE, ORDER BY, LIMIT, aggregate functions (COUNT, AVG, SUM)
- Built-in schema viewer
- Example queries to get started

## Run Locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://localhost:8000

## Tech Stack
- FastAPI
- Jinja2 Templates
- Vanilla JS + CSS
