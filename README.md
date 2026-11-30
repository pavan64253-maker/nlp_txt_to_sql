# Text-to-SQL AI Assistant

A small web application that turns plain-English questions about employees into MySQL `SELECT` queries. It uses a local Ollama model to generate SQL, a FastAPI backend to validate and run the query, and a single-page HTML frontend to display results.

## Requirements

- Python 3.10 or later
- MySQL Server
- [Ollama](https://ollama.com/) with the `qwen2.5:1.5b` model

## Setup

### 1. Install Python dependencies

From the project directory, create and activate a virtual environment, then install the requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Initialize the MySQL database

Run this from the project directory in PowerShell, using a MySQL administrator account:

```powershell
Get-Content -Raw .\schema.sql | mysql -u root -p
```

The script creates the `company_db` database, recreates the `employees` table with sample records, and creates the `ai_reader` account with `SELECT` access. **Running it again drops and recreates the employees table, replacing its data.**

The application currently connects as `ai_reader` at `localhost` with the password `Reader@123`. If you change the password in MySQL, update `db.py` to match.

### 3. Download the Ollama model

Make sure Ollama is running, then download the model:

```powershell
ollama pull qwen2.5:1.5b
```

The backend expects Ollama's API at `http://localhost:11434`.

## Run

From the project directory, start the FastAPI server:

```powershell
python -m uvicorn main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in a browser. Enter a question such as “Show employees working in IT.” The API endpoint is `POST /ask` and accepts JSON like:

```json
{
  "question": "Show employees working in IT."
}
```

The response contains the generated SQL, column names, and result rows.

## Safety note

This project is intended for local demonstration. The backend checks that generated SQL is a single `SELECT` query and connects using a MySQL account granted `SELECT` privileges. The database credentials are hard-coded for local setup, and the API allows cross-origin requests; do not expose this configuration to an untrusted network.
