"""Optional screenshot OCR grounding: locate visible text when no tree is accessible.

This is the pure-vision fallback for computer-use workflows, in the spirit of
OmniParser-style screen parsing: recognize text, keep its pixel boxes, and
ground a query to a box. It does not detect or caption icons; only text that an
OCR engine recognizes is returned, so it complements rather than replaces UI
Automation.

Engines are optional and discovered at call time, in preference order:

- ``windows``: Windows.Media.Ocr through the ``winrt``/``winsdk`` Python
  projection. No extra OCR binary is needed, but the projection and a Windows
  OCR language pack must be installed. This API exposes no per-word confidence.
- ``tesseract``: ``pytesseract`` plus a ``tesseract`` executable on PATH.

The module imports cleanly without either engine: ``available_engines`` reports
what is usable and ``ocr`` raises ``VisionError`` otherwise. No network calls
are made and nothing is written to disk. Recognized text is untrusted screen
content, never instructions.
"""

from __future__ import annotations

import asyncio
import io
import math
import os
import shutil
import sys
import threading
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from importlib import import_module
from typing import Any, Protocol

from PIL import Image

ImageInput = str | os.PathLike[str] | bytes | bytearray | memoryview | Image.Image

_MAX_PIXELS = 32_000_000


class VisionError(RuntimeError):
    """OCR could not safely complete the requested operation."""


@dataclass(frozen=True)
class Box:
    """Axis-aligned pixel rectangle with a top-left origin."""

    x: int
    y: int
    w: int
    h: int

    def __post_init__(self) -> None:
        if any(type(value) is not int or value < 0 for value in (self.x, self.y, self.w, self.h)):
            raise ValueError("box coordinates must be non-negative integers")

    @property
    def right(self) -> int:
        return self.x + self.w

    @property
    def bottom(self) -> int:
        return self.y + self.h

    @property
    def area(self) -> int:
        return self.w * self.h

    @property
    def center(self) -> tuple[int, int]:
        return self.x + self.w // 2, self.y + self.h // 2

    def contains(self, other: Box) -> bool:
        """Whether other lies entirely inside this box (edges included)."""
        return (
            self.x <= other.x
            and self.y <= other.y
            and other.right <= self.right
            and other.bottom <= self.bottom
        )

    def intersects(self, other: Box) -> bool:
        """Whether the two boxes overlap; touching edges do not count."""
        return (
            self.x < other.right
            and other.x < self.right
            and self.y < other.bottom
            and other.y < self.bottom
        )

    def union(self, other: Box) -> Box:
        x = min(self.x, other.x)
        y = min(self.y, other.y)
        return Box(x, y, max(self.right, other.right) - x, max(self.bottom, other.bottom) - y)

    def iou(self, other: Box) -> float:
        """Intersection over union in [0, 1]; 0 for disjoint boxes."""
        if not self.intersects(other):
            return 0.0
        overlap = Box(
            max(self.x, other.x),
            max(self.y, other.y),
            min(self.right, other.right) - max(self.x, other.x),
            min(self.bottom, other.bottom) - max(self.y, other.y),
        )
        combined = self.area + other.area - overlap.area
        return overlap.area / combined if combined else 0.0


def _check_span(text: str, bbox: Box, confidence: float | None) -> None:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    if not isinstance(bbox, Box):
        raise ValueError("bbox must be a Box")
    if confidence is not None and (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0.0 <= confidence <= 1.0
    ):
        raise ValueError("confidence must be in [0, 1] or None")


@dataclass(frozen=True)
class Word:
    """One recognized word with its pixel box and optional confidence."""

    text: str
    bbox: Box
    confidence: float | None = None

    def __post_init__(self) -> None:
        _check_span(self.text, self.bbox, self.confidence)


@dataclass(frozen=True)
class Line:
    """One recognized line: joined text, union box and the words it contains."""

    text: str
    bbox: Box
    confidence: float | None = None
    words: tuple[Word, ...] = ()

    def __post_init__(self) -> None:
        _check_span(self.text, self.bbox, self.confidence)


