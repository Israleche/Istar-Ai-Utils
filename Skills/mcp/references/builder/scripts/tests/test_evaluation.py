"""Regression tests for the pure helpers of evaluation.py (MCP builder).

evaluation.py imports the anthropic SDK and its sibling connections module at
load time; neither is available in the hub gate environment. The stubs below
stand in only when the real modules cannot be imported, so the parsing logic
(XML evaluation files, XML content extraction, header/env list parsing) is
tested without the toolchain.
"""

import importlib.util
import sys
import types
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent


def _stub_if_missing(name, **attrs):
    try:
        __import__(name)
    except ImportError:
        module = types.ModuleType(name)
        for key, value in attrs.items():
            setattr(module, key, value)
        sys.modules[name] = module


_stub_if_missing("anthropic", Anthropic=object)
_stub_if_missing("connections", create_connection=lambda *args, **kwargs: None)

SPEC = importlib.util.spec_from_file_location("evaluation", SCRIPTS / "evaluation.py")
E = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(E)


def test_extract_xml_content_returns_last_match_stripped():
    text = "<response>first</response>\nnoise\n<response>  second  </response>"
    assert E.extract_xml_content(text, "response") == "second"
    assert E.extract_xml_content("<a>\nline1\nline2\n</a>", "a") == "line1\nline2"
    assert E.extract_xml_content("nothing here", "response") is None


def test_parse_evaluation_file_reads_qa_pairs(tmp_path: Path):
    doc = tmp_path / "eval.xml"
    doc.write_text(
        "<evaluation>\n"
        "  <qa_pair><question> Q1 </question><answer> A1 </answer></qa_pair>\n"
        "  <qa_pair><question>Q2</question></qa_pair>\n"  # no answer: skipped
        "  <nested><qa_pair><question>Q3</question><answer>A3</answer></qa_pair></nested>\n"
        "</evaluation>"
    )
    assert E.parse_evaluation_file(doc) == [
        {"question": "Q1", "answer": "A1"},
        {"question": "Q3", "answer": "A3"},
    ]


def test_parse_evaluation_file_invalid_xml_returns_empty(tmp_path: Path, capsys):
    bad = tmp_path / "bad.xml"
    bad.write_text("<evaluation><qa_pair></evaluation>")
    assert E.parse_evaluation_file(bad) == []
    assert "Error parsing evaluation file" in capsys.readouterr().out


def test_parse_headers():
    assert E.parse_headers([]) == {}
    assert E.parse_headers(["A: 1", "B:two:three", "malformed"]) == {
        "A": "1",
        "B": "two:three",
    }


def test_parse_env_vars():
    assert E.parse_env_vars([]) == {}
    assert E.parse_env_vars(["K=1", "URL=http://x?a=b", "nope"]) == {
        "K": "1",
        "URL": "http://x?a=b",
    }
