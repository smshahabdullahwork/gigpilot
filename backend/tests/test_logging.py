import json
import logging
import sys

from app.logging import JsonFormatter


def _record(exc_info=None) -> logging.LogRecord:
    return logging.LogRecord(
        "gigpilot.test", logging.WARNING, __file__, 1, "hi %s", ("there",), exc_info
    )


def test_json_formatter_emits_one_json_object():
    payload = json.loads(JsonFormatter().format(_record()))
    assert payload["level"] == "WARNING"
    assert payload["logger"] == "gigpilot.test"
    assert payload["message"] == "hi there"
    assert "exc" not in payload


def test_json_formatter_includes_the_traceback():
    try:
        raise RuntimeError("boom")
    except RuntimeError:
        record = _record(sys.exc_info())
    payload = json.loads(JsonFormatter().format(record))
    assert "RuntimeError: boom" in payload["exc"]
