# AI Photo Studio

A local photography app built with React, FastAPI and Stable Diffusion XL. Describe a scene, choose the lighting, generate a frame and save the PNG. English scene descriptions are recommended for SDXL. The Ukrainian interface currently passes the scene text through unchanged.

## Develop in GitHub Codespaces

Requires Python 3.10+, Node.js 18+ and npm. Run `bash start.sh` and open port 8000. Brief preparation and the API tests work on CPU. A Codespace without generation dependencies or CUDA shows a status message when generation is requested.

## Generate on Windows with an NVIDIA GPU

Prerequisites: an NVIDIA GPU with a compatible driver, Python 3.12, Node.js 22 with npm, sufficient disk space and internet for the first model download. From the repository root in PowerShell:

1. Create the environment with `py -3.12 -m venv .venv`.
2. Use the [PyTorch installer selector](https://pytorch.org/get-started/locally/) for Windows, Pip and a supported CUDA build. Run its install command using `.\.venv\Scripts\python.exe -m pip` in place of pip.
3. Install the app dependencies and build the interface:

   ~~~powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements-gpu.txt
   npm install
   npm run build
   .\.venv\Scripts\python.exe -m uvicorn studio:app --host 127.0.0.1 --port 8000
   ~~~

4. Open http://127.0.0.1:8000, enter an English scene and select **Згенерувати фото**. The first request downloads the model to the Hugging Face cache. Later requests in the same process reuse the loaded pipeline. Run a single server worker per GPU.

The source release runs in a browser backed by a local server. A standalone Windows installer is a future milestone.

## Layout and tests

- `src/` contains the React form and image preview.
- `studio.py` exposes the API and serves the built interface.
- `photostudio/brief.py` validates scene input and builds the photographic prompt.
- `photostudio/generation.py` loads SDXL on demand and limits the GPU to one generation at a time.
- `tests/` checks API behavior, validation, pipeline reuse, retry and concurrent requests with a test double.

Run `python -m pip install -r requirements-test.txt` and `python -m unittest discover -s tests -v`. GitHub Actions runs these tests and builds the frontend. Run a real generation on a CUDA machine to verify the driver, model download, available memory and output quality.

## Model

[SDXL Base 1.0 model card](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) · [Open RAIL++ license and use restrictions](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md). Model use is subject to these terms. Weights are downloaded separately.


## Generation benchmark

Manual warm benchmark on 2026-11-27, Windows, RTX 4060 Ti 16 GB, SDXL Base 1.0, FP16, 25 steps. The user timed from clicking Generate to seeing the new image, with the pipeline already loaded. The scene was an espresso cup on a cafe windowsill with daylight lighting.

| Mode | Runs (seconds, hand timed) | Median |
| --- | --- | --- |
| Standard, 25 steps | 10, 10, 10 | 10 s |

Detailed mode uses 50 steps with the same model and scheduler. To compare, enter the same prompt, lighting and seed in both modes. An empty seed generates random variations. The 50-step timing and visual improvement have yet to be measured.
