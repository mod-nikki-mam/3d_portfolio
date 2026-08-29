from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import markdown
import header_detection

MODELS_DIR = "models/"
app = FastAPI(title="mod_nikki_mam")

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
app.mount("/models", StaticFiles(directory="models"), name="models")
templates = Jinja2Templates(directory="frontend/templates")


class Post:
    title: str
    thumbnails: list[str]
    description: str


@app.get("/")
def index(request: Request):
    posts = get_posts()
    text: str
    with open("./intro_note.md") as f:
        text = f.read()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "posts": posts, "about_text": markdown.markdown(text)},
    )


@app.get("/comm_sheet", name="comm_sheet")
def comm_sheet(request: Request):
    sheet: str
    with open("./comm_sheet.md") as f:
        sheet = f.read()
    return templates.TemplateResponse(
        "comm_sheet.html", {"request": request, "text": markdown.markdown(sheet)}
    )


@app.get("/chat", name="chat")
def chat(request: Request):
    if header_detection.is_human(request):
        return templates.TemplateResponse("chat.html", {"request": request})
    else:
        return {
            "bot/LLM detected, this chat feature is for humans only.",
        }


def get_posts() -> list[Post]:
    posts = []
    for model_dir in os.listdir(MODELS_DIR):
        post = Post()
        thumbnails = os.listdir(MODELS_DIR + model_dir + "/images/")
        post.thumbnails = [
            "/" + MODELS_DIR + model_dir + "/images/" + t for t in thumbnails
        ]
        try:
            with open(MODELS_DIR + model_dir + "/description.md") as f:
                posts.description = f.read()
                posts.title = get_title(posts.description)
                posts.description.replace(posts.title, "")
        except Exception as e:
            post.title = model_dir
            post.description = ""
            print(f"{model_dir} doesnt have a description, showing only title...")
        posts.append(post)
    return posts


def get_title(text: str) -> str | None:
    match = re.search(r"^#\s+(.+)$", text, flags=re.MULTILINE)
    return match.group(1).strip() if match else None
