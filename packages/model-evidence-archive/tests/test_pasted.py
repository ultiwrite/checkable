import hashlib
import inspect
import json
from pathlib import Path

import pytest

from src.collector.collector import make_pasted_record, persist_pasted, verify_record


def test_pasted_record_is_not_historical():
    rec = make_pasted_record("an answer pasted from a session", model="some-model", probe_id="p1")
    assert rec["method"] == "pasted"
    assert rec["is_historical"] is False
    assert rec["hash"] == hashlib.sha256(b"an answer pasted from a session").hexdigest()
    assert rec["raw_response"] == "an answer pasted from a session"


def test_pasted_record_cannot_be_made_historical():
    assert "is_historical" not in inspect.signature(make_pasted_record).parameters
    with pytest.raises(TypeError):
        make_pasted_record("text", is_historical=True)  # noqa: the API must refuse this


def test_pasted_record_rejects_empty_text():
    with pytest.raises(ValueError):
        make_pasted_record("")


def test_verify_record_says_pasted_is_not_historical():
    rec = make_pasted_record("pasted text")
    result = verify_record(rec)
    assert result["historical"] is False
    assert result["hash_ok"] == "NOT_APPLICABLE"


def test_verify_record_does_not_promote_a_tampered_pasted_record():
    rec = make_pasted_record("pasted text")
    rec["is_historical"] = True
    result = verify_record(rec)
    assert result["historical"] is False


def test_persist_pasted_writes_a_verifiable_non_historical_file(tmp_path):
    rec = make_pasted_record("pasted text", model="some-model")
    written = persist_pasted([rec], tmp_path)
    assert len(written) == 1
    saved = json.loads(Path(written[0]).read_text())
    assert saved["method"] == "pasted"
    assert verify_record(saved)["historical"] is False


def test_persist_pasted_refuses_records_public(tmp_path):
    rec = make_pasted_record("pasted text")
    with pytest.raises(ValueError):
        persist_pasted([rec], tmp_path / "records" / "public")


def test_persist_pasted_skips_other_methods_and_demotes_tampered_rows(tmp_path):
    fixture_like = {"method": "offline_fixture", "is_historical": False, "raw_response": "x"}
    assert persist_pasted([fixture_like], tmp_path) == []
    tampered = make_pasted_record("pasted text")
    tampered["is_historical"] = True
    assert persist_pasted([tampered], tmp_path) == []
    assert tampered["is_historical"] is False
    assert list(tmp_path.iterdir()) == []
