from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles

from photostudio.brief import ImageRequest, PhotoBrief
from photostudio.generation import GenerationBusy, GenerationUnavailable, SdxlGenerator


def create_app(generator=None) -> FastAPI:
    app = FastAPI(title="AI Photo Studio")
    generator = generator if generator is not None else SdxlGenerator()

    @app.post("/api/brief")
    def prepare_brief(brief: PhotoBrief):
        return {"description": f"{brief.scene}\nОсвітлення: {brief.lighting.value}."}

    @app.post("/api/images", response_class=Response,
              responses={200: {"content": {"image/png": {}}}})
    def generate_photo(brief: ImageRequest):
        try:
            image = generator.generate(brief.prompt(), steps=brief.steps, seed=brief.seed, realism=brief.realism)
        except GenerationUnavailable as exc:
            raise HTTPException(503, str(exc)) from exc
        except GenerationBusy as exc:
            raise HTTPException(409, str(exc)) from exc
        return Response(content=image, media_type="image/png")

    dist = Path(__file__).resolve().parent / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True), name="studio")
    return app


app = create_app()
