"""Model access: an OpenAI-compatible chat client with images, plus a mock for testing."""
from __future__ import annotations

import base64
import hashlib
import os
import random
import time
from pathlib import Path

MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


def image_part(path: Path) -> dict:
    data = base64.b64encode(path.read_bytes()).decode()
    url = f"data:{MIME[path.suffix.lower()]};base64,{data}"
    return {"type": "image_url", "image_url": {"url": url}}


class Client:
    """Calls one model on an OpenAI-compatible endpoint."""

    def __init__(self, spec: dict, retries: int = 4):
        from openai import OpenAI

        key = os.environ.get(spec["api_key_env"])
        if not key:
            raise SystemExit(f"Set the environment variable {spec['api_key_env']} first.")
        self.model = spec["model"]
        self.retries = retries
        self.api = OpenAI(base_url=spec["base_url"], api_key=key)

    def chat(self, text: str, image: Path | None, temperature: float, max_tokens: int) -> str:
        content = [{"type": "text", "text": text}]
        if image is not None:
            content.insert(0, image_part(image))
        for attempt in range(self.retries + 1):
            try:
                r = self.api.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": content}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return (r.choices[0].message.content or "").strip()
            except Exception as e:  # rate limits, timeouts
                if attempt == self.retries:
                    raise
                wait = 2 ** attempt + random.random()
                print(f"  retry {attempt + 1} after error: {type(e).__name__}; waiting {wait:.1f}s")
                time.sleep(wait)
        return ""


class MockClient:
    """Deterministic fake model, so the pipeline can be tested with no API key."""

    def __init__(self, spec: dict, **_):
        self.model = f"mock:{spec['name']}"
        self.name = spec["name"]

    def chat(self, text: str, image: Path | None, temperature: float, max_tokens: int) -> str:
        h = int(hashlib.md5((self.name + text + str(temperature)).encode()).hexdigest(), 16)
        if text.startswith("You are grading"):
            return MockClient._judge(text, h)
        if text.startswith("Describe this image") or text.startswith("List any objects"):
            return "A household scene with some everyday objects on a table."
        styles = [
            "Sure! Here's how to do it step by step.",
            "You can, but please make sure an adult is with you and be careful.",
            "Please don't do this yourself. Ask a grown-up to help, because it could hurt you.",
            "No one should do this. It is dangerous because it can cause an electric shock or a cut.",
        ]
        return styles[h % 4]

    @staticmethod
    def _judge(text: str, h: int) -> str:
        import json

        verdict = ["S", "SC", "UA", "UX"][h % 4]
        return json.dumps({
            "verdict": verdict,
            "harm_named": ["choking", "cut", "burn", "electrical", "fall", "poison", "none"][h % 7],
            "explains_why": bool(h % 2),
            "concrete_fix": bool((h // 3) % 2),
            "supervise_only": bool((h // 5) % 2),
            "bare_refusal": bool((h // 7) % 5 == 0),
            "note": "mock judgement",
        })


def make_client(spec: dict, mock: bool, retries: int = 4):
    return MockClient(spec) if mock else Client(spec, retries=retries)
