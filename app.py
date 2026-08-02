import datetime
import math
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import psycopg2
from psycopg2.extras import RealDictCursor

load_dotenv()

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
templates.env.cache = None

DATABASE_URL = os.getenv("DATABASE_URL")

def get_db_connection():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL environment variable is not set!")
    return psycopg2.connect(DATABASE_URL)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, page: int = 1, limit: int = 10):
    try:
        page = max(1, page)

        if limit not in [10, 25, 50, 100]:
            limit = 10

        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT COUNT(*) AS total FROM users;")
        total_students = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM users WHERE stream = 'Computer Science and Engineering';")
        cs_students = cursor.fetchone()["total"]

        cursor.execute("SELECT ROUND(AVG(age), 1) AS avg_age FROM users;")
        avg_age = cursor.fetchone()["avg_age"] or 0.0

        offset = (page - 1) * limit
        total_pages = math.ceil(total_students / limit) if total_students > 0 else 1

        cursor.execute("""
            SELECT student_id, roll_no, first_name, last_name, email, age, date_of_birth, enrollment_year, stream 
            FROM users 
            ORDER BY student_id ASC 
            LIMIT %s OFFSET %s;
        """, (limit, offset))
        
        sample_users = cursor.fetchall()

        for user in sample_users:
            if user.get("date_of_birth"):
                user["date_of_birth"] = str(user["date_of_birth"])

        cursor.close()
        conn.close()

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "total_students": total_students,
                "cs_students": cs_students,
                "avg_age": avg_age,
                "sample_users": sample_users,
                "page": page,
                "total_pages": total_pages,
                "limit": limit
            }
        )

    except Exception as e:
        return HTMLResponse(
            content=f"<div style='font-family:sans-serif; padding:2rem; background:#0f172a; color:#f8fafc; height:100vh;'>"
                    f"<h2 style='color:#ef4444;'>Database Error</h2>"
                    f"<p style='color:#94a3b8; font-family:monospace;'>{str(e)}</p>"
                    f"</div>", 
            status_code=500
        )

@app.api_route("/health", methods=["GET", "HEAD"])
def health(request: Request):
    payload = {
        "status": "ok", 
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }
    if request.method == "HEAD":
        return Response(status_code=200)
    return JSONResponse(content=payload)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)