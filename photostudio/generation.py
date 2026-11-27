import logging
import os
from io import BytesIO
from threading import Lock

logger = logging.getLogger(__name__)


class GenerationUnavailable(Exception):
    pass


class GenerationBusy(Exception):
    pass


class SdxlGenerator:
    """Keep a single pipeline and bound concurrent GPU work in this process."""

    def __init__(self):
        self._pipeline = None
        self._lock = Lock()

    def _load(self):
        try:
            import torch
            from diffusers import StableDiffusionXLPipeline
        except ImportError as exc:
            raise GenerationUnavailable("Для генерації встанови залежності GPU з README.") from exc
        if not torch.cuda.is_available():
            raise GenerationUnavailable("Для генерації запусти застосунок на ПК з NVIDIA CUDA.")
        return StableDiffusionXLPipeline.from_pretrained(
            os.environ.get("PHOTO_STUDIO_MODEL", "stabilityai/stable-diffusion-xl-base-1.0"),
            torch_dtype=torch.float16,
            variant="fp16",
            use_safetensors=True,
        ).to("cuda")

    def generate(
        self, prompt: str, *, steps: int = 25, seed: int | None = None, realism: bool = False
    ) -> bytes:
        if not self._lock.acquire(blocking=False):
            raise GenerationBusy("Вже генерується інше фото. Спробуй після завершення.")
        try:
            if self._pipeline is None:
                self._pipeline = self._load()
            random_generator = None
            if seed is not None:
                import torch

                random_generator = torch.Generator(device="cuda").manual_seed(seed)
            if realism:
                prompt += " Natural textures, realistic proportions, consistent perspective."
            image = self._pipeline(
                prompt=prompt,
                negative_prompt="fused parts, disconnected parts, warped geometry, CGI render" if realism else None,
                num_inference_steps=steps,
                generator=random_generator,
            ).images[0]
            output = BytesIO()
            image.save(output, format="PNG")
            return output.getvalue()
        except (OSError, RuntimeError) as exc:
            logger.exception("SDXL generation failed")
            raise GenerationUnavailable("Не вдалося запустити модель. Деталі в терміналі.") from exc
        finally:
            self._lock.release()