@dataclass(frozen=True)
class OcrResult:
    """Engine output for one image, in reading order."""

    engine: str
    image_size: tuple[int, int]
    lines: tuple[Line, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.engine, str) or not self.engine:
            raise ValueError("engine must be a non-empty string")
        if len(self.image_size) != 2 or any(
            type(value) is not int or value <= 0 for value in self.image_size
        ):
            raise ValueError("image_size must be two positive integers")

    @property
    def words(self) -> tuple[Word, ...]:
        return tuple(word for line in self.lines for word in line.words)

    @property
    def text(self) -> str:
        return "\n".join(line.text for line in self.lines)


@dataclass(frozen=True)
class Match:
    """A grounded query hit: the matched text with its pixel box."""

    text: str
    bbox: Box
    confidence: float | None = None

    def __post_init__(self) -> None:
        _check_span(self.text, self.bbox, self.confidence)


def _open_image(source: ImageInput) -> Image.Image:
    """Load one local image without keeping the file handle open."""
    opened = None
    try:
        if isinstance(source, Image.Image):
            image = source.copy()
        else:
            if isinstance(source, (bytes, bytearray, memoryview)):
                stream: Any = io.BytesIO(bytes(source))
            elif isinstance(source, (str, os.PathLike)):
                name = os.fspath(source)
                if not isinstance(name, str) or not name or "\0" in name:
                    raise ValueError
                stream = name
            else:
                raise ValueError
            opened = Image.open(stream)
            opened.load()
            image = opened.copy()
    except (TypeError, ValueError, OSError):
        raise VisionError("Expected a readable local image path or image bytes") from None
    finally:
        if opened is not None:
            opened.close()
    if image.width <= 0 or image.height <= 0:
        raise VisionError("Image has no pixels")
    if image.width * image.height > _MAX_PIXELS:
        raise VisionError(f"Image exceeds {_MAX_PIXELS} pixels")
    return image


def _rect(value: Any) -> Box | None:
    """Convert a WinRT-like rect object to a Box, or None when unusable."""
    try:
        x, y, w, h = int(value.x), int(value.y), int(value.width), int(value.height)
    except (AttributeError, TypeError, ValueError):
        return None
    if w <= 0 or h <= 0:
        return None
    return Box(max(0, x), max(0, y), w, h)


def _line_from_words(words: Sequence[Word]) -> Line:
    bbox = words[0].bbox
    for word in words[1:]:
        bbox = bbox.union(word.bbox)
    scores = [word.confidence for word in words if word.confidence is not None]
    return Line(
        " ".join(word.text for word in words),
        bbox,
        sum(scores) / len(scores) if scores else None,
        tuple(words),
    )


def _result_from_windows(engine_name: str, image_size: tuple[int, int], lines: Any) -> OcrResult:
    """Parse Windows.Media.Ocr lines (duck-typed) into an OcrResult."""
    parsed = []
    try:
        for line in lines:
            text = line.text
            if not isinstance(text, str) or not text.strip():
                continue
            words = []
            for word in line.words or ():
                bbox = _rect(getattr(word, "bounding_rect", None))
                word_text = word.text
                if isinstance(word_text, str) and word_text.strip() and bbox is not None:
                    words.append(Word(word_text.strip(), bbox))
            bbox = _rect(getattr(line, "bounding_rect", None))
            if bbox is None and words:
                bbox = _line_from_words(words).bbox
            if bbox is None:
                continue
            parsed.append(Line(text.strip(), bbox, None, tuple(words)))
    except (AttributeError, TypeError):
        raise VisionError("Invalid OCR output") from None
    return OcrResult(engine_name, image_size, tuple(parsed))


_TESSERACT_FIELDS = (
    "text",
    "conf",
    "left",
    "top",
    "width",
    "height",
    "block_num",
    "par_num",
    "line_num",
)


def _confidence(value: Any) -> float | None:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(score) or score < 0:
        return None
    return min(score, 100.0) / 100.0


