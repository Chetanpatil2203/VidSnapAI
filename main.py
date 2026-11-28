
from fastapi import FastAPI,Request
from fastapi.templating import Jinja2Templates
from pathlib import Path
from fastapi.staticfiles import StaticFiles


#add satic file


#project Directory
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(
    directory= BASE_DIR/"templates"
)


app = FastAPI(
    title="VidSnapAI",
    description="AI-powered short video generator",
    version="2.0.0"
)

app.mount(
    "/static",
    StaticFiles(
        directory= BASE_DIR/"static"),
        name = "static"
    )



@app.get("/")
async def home(request:Request):
    return templates.TemplateResponse(
        request=request,
        name = "index.html"
    )

@app.get("/create")
async def create(request:Request):
    return templates.TemplateResponse(
        request = request,
        name = "create.html"
    )

@app.get("/gallery")
async def gallery(request:Request):
    return templates.TemplateResponse(
        request=request,
        name = "gallery.html"
    )


