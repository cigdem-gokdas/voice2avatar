import wave

import pytest

from voice2avatar import cli, voices
from voice2avatar.engines import EngineError


class FakeEngine:
    sample_rate = 48_000

    def __init__(self, fail=False):
        self.fail, self.calls = fail, []

    def stream(self, text, voice, seed=None):
        self.calls.append((text, voice, seed))
        yield b"\x01\x00" * 24_000
        if self.fail:
            raise EngineError("out of memory")
        yield b"\x01\x00" * 24_000


@pytest.fixture
def engine(monkeypatch, tmp_path):
    monkeypatch.setenv("VOICE2AVATAR_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(voices, "READY_DIR", tmp_path)
    (tmp_path / "female.txt").write_text("Merhaba.\n", encoding="utf-8")
    fake = FakeEngine()
    monkeypatch.setattr(cli, "load_engine", lambda: fake)
    return fake


def test_a_written_chat_needs_no_speech_model(monkeypatch, capsys):
    import io

    from voice2avatar import chat

    monkeypatch.setattr(chat.Chat, "reply", lambda self, said: iter([f"{self.topic}: {said}"]))
    monkeypatch.setattr("sys.stdin", io.StringIO("merhaba\n\n"))
    assert cli.main(["chat", "kediler", "--silent"]) == 0
    assert "kediler: merhaba" in capsys.readouterr().out


def test_voices_lists_ready_and_own(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("VOICE2AVATAR_HOME", str(tmp_path))
    (tmp_path / "a.wav").write_bytes(b"RIFF")
    voices.VoiceStore().add("cigdem", tmp_path / "a.wav", consent=True)
    assert cli.main(["voices"]) == 0
    assert [line.split()[0] for line in capsys.readouterr().out.splitlines()] == ["female", "male", "cigdem"]


def test_read_writes_a_wav(engine, tmp_path):
    out = tmp_path / "new" / "a.wav"
    assert cli.main(["read", "Günaydın", "-o", str(out), "--seed", "3"]) == 0
    text, reference, seed = engine.calls[0]
    assert (text, reference.transcript, seed) == ("Günaydın", "Merhaba.", 3)
    with wave.open(str(out)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) == (48_000, 1, 2, 48_000)


def test_read_a_file(engine, tmp_path):
    (tmp_path / "t.txt").write_text("\ufeffİyi akşamlar", encoding="utf-8")
    assert cli.main(["read", "-f", str(tmp_path / "t.txt"), "-o", str(tmp_path / "a.wav")]) == 0
    assert engine.calls[0][0] == "İyi akşamlar"


def test_failed_read_keeps_the_old_file(engine, tmp_path, capsys):
    engine.fail = True
    (tmp_path / "a.wav").write_bytes(b"old")
    assert cli.main(["read", "x", "-o", str(tmp_path / "a.wav")]) == 1
    assert "out of memory" in capsys.readouterr().err
    assert (tmp_path / "a.wav").read_bytes() == b"old"
    assert not list(tmp_path.glob("*.part"))


@pytest.mark.parametrize("args", [["read", " "], ["read", "x", "-v", "yok"], ["read", "-f", "/yok.txt"]])
def test_read_refuses(engine, args, capsys):
    assert cli.main(args) == 1
    assert capsys.readouterr().err.startswith("voice2avatar: ")
    assert engine.calls == []


def test_ready_names_are_taken(tmp_path):
    (tmp_path / "a.wav").write_bytes(b"RIFF")
    with pytest.raises(voices.VoiceError, match="ready-made"):
        voices.VoiceStore(tmp_path / "v").add("female", tmp_path / "a.wav", consent=True)
