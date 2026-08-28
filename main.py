from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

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
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "posts": posts},
    )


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
