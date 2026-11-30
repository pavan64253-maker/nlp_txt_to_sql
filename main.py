from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests

from db import run_select_query

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"

BLOCKED_WORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "GRANT",
    "REVOKE",
    "INTO",
]

TABLE_SCHEMA = """
Table: employees
Columns:
- id (INT)
- name (VARCHAR)
- department (VARCHAR) -- values like 'IT', 'HR', 'Finance', 'Sales'
- salary (DECIMAL)
- city (VARCHAR)
"""

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionInput(BaseModel):
    question: str


def clean_sql(text):
    # Remove markdown backticks if Ollama adds them
    text = text.replace("```sql", "").replace("```", "").strip()
    return text


def check_only_one_select(sql):
    if not sql:
        return False, "AI returned an empty query."

    # Block SQL comments
    if "--" in sql or "/*" in sql or "#" in sql:
        return False, "SQL comments are not allowed."

    # Allow only one trailing semicolon, block multiple statements
    sql_no_end = sql.rstrip(";").strip()
    if ";" in sql_no_end:
        return False, "Only one SQL query is allowed."

    # Check words: must start with SELECT and contain no dangerous keywords
    words = sql_no_end.upper().replace("(", " ").replace(")", " ").split()
    if not words or words[0] != "SELECT":
        return False, "Only SELECT queries are allowed."

    for bad_word in BLOCKED_WORDS:
        if bad_word in words:
            return False, f"Blocked keyword found: {bad_word}"

    return True, sql_no_end + ";"


@app.get("/")
def home():
    return FileResponse("index.html")


@app.post("/ask")
def ask_ai(data: QuestionInput):
    question = data.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Please enter a question.")

    prompt = f"""Convert this English question into ONE MySQL SELECT query.
Use only this table:
{TABLE_SCHEMA}

Return ONLY the SQL query. Do not add explanation or markdown.

Question: {question}
SQL:"""

    try:
        # 1. Call local Ollama API to generate SQL
        ai_response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=60,
        )
        ai_response.raise_for_status()
        raw_sql = ai_response.json().get("response", "")

        # 2. Clean and validate that it is only one SELECT query
        sql = clean_sql(raw_sql)
        is_valid, result = check_only_one_select(sql)
        if not is_valid:
            raise HTTPException(status_code=400, detail=result)

        safe_sql = result

        # 3. Run the query in MySQL using SELECT-only user
        columns, rows = run_select_query(safe_sql)

        # 4. Return generated SQL and results as JSON
        return {
            "question": question,
            "sql": safe_sql,
            "columns": columns,
            "rows": rows,
        }

    except HTTPException:
        raise
    except requests.RequestException as err:
        raise HTTPException(status_code=500, detail=f"Ollama connection error: {err}")
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Error: {err}")
