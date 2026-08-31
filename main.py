from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import markdown
from bot_detection import is_human

MODELS_DIR = "posts/"
app = FastAPI(title="mod_nikki_mam")

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
app.mount("/posts", StaticFiles(directory="posts"), name="posts")
templates = Jinja2Templates(directory="frontend/templates")


class Post:
    title: str
    thumbnails: list[str]
    description: str


@app.get("/")
def index(request: Request):
    posts_dict = get_posts()
    post_types = posts_dict.keys()
    text: str
    with open("./intro_note.md") as f:
        text = f.read()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "post_types": post_types,
            "about_text": markdown.markdown(text),
            "posts": posts_dict,
        },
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
    if is_human(request):
        return templates.TemplateResponse("chat.html", {"request": request})
    else:
        return {
            "bot/LLM detected, this chat feature is for humans only.",
        }


def get_posts() -> dict[str, list[Post]]:
    types = {}
    for model_types in os.listdir(MODELS_DIR):
        posts = []
        for models in os.listdir(MODELS_DIR + model_types):
            post = Post()
            thumbnails = os.listdir(
                MODELS_DIR + model_types + "/" + models + "/images/"
            )
            post.thumbnails = [
                "/" + MODELS_DIR + models + "/images/" + t for t in thumbnails
            ]
            try:
                with open(MODELS_DIR + models + "/description.md") as f:
                    posts.description = f.read()
                    posts.title = get_title(posts.description)
                    posts.description.replace(posts.title, "")
            except Exception as e:
                post.title = models
                post.description = ""
                print(f"{models} doesnt have a description, showing only title...")
            posts.append(post)
        types[model_types] = posts
    return types


def get_title(text: str) -> str | None:
    match = re.search(r"^#\s+(.+)$", text, flags=re.MULTILINE)
    return match.group(1).strip() if match else None
