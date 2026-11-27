import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from photostudio.generation import GenerationBusy, GenerationUnavailable, SdxlGenerator
from studio import create_app


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.generator = Mock()
        self.client = TestClient(create_app(self.generator))
        self.addCleanup(self.client.close)
        self.payload = {"scene": "  a bicycle  ", "lighting": "Золота година"}

    def test_generator_receives_trimmed_scene_and_selected_lighting(self):
        self.generator.generate.return_value = b"png-fixture"
        response = self.client.post("/api/images", json=self.payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["content-type"], "image/png")
        self.assertEqual(response.content, b"png-fixture")
        self.generator.generate.assert_called_once_with("Photograph of a bicycle, warm golden hour light.", steps=25, seed=None, realism=False)

    def test_detailed_mode_accepts_fixed_seed(self):
        self.generator.generate.return_value = b"png"
        response = self.client.post("/api/images", json=self.payload | {"steps": 50, "seed": 0, "realism": True})
        self.assertEqual(response.status_code, 200)
        self.generator.generate.assert_called_once_with(
            "Photograph of a bicycle, warm golden hour light.", steps=50, seed=0, realism=True
        )

    def test_invalid_requests_do_not_start_generation(self):
        for change in [{"scene": " "}, {"lighting": "unknown"}, {"scene": "a" * 801}, {"steps": 500}, {"seed": -1}]:
            with self.subTest(change=change):
                response = self.client.post("/api/images", json=self.payload | change)
                self.assertEqual(response.status_code, 422)
        self.generator.generate.assert_not_called()

    def test_backend_failures_reach_client(self):
        for error, status in [(GenerationUnavailable, 503), (GenerationBusy, 409)]:
            self.generator.generate.side_effect = error("details")
            response = self.client.post("/api/images", json=self.payload)
            self.assertEqual(response.status_code, status)
            self.assertEqual(response.json()["detail"], "details")

    def test_existing_brief_endpoint(self):
        response = self.client.post("/api/brief", json=self.payload)
        self.assertEqual(response.json()["description"], "a bicycle\nОсвітлення: Золота година.")


class GeneratorTests(unittest.TestCase):
    def test_retries_after_failed_load_and_reuses_loaded_pipeline(self):
        generator = SdxlGenerator()
        image = Mock()
        image.save.side_effect = lambda stream, format: stream.write(format.encode())
        pipeline = Mock(return_value=SimpleNamespace(images=[image]))
        with patch.object(generator, "_load", side_effect=[GenerationUnavailable(), pipeline]) as load:
            with self.assertRaises(GenerationUnavailable):
                generator.generate("first")
            for prompt in ["second", "third"]:
                self.assertEqual(generator.generate(prompt), b"PNG")
            self.assertEqual(load.call_count, 2)

    def test_detailed_mode_passes_seed_and_step_count_to_pipeline(self):
        generator = SdxlGenerator()
        torch = Mock()
        pipeline = Mock(return_value=SimpleNamespace(images=[Mock()]))
        with patch.dict("sys.modules", {"torch": torch}), patch.object(generator, "_load", return_value=pipeline):
            generator.generate("bicycle", steps=50, seed=42)
        torch.Generator.return_value.manual_seed.assert_called_once_with(42)
        pipeline.assert_called_once_with(
            prompt="bicycle", negative_prompt=None, num_inference_steps=50,
            generator=torch.Generator.return_value.manual_seed.return_value,
        )

    def test_realism_adds_guidance_and_preserves_subject(self):
        generator = SdxlGenerator()
        pipeline = Mock(return_value=SimpleNamespace(images=[Mock()]))
        with patch.object(generator, "_load", return_value=pipeline):
            generator.generate("a ceramic cup", realism=True)
        args = pipeline.call_args.kwargs
        self.assertTrue(args["prompt"].startswith("a ceramic cup"))
        self.assertIn("realistic proportions", args["prompt"])
        self.assertIn("fused parts", args["negative_prompt"])
        self.assertEqual(args["num_inference_steps"], 25)

    def test_overlapping_request_is_rejected(self):
        generator = SdxlGenerator()

        def overlapping_load():
            with self.assertRaises(GenerationBusy):
                generator.generate("another photo")
            raise GenerationUnavailable()

        with patch.object(generator, "_load", side_effect=overlapping_load):
            with self.assertRaises(GenerationUnavailable):
                generator.generate("first photo")
