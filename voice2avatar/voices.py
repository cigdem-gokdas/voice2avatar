"""Voices on this computer. A cloned voice cannot be saved without its owner's consent."""

from __future__ import annotations

import json
import os
import re
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from .engines import Reference

NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
CONSENT_TEXT = "Bu ses bana ait. voice2avatar ile klonlanmasına ve metin okutulmasına izin veriyorum."


class VoiceError(ValueError):
    pass


@dataclass(frozen=True)
class Voice:
    name: str
    audio: str
    transcript: str | None
    consent_text: str
    consent_at: str


def default_root() -> Path:
    if env := os.environ.get("VOICE2AVATAR_HOME"):
        return Path(env) / "voices"
    base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "voice2avatar" / "voices"


class VoiceStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or default_root()

    def _dir(self, name: str) -> Path:
        if not NAME.fullmatch(name):
            raise VoiceError(f"invalid voice name {name!r}: use a-z, 0-9 and '-', at most 40 characters")
        return self.root / name

    def add(self, name: str, recording: Path, *, consent: bool, transcript: str | None = None) -> Voice:
        folder = self._dir(name)
        if not consent:
            raise VoiceError("a voice can only be cloned with its owner's consent")
        if not recording.is_file():
            raise VoiceError(f"recording not found: {recording}")
        if folder.exists():
            raise VoiceError(f"voice {name!r} already exists")
        folder.mkdir(parents=True, mode=0o700)
        audio = "reference" + recording.suffix.lower()
        shutil.copyfile(recording, folder / audio)
        voice = Voice(name, audio, transcript, CONSENT_TEXT, datetime.now(timezone.utc).isoformat(timespec="seconds"))
        (folder / "voice.json").write_text(json.dumps(asdict(voice), ensure_ascii=False, indent=2), encoding="utf-8")
        return voice

    def get(self, name: str) -> Voice:
        try:
            return Voice(**json.loads((self._dir(name) / "voice.json").read_text(encoding="utf-8")))
        except FileNotFoundError:
            raise VoiceError(f"no voice named {name!r}") from None

    def reference(self, name: str) -> Reference:
        voice = self.get(name)
        return Reference(self._dir(name) / voice.audio, voice.transcript)

    def names(self) -> list[str]:
        return sorted(p.parent.name for p in self.root.glob("*/voice.json"))

    def remove(self, name: str) -> None:
        self.get(name)
        shutil.rmtree(self._dir(name))
