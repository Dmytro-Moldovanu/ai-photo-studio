from typing import Annotated, Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints


class PhotoBrief(BaseModel):
    scene: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=800)]
    lighting: Literal["Денне світло", "Золота година", "Студійне світло"]


app = FastAPI(title="AI Photo Studio")


@app.post("/api/brief")
def prepare_brief(brief: PhotoBrief):
    return {"description": f"{brief.scene}\nОсвітлення: {brief.lighting}."}


app.mount("/", StaticFiles(directory="dist", html=True), name="studio")
