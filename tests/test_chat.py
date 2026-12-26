import json

import pytest

from voice2avatar import chat
from voice2avatar.engines import EngineError


def events(*parts):
    return [f'data: {json.dumps({"choices": [{"delta": {"content": p}}]})}\n' for p in parts] + ["data: [DONE]\n"]


def test_sentences_come_while_the_answer_is_written(monkeypatch):
    asked = []

    def fake(url, key, body):
        asked.append(body)
        yield from events("Mer", "haba! Dr. Ay", "şe geldi. Sen nas", "ılsın?")

    monkeypatch.setattr(chat, "lines", fake)
    talk = chat.Chat(topic="kediler", url="http://x", model="m", key="")
    assert list(talk.reply("selam")) == ["Merhaba!", "Dr. Ayşe geldi.", "Sen nasılsın?"]
    assert "kediler" in asked[0]["messages"][0]["content"]
    assert [m["role"] for m in talk.history] == ["user", "assistant"]
    list(talk.reply("iyi"))
    assert [m["role"] for m in asked[1]["messages"]] == ["system", "user", "assistant", "user"]


def test_a_failed_turn_leaves_no_trace(monkeypatch):
    monkeypatch.setattr(chat, "lines", lambda *a: iter(['{"error": {"message": "model not found"}}']))
    talk = chat.Chat(url="http://x", model="m", key="")
    with pytest.raises(EngineError, match="model not found"):
        list(talk.reply("hi"))
    assert talk.history == []


def test_nothing_there_says_what_to_do(monkeypatch):
    monkeypatch.delenv("WSL_DISTRO_NAME", raising=False)
    with pytest.raises(EngineError, match="start Ollama"):
        list(chat.lines("http://127.0.0.1:9/v1", "", {}))
    with pytest.raises(EngineError, match="must start with"):
        list(chat.lines("file:///etc/passwd", "", {}))


def test_the_key_is_not_shown():
    assert "secret" not in repr(chat.Chat(key="secret"))


def test_the_model_always_sees_the_user_first():
    talk = chat.Chat(key="", history=[{"role": r, "content": "x"} for r in ["user", "assistant"] * 15 + ["user"]])
    roles = [m["role"] for m in talk.messages()]
    assert roles[:2] == ["system", "user"] and len(roles) <= chat.KEEP + 1


def test_an_error_inside_the_stream():
    with pytest.raises(EngineError, match="quota"):
        list(chat.words(['data: {"error": {"message": "quota exceeded"}}']))
