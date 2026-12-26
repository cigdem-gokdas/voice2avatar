import pytest

from voice2avatar.text import sentences, split


def test_short_sentences_stay_together():
    assert split("Merhaba. Nasılsın?") == ["Merhaba. Nasılsın?"]


def test_splits_between_sentences():
    assert split("Bir iki üç. Dört beş altı! Yedi?", limit=20) == ["Bir iki üç.", "Dört beş altı! Yedi?"]


def test_abbreviations_and_dates_do_not_end_a_sentence():
    assert split("Dr. Ayşe geldi. Gitti.", limit=16) == ["Dr. Ayşe geldi.", "Gitti."]
    assert split("29. gün bitti. Oh.", limit=15) == ["29. gün bitti.", "Oh."]


def test_scripts_without_spaces():
    assert split("今天天气很好。我们去公园吧！", limit=8) == ["今天天气很好。", "我们去公园吧！"]


@pytest.mark.parametrize("text", ["a" * 500, "kelime " * 100, "uzun, cümle, " * 60, "你好，" * 200])
def test_nothing_is_lost_or_too_long(text):
    pieces = split(text, limit=50)
    assert max(map(len, pieces)) <= 50
    assert "".join("".join(pieces).split()) == "".join(text.split())


def test_empty():
    assert split(" \n\n ") == []


def test_full_width_marks():
    assert sentences("真的吗？！我不信。") == ["真的吗？！", "我不信。"]
    assert sentences("「你好。」他说。") == ["「你好。」", "他说。"]
    assert split("おはよう！！ ！") == ["おはよう！！ ！"] and split("！ ...") == []
    assert sentences("真的吗？", open_end=True) == ["真的吗？"]


def test_a_long_clause_before_a_full_width_comma():
    pieces = split("字" * 225 + "，然后")
    assert max(map(len, pieces)) <= 220 and "".join(pieces).replace(" ", "") == "字" * 225 + "，然后"