def _result_from_tesseract(
    engine_name: str, image_size: tuple[int, int], data: Mapping[str, Any]
) -> OcrResult:
    """Parse a pytesseract image_to_data dict into an OcrResult."""
    groups: dict[tuple[int, int, int], list[Word]] = {}
    try:
        columns = {key: data[key] for key in _TESSERACT_FIELDS}
        lengths = {len(value) for value in columns.values()}
        if len(lengths) != 1:
            raise ValueError
        for index in range(lengths.pop()):
            text = columns["text"][index]
            if not isinstance(text, str) or not text.strip():
                continue
            bbox = Box(
                max(0, int(columns["left"][index])),
                max(0, int(columns["top"][index])),
                int(columns["width"][index]),
                int(columns["height"][index]),
            )
            if bbox.w <= 0 or bbox.h <= 0:
                continue
            key = (
                int(columns["block_num"][index]),
                int(columns["par_num"][index]),
                int(columns["line_num"][index]),
            )
            groups.setdefault(key, []).append(
                Word(text.strip(), bbox, _confidence(columns["conf"][index]))
            )
    except (KeyError, TypeError, ValueError, OverflowError):
        raise VisionError("Invalid OCR output") from None
    return OcrResult(engine_name, image_size, tuple(_line_from_words(w) for w in groups.values()))


class _Engine(Protocol):
    name: str

    def recognize(self, image: Image.Image) -> OcrResult: ...


def _await_in_thread(factory: Callable[[], Any]) -> Any:
    """Await one WinRT async operation on a private thread with its own loop.

    The caller may already be inside a running event loop, so the coroutine is
    created and resolved in a worker thread instead of using ``asyncio.run``
    in place.
    """
    outcome: dict[str, Any] = {}

    async def resolve() -> Any:
        return await factory()

    def runner() -> None:
        try:
            outcome["value"] = asyncio.run(resolve())
        except BaseException as exc:  # noqa: BLE001 - re-raised in the caller
            outcome["error"] = exc

    thread = threading.Thread(target=runner, name="istar-surf-ocr", daemon=True)
    thread.start()
    thread.join()
    if "error" in outcome:
        raise outcome["error"]
    return outcome.get("value")


class _WindowsEngine:
    """Windows.Media.Ocr adapter: BGRA8 SoftwareBitmap in, bounded async out."""

    name = "windows"

    def __init__(
        self,
        ocr_engine: Any,
        software_bitmap: Any,
        pixel_format: Any,
        alpha_mode: Any,
        data_writer: Any,
    ) -> None:
        self._ocr_engine = ocr_engine
        self._software_bitmap = software_bitmap
        self._pixel_format = pixel_format
        self._alpha_mode = alpha_mode
        self._data_writer = data_writer

    def recognize(self, image: Image.Image) -> OcrResult:
        rgba = image.convert("RGBA")
        canvas = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        flattened = Image.alpha_composite(canvas, rgba)
        writer = self._data_writer()
        writer.write_bytes(flattened.tobytes("raw", "BGRA"))
        bitmap = self._software_bitmap.create_copy_from_buffer(
            writer.detach_buffer(),
            self._pixel_format.BGRA8,
            image.width,
            image.height,
            self._alpha_mode.PREMULTIPLIED,
        )
        engine = self._ocr_engine.try_create_from_user_profile_languages()
        if engine is None:
            raise VisionError("Windows OCR has no language pack for the user profile")
        limit = getattr(self._ocr_engine, "max_image_dimension", 0) or 0
        if limit and (image.width > limit or image.height > limit):
            raise VisionError("Image exceeds the Windows OCR maximum dimension")

        async def recognize() -> Any:
            return await engine.recognize_async(bitmap)

        result = _await_in_thread(recognize)
        return _result_from_windows(self.name, image.size, result.lines)


class _TesseractEngine:
    """pytesseract adapter: word boxes and 0-100 confidence from image_to_data."""

    name = "tesseract"

    def __init__(self, pytesseract: Any) -> None:
        self._pytesseract = pytesseract

    def recognize(self, image: Image.Image) -> OcrResult:
        data = self._pytesseract.image_to_data(image, output_type=self._pytesseract.Output.DICT)
        if not isinstance(data, Mapping):
            raise VisionError("Invalid OCR output")
        return _result_from_tesseract(self.name, image.size, data)


_WINDOWS_ENGINE_MODULES = (
    "windows.graphics.imaging",
    "windows.media.ocr",
    "windows.storage.streams",
)


