import datetime
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL Not Found")

def get_db():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) AS total FROM users;")
        total_students = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM users WHERE stream = 'Computer Science and Engineering';")
        cs_students = cursor.fetchone()["total"]

        cursor.execute("SELECT ROUND(AVG(age), 1) AS avg_age FROM users;")
        avg_age = cursor.fetchone()["avg_age"] or 0.0

        cursor.execute("SELECT * FROM users ORDER BY student_id ASC LIMIT 10;")
        sample_users = cursor.fetchall()

        cursor.close()
        conn.close()

        return templates.TemplateResponse("index.html", {
            "request": request,
            "total_students": total_students,
            "cs_students": cs_students,
            "avg_age": avg_age,
            "sample_users": sample_users
        })
    except Exception as e:
        return HTMLResponse(content=f"<h3>Database Connection Error: {str(e)}</h3>", status_code=500)

@app.head("/health")
def health(request: Request):
    return {"status": "ok", "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)