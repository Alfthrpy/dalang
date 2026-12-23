import pytest
from dalang.script import Line, check

VOICES = ["F1", "M2"]


def run(*lines, voice="default"):
    return check([Line(**x) for x in lines], voice, VOICES)


def test_text_only_is_enough():
    spoken, warnings = run({"text": "Halo."})
    assert warnings == [] and spoken[0].voice == "default" and spoken[0].pause_ms == 450


@pytest.mark.parametrize("line,part", [
    ({"text": "  "}, "lines[0].text: kosong"),
    ({"text": "a" * 301}, "lines[0].text: 301 karakter"),
    ({"text": "Halo", "voice": "Z9"}, 'lines[0].voice: "Z9" tidak ada. Pakai salah satu: F1, M2'),
    ({"text": "Halo", "pause_after_ms": 5000}, "lines[0].pause_after_ms: 5000 di luar 0-3000"),
    ({"text": "Ayo pergi", "emphasis": ["nanti"]}, 'lines[0].emphasis: "nanti" tidak ada di text'),
])
def test_errors_name_line_field_and_fix(line, part):
    with pytest.raises(ValueError) as error:
        run(line)
    assert part in str(error.value)


def test_too_many_lines():
    with pytest.raises(ValueError, match="1-20 baris"):
        run(*[{"text": "a"}] * 21)


def test_unknown_emotion_becomes_neutral_with_warning():
    spoken, warnings = run({"text": "Halo", "emotion": "kecewa"})
    assert spoken[0].emotion == "netral" and 'lines[0].emotion: "kecewa" tidak dikenal' in warnings[0]


def test_emotion_applies_to_the_quote_not_the_narration():
    spoken, warnings = run({"text": '"Lari!" teriak Raka.', "voice": "M2", "emotion": "panik",
                            "emphasis": ["Lari"]}, voice="F1")
    assert [(s.emotion, s.emphasis) for s in spoken] == [("panik", ("Lari",)), ("netral", ())]
    assert run({"text": "Aduh", "emotion": "khawatir"})[0][0].emotion == "takut"


def test_more_than_two_emphasised_words_is_rejected():
    with pytest.raises(ValueError, match="maksimal 2 kata"):
        run({"text": "a b c", "emphasis": ["a", "b", "c"]})


def test_minor_mistakes_only_warn():
    spoken, warnings = run({"text": "Halo", "pace": "kilat", "mood": "x"})
    assert spoken[0].speed == 1.05 and len(warnings) == 2


def test_narration_around_a_quote_goes_to_the_narrator():
    spoken, _ = run({"text": '"Kakek, lari!" teriak Raka.', "voice": "M2"}, {"text": "Lalu sunyi."}, voice="F1")
    assert [(s.text, s.voice, s.index) for s in spoken] == [
        ('"Kakek, lari!"', "M2", 0), ("teriak Raka.", "F1", 0), ("Lalu sunyi.", "F1", 1)]


def test_plain_dialogue_and_narrator_quotes_are_not_split():
    spoken, _ = run({"text": '"Lari!"', "voice": "M2"}, {"text": 'Dia bilang "lari".'}, voice="F1")
    assert [s.voice for s in spoken] == ["M2", "F1"]
