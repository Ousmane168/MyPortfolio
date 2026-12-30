import json
import os
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
DATA_FILE = BASE_DIR / "data.json"

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

def inject_globals(_: Request) -> dict[str, datetime]:
    return {
        "now": datetime.now()
    }

templates = Jinja2Templates(
    directory=str(TEMPLATES_DIR),
    context_processors=[inject_globals],
)

def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "profile": {"name": "Ousmane", "role": "Engineer", "photo": "", "cv_url": "", "bio": "", "highlights": []},
        "projects": {"completed": [], "in_progress": []},
        "achievements": [],
        "gallery": []
    }

@app.get("/debug")
async def debug():
    return JSONResponse({
        "base_dir": str(BASE_DIR),
        "files_in_root": os.listdir(BASE_DIR) if BASE_DIR.exists() else [],
        "templates_exists": TEMPLATES_DIR.exists(),
        "templates_files": os.listdir(TEMPLATES_DIR) if TEMPLATES_DIR.exists() else [],
        "data_exists": DATA_FILE.exists(),
    })

@app.get("/", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse(request, "about.html", {"data": load_data(), "active": "about"})

@app.get("/projects", response_class=HTMLResponse)
async def projects(request: Request):
    return templates.TemplateResponse(request, "projects.html", {"data": load_data(), "active": "projects"})

@app.get("/achievements", response_class=HTMLResponse)
async def achievements(request: Request):
    return templates.TemplateResponse(request, "achievements.html", {"data": load_data(), "active": "achievements"})

# @app.get("/gallery", response_class=HTMLResponse)
# async def gallery(request: Request):
#     return templates.TemplateResponse(request, "gallery.html", {"data": load_data(), "active": "gallery"})


{
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python",
      "config": {
        "includeFiles": "**"
      }
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "api/index.py"
    }
  ]
}