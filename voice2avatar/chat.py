"""Talk about a topic with a language model: Ollama on this computer, or any service with OpenAI's chat API."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field

from .engines import EngineError
from .text import sentences

LOCAL = "http://localhost:11434/v1"
MODEL = "gemma3:4b"
KEEP = 20                    # messages of the conversation the model still sees
STYLE = (
    "You are having a spoken conversation. Your words are read aloud, so write plain sentences: no lists, no markdown, "
    "no emoji, no stage directions. Keep it to one to three short sentences and leave room for the other person. "
    "Always answer in the language the other person speaks."
)


@dataclass
class Chat:
    topic: str = ""
    url: str = field(default_factory=lambda: os.environ.get("VOICE2AVATAR_LLM_URL", LOCAL))
    model: str = field(default_factory=lambda: os.environ.get("VOICE2AVATAR_LLM_MODEL", MODEL))
    key: str = field(default_factory=lambda: os.environ.get("VOICE2AVATAR_LLM_KEY", ""), repr=False)
    history: list[dict[str, str]] = field(default_factory=list)

    def messages(self) -> list[dict[str, str]]:
        about = f" The conversation is about: {self.topic.strip()}" if self.topic.strip() else ""
        last = self.history[-KEEP:]
        while last and last[0]["role"] != "user":     # some models insist on taking turns, the user first
            last = last[1:]
        return [{"role": "system", "content": STYLE + about}, *last]

    def reply(self, said: str) -> Iterator[str]:
        """The answer, sentence by sentence while it is being written. A failed turn leaves no trace."""
        self.history.append({"role": "user", "content": said})
        whole = ""
        try:
            rest = ""
            for part in words(lines(self.url, self.key, {"model": self.model, "stream": True,
                                                         "messages": self.messages()})):
                whole += part
                rest += part
                *done, rest = sentences(rest, open_end=True)
                yield from done
            if rest.strip():
                yield rest.strip()
            if not whole.strip():
                raise EngineError(f"{self.model} gave no answer")
        finally:
            if whole.strip():
                self.history.append({"role": "assistant", "content": whole.strip()})
            else:
                self.history.pop()


def words(stream: Iterable[str]) -> Iterator[str]:
    """The text in the server's event stream."""
    for line in stream:
        line = line.strip()
        if line.startswith("{"):                      # an error comes as plain JSON
            raise EngineError(f"the language model said: {_error(line)}")
        if not line.startswith("data:") or line == "data: [DONE]":
            continue
        event = json.loads(line[5:])
        if event.get("error"):
            raise EngineError(f"the language model said: {_error(line[5:])}")
        choices = event.get("choices") or [{}]
        if text := (choices[0].get("delta") or {}).get("content"):
            yield text


def _error(body: str) -> str:
    try:
        error = json.loads(body).get("error", body)
        return error.get("message", str(error)) if isinstance(error, dict) else str(error)
    except (ValueError, AttributeError):
        return body[:200]


class _Stay(urllib.request.HTTPRedirectHandler):
    """No redirects: the key must not reach another server."""

    def redirect_request(self, *args):
        return None


def lines(url: str, key: str, body: dict) -> Iterator[str]:
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise EngineError(f"VOICE2AVATAR_LLM_URL must start with http:// or https://, not {url!r}")
    data, head = json.dumps(body).encode(), {"Content-Type": "application/json"}
    if key:
        head["Authorization"] = f"Bearer {key}"
    target = url.rstrip("/") + "/chat/completions"
    try:
        with urllib.request.build_opener(_Stay).open(urllib.request.Request(target, data, head), timeout=300) as answer:
            for line in answer:
                yield line.decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        raise EngineError(f"the language model said: {_error(error.read().decode('utf-8', 'replace'))}") from error
    except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
        # Ollama for Windows cannot be reached from inside WSL, but Windows' own curl can be started there
        if not key and parts.hostname in ("localhost", "127.0.0.1") and "WSL_DISTRO_NAME" in os.environ \
                and (curl := shutil.which("curl.exe")):
            yield from _through_windows(curl, target, data)
            return
        raise EngineError(f"no language model at {url} ({getattr(error, 'reason', error)}): start Ollama, or set "
                          "VOICE2AVATAR_LLM_URL and VOICE2AVATAR_LLM_KEY for an API") from error


def _through_windows(curl: str, target: str, data: bytes) -> Iterator[str]:
    cmd = [curl, "-sN", "-m", "300", "-H", "Content-Type: application/json", "--data-binary", "@-", target]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as run:
        try:
            with contextlib.suppress(BrokenPipeError):          # its exit code says what was wrong
                run.stdin.write(data)
                run.stdin.close()
            for line in run.stdout:
                yield line.decode("utf-8", "replace")
        finally:
            with contextlib.suppress(OSError):
                run.kill()
    if run.returncode == 7:
        raise EngineError("no language model on this computer: start Ollama, or set VOICE2AVATAR_LLM_URL")
