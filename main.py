from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import re

app = FastAPI(title="Text to SQL")
templates = Jinja2Templates(directory="templates")

SCHEMA = {
    "employees": ["id", "name", "department", "salary", "hire_date"],
    "departments": ["id", "name", "manager_id", "budget"],
    "orders": ["id", "customer_name", "amount", "order_date", "status"],
    "products": ["id", "name", "price", "category", "stock"],
}

def text_to_sql(query: str) -> str:
    q = query.lower()

    table = None
    for t in SCHEMA:
        if t in q or t.rstrip("s") in q:
            table = t
            break
    if not table:
        table = "employees"

    columns = "*"
    fields = SCHEMA[table]
    selected = [f for f in fields if f in q]
    if selected:
        columns = ", ".join(selected)

    conditions = []
    where_clause = ""

    salary_match = re.search(r"salary\s*(greater than|more than|above|>)\s*(\d+)", q)
    if salary_match:
        conditions.append(f"salary > {salary_match.group(2)}")

    salary_match2 = re.search(r"salary\s*(less than|below|<)\s*(\d+)", q)
    if salary_match2:
        conditions.append(f"salary < {salary_match2.group(2)}")

    dept_match = re.search(r"(in|from)\s+(the\s+)?(\w+)\s+department", q)
    if dept_match:
        conditions.append(f"department = '{dept_match.group(3).capitalize()}'")

    status_match = re.search(r"status\s*(is|=|:)?\s*'?(\w+)'?", q)
    if status_match:
        conditions.append(f"status = '{status_match.group(2)}'")

    limit = None
    limit_match = re.search(r"(top|first|limit)\s+(\d+)", q)
    if limit_match:
        limit = limit_match.group(2)

    order = None
    if "highest" in q or "most expensive" in q or "descending" in q:
        for f in ["salary", "amount", "price"]:
            if f in " ".join(fields):
                order = f"{f} DESC"
                break
    elif "lowest" in q or "cheapest" in q or "ascending" in q:
        for f in ["salary", "amount", "price"]:
            if f in " ".join(fields):
                order = f"{f} ASC"
                break

    if "count" in q or "how many" in q:
        columns = "COUNT(*)"
    elif "average" in q or "avg" in q:
        for f in ["salary", "amount", "price"]:
            if f in " ".join(fields):
                columns = f"AVG({f})"
                break
    elif "total" in q or "sum" in q:
        for f in ["salary", "amount", "price"]:
            if f in " ".join(fields):
                columns = f"SUM({f})"
                break

    sql = f"SELECT {columns} FROM {table}"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    if order:
        sql += f" ORDER BY {order}"
    if limit:
        sql += f" LIMIT {limit}"
    sql += ";"

    return sql


class QueryRequest(BaseModel):
    text: str


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "schema": SCHEMA})


@app.post("/convert")
async def convert(req: QueryRequest):
    sql = text_to_sql(req.text)
    return {"sql": sql, "input": req.text}
