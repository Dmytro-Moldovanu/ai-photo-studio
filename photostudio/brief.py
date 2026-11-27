from enum import Enum
from typing import Annotated

from pydantic import BaseModel, StringConstraints


class Lighting(str, Enum):
    DAY = "Денне світло"
    GOLDEN = "Золота година"
    STUDIO = "Студійне світло"


LIGHTING_PROMPTS = {
    Lighting.DAY: "natural daylight",
    Lighting.GOLDEN: "warm golden hour light",
    Lighting.STUDIO: "soft studio lighting",
}


class PhotoBrief(BaseModel):
    scene: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=800)]
    lighting: Lighting

    def prompt(self) -> str:
        return f"Photograph of {self.scene}, {LIGHTING_PROMPTS[self.lighting]}."
