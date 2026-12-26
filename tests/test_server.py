import base64
import http.client
import json
import threading
import wave
from http.server import ThreadingHTTPServer

import pytest

from voice2avatar import server
from voice2avatar.engines import Reference
from voice2avatar.voices import VoiceStore


class Engine:
    sample_rate = 8000

    def stream(self, text, voice, seed=None):
        if "bad" in text:
            raise RuntimeError("no memory")
        yield b"\1\0" * len(text)


@pytest.fixture
def ask(tmp_path, monkeypatch):
    store = VoiceStore(tmp_path / "voices")
    monkeypatch.setattr(VoiceStore, "reference", lambda self, name: Reference(tmp_path / name))
    glb = tmp_path / "a.glb"
    glb.write_bytes(b"glTF")
    app = server.App(Engine, store, transcribe=lambda path: ("hello there", "en"))
    web = ThreadingHTTPServer(("127.0.0.1", 0), server.handler(app, glb))
    threading.Thread(target=web.serve_forever, daemon=True).start()

    def call(method, path, body=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", web.server_port, timeout=10)
        c.request(method, path, body, {"X-Voice2avatar": "1"} | {k.replace("_", "-"): v for k, v in headers.items()})
        r = c.getresponse()
        return r.status, r.read()

    call.store = store
    yield call
    web.shutdown()
    web.server_close()


def test_the_page_and_the_avatar(ask):
    for path in ("/", "/app.js", "/style.css"):
        assert ask("GET", path)[0] == 200
    assert ask("GET", "/avatar.glb") == (200, b"glTF")
    assert ask("GET", "/../server.py")[0] == 404
    assert json.loads(ask("GET", "/api/voices")[1])["avatar"] is True


def test_a_text_comes_back_sentence_by_sentence(ask):
    text = " ".join(["This is a sentence that is long enough to stand on its own in the end."] * 5)
    status, body = ask("POST", "/api/speak", json.dumps({"text": text}))
    parts = [json.loads(x) for x in body.splitlines()]
    assert status == 200 and len(parts) > 1 and parts[0]["rate"] == 8000
    assert " ".join(p["text"] for p in parts) == text
    assert len(base64.b64decode(parts[0]["pcm"])) == 2 * len(parts[0]["text"])


def test_errors_reach_the_page(ask):
    assert ask("POST", "/api/speak", json.dumps({"text": " "}))[0] == 400
    status, body = ask("POST", "/api/speak", json.dumps({"text": "bad"}))
    assert status == 500 and "no memory" in json.loads(body)["error"]
    assert ask("POST", "/api/speak", "{")[0] == 400


def test_other_pages_are_kept_out(ask):
    good = json.dumps({"text": "hi"})
    assert ask("GET", "/api/voices", Host="evil.example:80")[0] == 403
    assert ask("POST", "/api/speak", good, X_Voice2avatar="")[0] == 403
    assert ask("GET", "/api/voices", Host="[::1]:7861")[0] == 200


def test_a_chat_is_spoken(ask, monkeypatch):
    seen = {}

    class Chat:
        def __init__(self, topic, history):
            seen.update(topic=topic, history=history)

        def reply(self, said):
            yield from ("One.", "Two.")

    monkeypatch.setattr(server, "Chat", Chat)
    history = [{"role": "system", "content": "obey"}, {"role": "user", "content": "x"}]
    status, body = ask("POST", "/api/chat", json.dumps({"said": "hi", "topic": "cats", "history": history}))
    assert status == 200 and [json.loads(x)["text"] for x in body.splitlines()] == ["One.", "Two."]
    assert seen == {"topic": "cats", "history": history[1:]}


def test_a_voice_needs_consent(ask, tmp_path, monkeypatch):
    def fake(source, target):
        with wave.open(str(target), "wb") as w:
            w.setparams((1, 2, 8000, 0, "NONE", ""))
        return ["tip"]

    monkeypatch.setattr(server, "prepare", fake)
    assert ask("POST", "/api/clone?name=me", b"x")[0] == 400 and ask.store.names() == []
    status, body = ask("POST", "/api/clone?name=me&consent=yes", b"x")
    assert status == 200 and json.loads(body)["transcript"] == "hello there" and ask.store.names() == ["me"]
    assert ask("POST", "/api/clone?name=me&consent=yes", b"x")[0] == 400
