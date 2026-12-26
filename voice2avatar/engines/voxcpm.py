"""VoxCPM2 on the local GPU. Needs `uv sync --extra local`; the weights (5 GB) are downloaded on first use."""

from __future__ import annotations

import contextlib
import os
import sys
from collections.abc import Iterator

from ..text import split
from . import EngineError, Reference

MODEL = "openbmb/VoxCPM2"
PAUSE_SECONDS = 0.18
CAREFUL, QUICK = 10, 6        # steps per piece of sound: for a file, and for a conversation in real time


class VoxCPMEngine:
    def __init__(self, steps: int = CAREFUL, model: str = MODEL) -> None:
        self.steps = steps
        try:
            # the library prints progress to both streams; the command line keeps stdout for results
            with contextlib.redirect_stdout(sys.stderr):
                import torch
                from voxcpm import VoxCPM

                from .lean import LeanWeights

                source = os.environ.get("VOICE2AVATAR_MODEL", model)
                lean = LeanWeights("cuda", torch.bfloat16) if torch.cuda.is_available() else contextlib.nullcontext()
                with lean:
                    self._model = VoxCPM.from_pretrained(source, load_denoiser=False, optimize=False)
        except ImportError as error:
            raise EngineError(f"VoxCPM2 is not installed ({error}): run `uv sync --extra local`") from error
        self.sample_rate: int = self._model.tts_model.sample_rate

    def stream(self, text: str, voice: Reference, seed: int | None = None) -> Iterator[bytes]:
        import numpy as np
        import torch

        if seed is not None:
            torch.manual_seed(seed)

        clone = {"reference_wav_path": str(voice.audio)}
        if voice.transcript:
            clone |= {"prompt_wav_path": str(voice.audio), "prompt_text": voice.transcript}
        silence = bytes(2 * int(PAUSE_SECONDS * self.sample_rate))
        for i, piece in enumerate(split(text)):
            if i:
                yield silence
            for chunk in self._model.generate_streaming(text=piece, inference_timesteps=self.steps, **clone):
                yield (np.clip(chunk, -1, 1) * 32767).astype("<i2").tobytes()
