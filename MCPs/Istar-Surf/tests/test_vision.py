import io
import types

import pytest
from PIL import Image, ImageDraw, ImageFont

from istar_surf import vision
from istar_surf.vision import (
    Box,
    Line,
    OcrResult,
    VisionError,
    Word,
    find_text,
    ground_text,
    ocr,
)


def make_result(*lines):
    return OcrResult("fake", (200, 100), tuple(lines))


def test_box_geometry():
    box = Box(10, 20, 30, 40)
    assert (box.right, box.bottom, box.area) == (40, 60, 1200)
    assert box.center == (25, 40)


def test_box_relations():
    box = Box(10, 10, 20, 20)
    assert box.contains(Box(12, 12, 5, 5))
    assert box.contains(box)
    assert not box.contains(Box(25, 25, 10, 10))
    assert box.intersects(Box(25, 25, 10, 10))
    assert not box.intersects(Box(30, 10, 10, 10))  # touching edges do not overlap
    assert not box.intersects(Box(0, 0, 5, 5))
    assert box.union(Box(25, 25, 10, 10)) == Box(10, 10, 25, 25)
    assert box.iou(box) == 1.0
    assert box.iou(Box(30, 30, 5, 5)) == 0.0
    quarter = box.iou(Box(10, 10, 20, 10))
    assert quarter == pytest.approx(0.5)


@pytest.mark.parametrize(
    "values",
    [(-1, 0, 1, 1), (0, -1, 1, 1), (0, 0, -1, 1), (0, 0, 1, -1), (0, 0, 1.5, 1), (True, 0, 1, 1)],
)
def test_box_rejects_invalid_coordinates(values):
    with pytest.raises(ValueError):
        Box(*values)


def test_span_validation():
    with pytest.raises(ValueError):
        Word("", Box(0, 0, 1, 1))
    with pytest.raises(ValueError):
        Word("  ", Box(0, 0, 1, 1))
    with pytest.raises(ValueError):
        Word("ok", Box(0, 0, 1, 1), 1.5)
    with pytest.raises(ValueError):
        Line("ok", Box(0, 0, 1, 1), float("nan"))
    with pytest.raises(ValueError):
        OcrResult("fake", (0, 10), ())
    with pytest.raises(ValueError):
        OcrResult("", (10, 10), ())


def test_rect_parsing():
    rect = types.SimpleNamespace(x=-2, y=3, width=10, height=4)
    assert vision._rect(rect) == Box(0, 3, 10, 4)
    assert vision._rect(types.SimpleNamespace(x=0, y=0, width=0, height=4)) is None
    assert vision._rect(None) is None


def test_windows_result_parsing():
    lines = [
        types.SimpleNamespace(
            text="Save changes",
            bounding_rect=types.SimpleNamespace(x=1, y=2, width=50, height=8),
            words=[
                types.SimpleNamespace(
                    text="Save",
                    bounding_rect=types.SimpleNamespace(x=1, y=2, width=20, height=8),
                ),
                types.SimpleNamespace(
                    text="changes",
                    bounding_rect=types.SimpleNamespace(x=22, y=2, width=29, height=8),
                ),
            ],
        ),
        # No line rect: the box falls back to the union of the word boxes.
        types.SimpleNamespace(
            text="OK",
            bounding_rect=None,
            words=[
                types.SimpleNamespace(
                    text="OK",
                    bounding_rect=types.SimpleNamespace(x=5, y=40, width=12, height=9),
                )
            ],
        ),
        types.SimpleNamespace(text="  ", bounding_rect=None, words=[]),
    ]
    result = vision._result_from_windows("windows", (100, 60), lines)
    assert result.engine == "windows"
    assert result.image_size == (100, 60)
    assert result.text == "Save changes\nOK"
    assert result.lines[0].bbox == Box(1, 2, 50, 8)
    assert result.lines[0].confidence is None
    assert result.lines[1].bbox == Box(5, 40, 12, 9)
    assert [word.text for word in result.words] == ["Save", "changes", "OK"]


def test_windows_result_parsing_rejects_malformed_lines():
    with pytest.raises(VisionError):
        vision._result_from_windows("windows", (10, 10), [types.SimpleNamespace()])


def tesseract_data():
    return {
        "text": ["Save", "", "changes", "OK"],
        "conf": ["90", "-1", "50", "-1"],
        "left": ["1", "0", "20", "0"],
        "top": ["2", "0", "2", "30"],
        "width": ["10", "0", "30", "20"],
        "height": ["8", "0", "8", "10"],
        "block_num": ["1", "1", "1", "2"],
        "par_num": ["1", "1", "1", "1"],
        "line_num": ["1", "1", "1", "1"],
    }


def test_tesseract_result_parsing():
    result = vision._result_from_tesseract("tesseract", (100, 50), tesseract_data())
    assert result.text == "Save changes\nOK"
    first, second = result.lines
    assert first.bbox == Box(1, 2, 49, 8)
    assert first.confidence == pytest.approx(0.7)
    assert [word.confidence for word in first.words] == [pytest.approx(0.9), pytest.approx(0.5)]
    assert second.confidence is None
    assert second.words[0].text == "OK"


