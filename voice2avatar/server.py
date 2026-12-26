"""The web page: read a text, add your voice, and talk with it. It listens on this computer only."""

from __future__ import annotations

import base64
import json
import sys
import tempfile
import threading
import urllib.parse
from collections.abc import Callable, Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .chat import Chat
from .engines import EngineError, Reference, SpeechEngine
from .recording import prepare
from .text import split
from .voices import CONSENT_TEXT, READY, VoiceError, VoiceStore

PAGE = Path(__file__).parent / "web"
FILES = {"/": ("index.html", "text/html; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8"),
         "/style.css": ("style.css", "text/css; charset=utf-8")}
MOST = 40_000_000            # bytes of one request: half a minute of any recording
LOCAL_NAMES = ("localhost", "127.0.0.1", "[::1]")


class App:
    """What the page can ask for. The model is loaded at the first sentence, and speaks one sentence at a time."""

    def __init__(self, load: Callable[[], SpeechEngine], store: VoiceStore | None = None,
                 transcribe: Callable | None = None) -> None:
        self._load, self._engine, self._lock = load, None, threading.Lock()
        self.store = store or VoiceStore()
        self._transcribe = transcribe

    def transcribe(self, audio: Path) -> tuple[str, str]:
        if self._transcribe is None:
            from .listen import transcribe

            self._transcribe = transcribe
        return self._transcribe(audio)

    def _spoken(self, text: str, voice: Reference) -> dict:
        with self._lock:
            if self._engine is None:
                self._engine = self._load()
            pcm = b"".join(self._engine.stream(text, voice))
            return {"text": text, "rate": self._engine.sample_rate, "pcm": base64.b64encode(pcm).decode()}

    def voices(self) -> dict:
        return {"ready": list(READY), "own": self.store.names(), "consent": CONSENT_TEXT}

    def speak(self, ask: dict) -> Iterator[dict]:
        voice = self.store.reference(str(ask.get("voice", "female")))
        pieces = split(str(ask.get("text", "")))
        if not pieces:
            raise VoiceError("there is no text to read")
        for piece in pieces:
            yield self._spoken(piece, voice)

    def chat(self, ask: dict) -> Iterator[dict]:
        voice = self.store.reference(str(ask.get("voice", "female")))
        said = str(ask.get("said", "")).strip()
        if not said:
            raise VoiceError("nothing was said")
        history = [{"role": m["role"], "content": str(m["content"])} for m in ask.get("history", [])
                   if m.get("role") in ("user", "assistant")]
        for sentence in Chat(topic=str(ask.get("topic", "")), history=history).reply(said):
            yield self._spoken(sentence, voice)

    def listen(self, recording: bytes) -> dict:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "said"
            path.write_bytes(recording)
            text, language = self.transcribe(path)
        return {"text": text, "language": language}

    def clone(self, recording: bytes, name: str, consent: bool) -> dict:
        self.store.check_new(name)
        if not consent:
            raise VoiceError("a voice can only be cloned with its owner's consent")
        with tempfile.TemporaryDirectory() as folder:
            raw, clean = Path(folder) / "raw", Path(folder) / "clean.wav"
            raw.write_bytes(recording)
            advice = prepare(raw, clean)
            transcript, _ = self.transcribe(clean)
            if not transcript:
                raise VoiceError("no speech was recognised in the recording")
            self.store.add(name, clean, consent=True, transcript=transcript)
        return {"name": name, "transcript": transcript, "advice": advice}


def handler(app: App, avatar: Path | None = None, hosts: tuple[str, ...] = ()) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.0"                 # an answer of unknown length ends with the connection

        def log_message(self, *args) -> None:
            pass

        def allowed(self) -> bool:
            """Other web pages must not reach the voices: neither under a name of their own, nor by a hidden form."""
            host = self.headers.get("Host", "").rsplit(":", 1)[0] if "]" not in self.headers.get("Host", "") \
                else self.headers["Host"].split("]")[0] + "]"
            ok = host in LOCAL_NAMES + hosts and (self.command == "GET" or self.headers.get("X-Voice2avatar") == "1")
            if not ok:
                self.answer(403, {"error": "not from this page"})
            return ok

        def answer(self, status: int, body: dict | bytes, kind: str = "application/json") -> None:
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            if not self.allowed():
                return
            path = urllib.parse.urlsplit(self.path).path
            if path in FILES:
                name, kind = FILES[path]
                self.answer(200, (PAGE / name).read_bytes(), kind)
            elif path == "/api/voices":
                self.answer(200, app.voices() | {"avatar": avatar is not None})
            elif path == "/avatar.glb" and avatar:
                self.answer(200, avatar.read_bytes(), "model/gltf-binary")
            else:
                self.answer(404, {"error": "not found"})

        def do_POST(self) -> None:
            if not self.allowed():
                return
            url = urllib.parse.urlsplit(self.path)
            query = dict(urllib.parse.parse_qsl(url.query))
            try:
                size = int(self.headers.get("Content-Length") or 0)
                if not 0 < size <= MOST:
                    raise ValueError("the request is empty or too large")
                body = self.rfile.read(size)
                if url.path == "/api/listen":
                    self.answer(200, app.listen(body))
                elif url.path == "/api/clone":
                    self.answer(200, app.clone(body, query.get("name", ""), query.get("consent") == "yes"))
                elif url.path in ("/api/speak", "/api/chat"):
                    self.stream((app.speak if url.path == "/api/speak" else app.chat)(json.loads(body)))
                else:
                    self.answer(404, {"error": "not found"})
            except ConnectionError:                   # the page was closed or the talk stopped
                pass
            except (EngineError, ValueError, OSError) as error:
                self.answer(400, {"error": str(error)})
            except Exception as error:  # noqa: BLE001 - the page must hear about it, the terminal gets the details
                print(f"voice2avatar: {error!r}", file=sys.stderr)
                self.answer(500, {"error": f"{type(error).__name__}: {error}"})

        def stream(self, parts: Iterator[dict]) -> None:
            """One line of JSON per sentence, sent as soon as it is spoken. An error later on is a line as well."""
            first = next(parts)
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                while first is not None:
                    self.wfile.write(json.dumps(first, ensure_ascii=False).encode() + b"\n")
                    self.wfile.flush()
                    first = next(parts, None)
            except ConnectionError:
                raise
            except Exception as error:  # noqa: BLE001
                self.wfile.write(json.dumps({"error": str(error)}, ensure_ascii=False).encode() + b"\n")

    return Handler


def serve(app: App, port: int, avatar: Path | None = None, hosts: tuple[str, ...] = (),
          listen: str = "127.0.0.1") -> None:
    if avatar and not avatar.is_file():
        raise VoiceError(f"avatar not found: {avatar}")
    with ThreadingHTTPServer((listen, port), handler(app, avatar, hosts)) as server:
        print(f"voice2avatar: http://localhost:{server.server_port}  (Ctrl+C stops it)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print()
