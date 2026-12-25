import pytest

from voice2avatar import cli


@pytest.mark.parametrize("command", cli.PLANNED)
def test_planned_commands_say_so(command, capsys):
    assert cli.main([command]) == 2
    assert "not implemented yet" in capsys.readouterr().err


def test_voices_empty(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("VOICE2AVATAR_HOME", str(tmp_path))
    assert cli.main(["voices"]) == 0
    assert "no voices yet" in capsys.readouterr().out