@pytest.mark.parametrize("mutate", ["missing", "lengths"])
def test_tesseract_result_parsing_rejects_malformed_data(mutate):
    data = tesseract_data()
    if mutate == "missing":
        del data["conf"]
    else:
        data["text"] = data["text"][:-1]
    with pytest.raises(VisionError):
        vision._result_from_tesseract("tesseract", (100, 50), data)


def test_find_text_substring_is_case_and_space_insensitive():
    result = make_result(
        Line("Save   changes", Box(1, 1, 40, 8), 0.5),
        Line("Cancel", Box(1, 20, 30, 8)),
        Line("Save as", Box(1, 40, 30, 8)),
    )
    matches = find_text(result, "SAVE changes")
    assert [match.text for match in matches] == ["Save   changes"]
    assert matches[0].bbox == Box(1, 1, 40, 8)
    assert matches[0].confidence == 0.5


def test_find_text_exact_is_case_sensitive_full_text():
    result = make_result(Line("Save changes", Box(1, 1, 40, 8)))
    assert find_text(result, "Save changes", exact=True)
    assert find_text(result, "save changes", exact=True) == []
    assert find_text(result, "Save", exact=True) == []


def test_find_text_falls_back_to_words_when_no_line_matches():
    result = make_result(
        Line("Dialog title", Box(0, 0, 100, 10), None, (Word("OK", Box(5, 20, 10, 10), 0.8),))
    )
    matches = find_text(result, "ok")
    assert matches[0].text == "OK"
    assert matches[0].bbox == Box(5, 20, 10, 10)
    assert matches[0].confidence == 0.8


@pytest.mark.parametrize("query", ["", "   ", None])
def test_find_text_rejects_invalid_query(query):
    with pytest.raises(ValueError):
        find_text(make_result(Line("OK", Box(0, 0, 10, 10))), query)


def test_open_image_accepts_path_bytes_and_pil(tmp_path):
    image = Image.new("RGB", (10, 12), "white")
    path = tmp_path / "shot.png"
    image.save(path)
    assert vision._open_image(path).size == (10, 12)
    assert vision._open_image(str(path)).size == (10, 12)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    assert vision._open_image(buffer.getvalue()).size == (10, 12)
    assert vision._open_image(image).size == (10, 12)


@pytest.mark.parametrize("source", [b"not an image", 42, "", "missing.png"])
def test_open_image_rejects_unreadable_input(source):
    with pytest.raises(VisionError):
        vision._open_image(source)


class FakeEngine:
    name = "fake"

    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error
        self.sizes = []

    def recognize(self, image):
        self.sizes.append(image.size)
        if self.error is not None:
            raise self.error
        if self.result is None:
            lines = tuple(
                Line(line, Box(0, index * 10, 20, 10)) for index, line in enumerate(["Save"])
            )
            return OcrResult(self.name, image.size, lines)
        return self.result


@pytest.fixture
def fake_engine(monkeypatch):
    engine = FakeEngine()
    monkeypatch.setattr(vision, "_LOADERS", (("fake", lambda: engine),))
    return engine


def test_available_engines_and_ocr_dispatch(fake_engine):
    assert vision.available_engines() == ("fake",)
    image = Image.new("RGB", (30, 20))
    result = ocr(image)
    assert result.engine == "fake"
    assert result.text == "Save"
    assert fake_engine.sizes == [(30, 20)]
    assert ocr(image, engine="fake").text == "Save"


def test_ocr_selection_errors(fake_engine):
    image = Image.new("RGB", (30, 20))
    with pytest.raises(ValueError, match="Unknown"):
        ocr(image, engine="other")
    with pytest.raises(ValueError, match="non-empty"):
        ocr(image, engine="")
    fake_engine.result = "not a result"
    with pytest.raises(VisionError, match="Invalid OCR output"):
        ocr(image)


def test_ocr_without_engines(monkeypatch):
    monkeypatch.setattr(vision, "_LOADERS", (("fake", lambda: None),))
    image = Image.new("RGB", (30, 20))
    assert vision.available_engines() == ()
    with pytest.raises(VisionError, match="No OCR engine"):
        ocr(image)
    with pytest.raises(VisionError, match="unavailable"):
        ocr(image, engine="fake")


def test_ocr_sanitizes_engine_failures(monkeypatch):
    engine = FakeEngine(error=RuntimeError("secret detail"))
    monkeypatch.setattr(vision, "_LOADERS", (("fake", lambda: engine),))
    with pytest.raises(VisionError, match="failed") as exc:
        ocr(Image.new("RGB", (30, 20)))
    assert "secret" not in str(exc.value)


def test_ground_text_uses_first_match(fake_engine):
    image = Image.new("RGB", (30, 20))
    assert ground_text(image, "save").text == "Save"
    assert ground_text(image, "missing") is None


ENGINES = vision.available_engines()


@pytest.mark.skipif(not ENGINES, reason="no OCR engine available")
def test_real_engine_reads_synthetic_text():
    image = Image.new("RGB", (480, 160), "white")
    font = ImageFont.load_default(size=64)
    ImageDraw.Draw(image).text((20, 40), "HELLO WORLD", fill="black", font=font)
    result = ocr(image)
    assert result.engine in ENGINES
    assert result.image_size == (480, 160)
    assert "hello" in result.text.casefold()
    matches = find_text(result, "hello world")
    assert matches
    bbox = matches[0].bbox
    assert bbox.w > 0 and bbox.h > 0
    assert bbox.right <= image.width and bbox.bottom <= image.height
