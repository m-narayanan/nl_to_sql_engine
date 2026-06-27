# Natural Language to SQL Engine

A lightweight, local Natural Language to SQL translation and execution engine built for an internship assessment. The application takes English prompts, translates them to SQLite queries using the Groq API (`llama-3.1-8b-instant`), displays the SQL for review or editing, executes it on a sample database, and visualizes the results.

## Stack
- **Backend**: Python 3.11+, FastAPI, SQLite (stdlib `sqlite3`), `python-dotenv`
- **LLM API**: Groq API (`llama-3.1-8b-instant`)
- **Frontend**: Single-file HTML/CSS/JS (vanilla CSS, no npm, no build tools)

---

## Setup & Running Instructions

Follow these exact steps in order to set up and run the engine:

1. `git clone <repo-url>`
2. `cd nl_to_sql_engine/backend`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your `GROQ_API_KEY` inside it
   - Mac/Linux: `cp .env.example .env`
   - Windows: `copy .env.example .env`
5. `python seed.py`
6. `uvicorn main:app --reload`
7. Open `frontend/index.html` in your browser

---

## Database Schema

Three tables with meaningful relationships:

- **customers** — `id`, `name`, `email`, `city`, `created_at`
- **products** — `id`, `name`, `category`, `price`, `stock_qty`
- **orders** — `id`, `customer_id` (FK), `product_id` (FK), `quantity`, `total_price`, `status`, `ordered_at`

---

## Caching Strategy
> Bonus section — addresses repeated query optimisation as requested in the assessment.

To optimize performance and minimize Groq API costs, we can implement a multi-tiered caching strategy. The first tier is a **Prompt-to-SQL cache**, where we map the normalized natural language prompt to its generated SQL query. Since natural language queries vary slightly (e.g., casing, whitespace), we normalize the text before matching. The second tier is a **SQL-to-Results cache**, which maps the SQL query to its JSON execution payload. For implementation, we can use an in-memory cache (like Python's built-in `functools.lru_cache` or a dictionary) for simple single-instance deployments, or Redis for distributed environments.

**Trade-offs**:
1. *Staleness*: Cached results will not reflect live database mutations (INSERT/UPDATE/DELETE). We can mitigate this by invalidating or flushing the cache whenever writes occur, or by setting a short Time-To-Live (TTL).
2. *Schema Drift*: If the database schema changes, prompt-to-SQL caches will yield invalid or outdated queries. The cache must be cleared upon any DDL execution.
3. *Memory Overhead*: Large result sets stored in-memory increase server resource usage; caching should be restricted to small-to-medium datasets or queries with high execution overhead.
