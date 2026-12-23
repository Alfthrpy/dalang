import pytest

from dalang.brief import Brief
from dalang.script import Line


def test_plain_narration_needs_no_brief():
    Brief().require([Line(text="Malam itu sunyi.")], "F1")


@pytest.mark.parametrize("line", [{"text": '"Lari!" teriaknya.'}, {"text": "Lari!", "voice": "M2"},
                                  {"text": "Lari!", "emotion": "panik"}])
def test_dialogue_is_refused_until_the_user_answered(line):
    brief = Brief()
    with pytest.raises(ValueError, match="tunggu jawabannya"):
        brief.require([Line(**line)], "F1")
    assert brief.set("  ")["tersimpan"] is False and brief.data is None
    brief.set("buat cerita anak, suaranya beda-beda")
    brief.require([Line(**line)], "F1")


def test_asks_only_what_is_missing_and_remembers_characters():
    brief = Brief()
    first = brief.set("untuk cerita anak", purpose="cerita")
    assert len(first["questions"]) == 2
    second = brief.set("yang lucu, kakek suara berat", mood="lucu", characters={"Kakek": "M2"})
    assert "questions" not in second and brief.data["purpose"] == "cerita"
    assert brief.voice_of("Kakek") == "M2" and brief.voice_of("F1") == "F1" and brief.voice_of(None) is None