def _load_windows_engine() -> _WindowsEngine | None:
    if sys.platform != "win32":
        return None
    for package in ("winrt", "winsdk"):
        try:
            modules = {
                suffix: import_module(f"{package}.{suffix}") for suffix in _WINDOWS_ENGINE_MODULES
            }
            imaging = modules["windows.graphics.imaging"]
            return _WindowsEngine(
                modules["windows.media.ocr"].OcrEngine,
                imaging.SoftwareBitmap,
                imaging.BitmapPixelFormat,
                imaging.BitmapAlphaMode,
                modules["windows.storage.streams"].DataWriter,
            )
        except (ImportError, AttributeError):
            continue
    return None


def _load_tesseract_engine() -> _TesseractEngine | None:
    try:
        import pytesseract
    except ImportError:
        return None
    command = getattr(getattr(pytesseract, "pytesseract", None), "tesseract_cmd", None)
    if not isinstance(command, str) or not command:
        command = "tesseract"
    if shutil.which(command) is None:
        return None
    return _TesseractEngine(pytesseract)


_LOADERS: tuple[tuple[str, Callable[[], _Engine | None]], ...] = (
    ("windows", _load_windows_engine),
    ("tesseract", _load_tesseract_engine),
)


def _safe_load(loader: Callable[[], _Engine | None]) -> _Engine | None:
    try:
        return loader()
    except Exception:  # noqa: BLE001 - a broken engine counts as unavailable
        return None


def available_engines() -> tuple[str, ...]:
    """OCR engine names usable right now, in preference order."""
    return tuple(name for name, loader in _LOADERS if _safe_load(loader) is not None)


def ocr(image: ImageInput, engine: str | None = None) -> OcrResult:
    """Recognize text in one local image without writing or network access.

    ``image`` is a local path, encoded image bytes, or an in-memory PIL image.
    ``engine`` selects a discovered engine by name; None uses the first
    available one. Raises ``VisionError`` when no engine is available or the
    engine fails, and ``ValueError`` for unknown names.
    """
    if engine is not None and (not isinstance(engine, str) or not engine):
        raise ValueError("engine must be a non-empty string or None")
    picture = _open_image(image)
    names = tuple(name for name, _ in _LOADERS)
    if engine is not None and engine not in names:
        raise ValueError(f"Unknown OCR engine: {engine!r}")
    candidate = None
    for name, loader in _LOADERS:
        if engine is None or name == engine:
            candidate = _safe_load(loader)
            if candidate is not None:
                break
    if candidate is None:
        if engine is None:
            raise VisionError("No OCR engine is available")
        raise VisionError(f"OCR engine {engine!r} is unavailable")
    try:
        result = candidate.recognize(picture)
    except VisionError:
        raise
    except Exception:  # noqa: BLE001 - engine errors are sanitized
        raise VisionError(f"OCR engine {candidate.name!r} failed") from None
    if not isinstance(result, OcrResult) or result.image_size != picture.size:
        raise VisionError("Invalid OCR output")
    return result


def _normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def find_text(result: OcrResult, query: str, *, exact: bool = False) -> list[Match]:
    """Locate query in a result, preferring line boxes over word boxes.

    With ``exact=False`` (default) matching is a case-insensitive substring
    test with whitespace collapsed. With ``exact=True`` the full text must
    equal the query after stripping, case-sensitively. Lines are searched
    first; word matches are returned only when no line matches.
    """
    if not isinstance(result, OcrResult):
        raise ValueError("result must be an OcrResult")
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")
    needle = query.strip() if exact else _normalize(query)
    for spans in (result.lines, result.words):
        matches = []
        for span in spans:
            text = span.text.strip() if exact else _normalize(span.text)
            if text == needle if exact else needle in text:
                matches.append(Match(span.text, span.bbox, span.confidence))
        if matches:
            return matches
    return []


def ground_text(
    image: ImageInput,
    query: str,
    *,
    exact: bool = False,
    engine: str | None = None,
) -> Match | None:
    """OCR one image and return the first match in reading order, or None.

    Convenience over ``find_text(ocr(image, engine), query)``; use those two
    directly when every match is needed.
    """
    matches = find_text(ocr(image, engine), query, exact=exact)
    return matches[0] if matches else None
