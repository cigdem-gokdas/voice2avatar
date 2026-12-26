import pytest

from voice2avatar.voices import VoiceError, VoiceStore


@pytest.fixture
def recording(tmp_path):
    path = tmp_path / "kayit.WAV"
    path.write_bytes(b"RIFF")
    return path


@pytest.fixture
def store(tmp_path):
    return VoiceStore(tmp_path / "voices")


def test_no_consent_leaves_nothing_behind(store, recording):
    with pytest.raises(VoiceError, match="consent"):
        store.add("cigdem", recording, consent=False)
    assert not store.root.exists()


def test_add_get_remove(store, recording):
    added = store.add("cigdem", recording, consent=True, transcript="Günaydın, nasılsın?")
    assert store.get("cigdem") == added
    assert added.consent_at and added.consent_text
    ref = store.reference("cigdem")
    assert ref.audio.read_bytes() == b"RIFF" and ref.transcript == "Günaydın, nasılsın?"
    assert store.names() == ["cigdem"]
    store.remove("cigdem")
    assert store.names() == [] and recording.exists()


@pytest.mark.parametrize("name", ["../x", "", "Çiğdem", "a/b", "-a", "a" * 41])
def test_bad_names(store, recording, name):
    with pytest.raises(VoiceError, match="invalid"):
        store.add(name, recording, consent=True)


def test_does_not_overwrite(store, recording):
    store.add("ses", recording, consent=True)
    with pytest.raises(VoiceError, match="already"):
        store.add("ses", recording, consent=True)


def test_missing(store, tmp_path):
    with pytest.raises(VoiceError, match="no voice"):
        store.remove("yok")
    with pytest.raises(VoiceError, match="not found"):
        store.add("ses", tmp_path / "yok.wav", consent=True)


def test_a_failed_add_leaves_nothing(tmp_path, monkeypatch):
    from voice2avatar import voices

    (tmp_path / "a.wav").write_bytes(b"x")
    store = voices.VoiceStore(tmp_path / "v")

    def full(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(voices.json, "dumps", full)
    with pytest.raises(OSError):
        store.add("me", tmp_path / "a.wav", consent=True)
    assert list((tmp_path / "v").iterdir()) == []
