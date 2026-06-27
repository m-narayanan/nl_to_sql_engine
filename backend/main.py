import re
import os
import httpx

# Monkeypatch httpx 0.28+ to support legacy 'proxies' argument used by older Groq SDKs
original_init = httpx.Client.__init__
def patched_init(self, *args, **kwargs):
    if "proxies" in kwargs:
        proxies = kwargs.pop("proxies")
        if "proxy" not in kwargs and proxies:
            kwargs["proxy"] = list(proxies.values())[0] if isinstance(proxies, dict) and proxies else proxies
    original_init(self, *args, **kwargs)
httpx.Client.__init__ = patched_init

original_async_init = httpx.AsyncClient.__init__
def patched_async_init(self, *args, **kwargs):
    if "proxies" in kwargs:
        proxies = kwargs.pop("proxies")
        if "proxy" not in kwargs and proxies:
            kwargs["proxy"] = list(proxies.values())[0] if isinstance(proxies, dict) and proxies else proxies
    original_async_init(self, *args, **kwargs)
httpx.AsyncClient.__init__ = patched_async_init

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq
import database

load_dotenv()
app = FastAPI(title="NL to SQL Engine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class GenerateRequest(BaseModel):
    prompt: str

class ExecuteRequest(BaseModel):
    sql: str

def is_mutation(sql: str) -> bool:
    cleaned = sql.upper()
    forbidden = ["INSERT", "UPDATE", "DELETE", "DROP", "CREATE", "ALTER", "TRUNCATE"]
    for word in forbidden:
        if re.search(rf"\b{word}\b", cleaned):
            return True
    return False

def call_groq_api(prompt_text: str, schema_str: str) -> str:
    sys_prompt = (
        "You are an expert SQLite translator. Given the schema:\n"
        f"{schema_str}\n\n"
        "Convert user prompt to valid SQLite SELECT query only. "
        "Return ONLY the raw SQL. No markdown, no explanation."
    )
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt_text}
        ],
        temperature=0.0
    )
    sql = completion.choices[0].message.content.strip()
    if sql.startswith("```"):
        sql = sql.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return sql[3:].strip() if sql.upper().startswith("SQL") else sql

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/schema")
def schema():
    return database.get_db_schema()

@app.post("/generate-sql")
def generate_sql(req: GenerateRequest):
    if not req.prompt or len(req.prompt.strip()) < 5:
        raise HTTPException(status_code=400, detail="Prompt must be at least 5 characters.")
    schema_str = database.get_schema_for_prompt()
    try:
        sql = call_groq_api(req.prompt, schema_str)
        return {"sql": sql}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Groq API Error: {str(e)}")

@app.post("/execute")
def execute_sql(req: ExecuteRequest):
    if is_mutation(req.sql):
        return {"columns": [], "rows": [], "row_count": 0, "error": "Only SELECT queries are permitted"}
    res = database.execute_query(req.sql)
    row_count = len(res["rows"])
    return {
        "columns": res["columns"],
        "rows": res["rows"],
        "row_count": row_count,
        "error": res["error"]
    }
