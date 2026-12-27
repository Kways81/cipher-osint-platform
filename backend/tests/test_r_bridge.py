import json
import subprocess
from unittest.mock import MagicMock, patch

import pytest

from app.services.r_bridge import (
    RScriptError,
    run_anomaly_detection,
    run_network_analysis,
    run_risk_scoring,
)

ENTITIES = [{"id": "abc-123", "name": "Alice", "type": "person", "osint_count": 5, "risk_score": 0.0}]
RELS = [{"entity_a": "abc-123", "entity_b": "def-456", "strength": 0.8}]


def _mock_proc(stdout, returncode=0):
    m = MagicMock()
    m.returncode = returncode
    m.stdout = stdout
    m.stderr = ""
    return m


def test_run_risk_scoring_returns_parsed_list():
    expected = [{"entity_id": "abc-123", "risk_score": 0.65}]
    with patch("app.services.r_bridge.subprocess.run", return_value=_mock_proc(json.dumps(expected))):
        result = run_risk_scoring(ENTITIES, RELS)
    assert result == expected


def test_run_risk_scoring_raises_on_nonzero():
    m = _mock_proc("", returncode=1)
    m.stderr = "Error: package 'jsonlite' not found"
    with patch("app.services.r_bridge.subprocess.run", return_value=m):
        with pytest.raises(RScriptError) as exc:
            run_risk_scoring(ENTITIES, RELS)
    assert "jsonlite" in str(exc.value)


def test_run_network_analysis_returns_dict():
    expected = {"centrality": [], "paths": []}
    with patch("app.services.r_bridge.subprocess.run", return_value=_mock_proc(json.dumps(expected))):
        result = run_network_analysis(ENTITIES, RELS)
    assert "centrality" in result
    assert "paths" in result


def test_run_anomaly_detection_returns_list():
    expected = [{"entity_id": "abc-123", "type": "statistical", "severity": "high", "message": "High risk"}]
    with patch("app.services.r_bridge.subprocess.run", return_value=_mock_proc(json.dumps(expected))):
        result = run_anomaly_detection(ENTITIES, RELS)
    assert result == expected


def test_r_bridge_passes_correct_stdin():
    with patch("app.services.r_bridge.subprocess.run", return_value=_mock_proc("[]")) as mock_run:
        run_risk_scoring(ENTITIES, RELS)
    call_kwargs = mock_run.call_args
    stdin_payload = json.loads(call_kwargs.kwargs["input"])
    assert "entities" in stdin_payload
    assert "relationships" in stdin_payload
    assert stdin_payload["entities"][0]["id"] == "abc-123"


def test_call_r_raises_on_timeout():
    with patch("app.services.r_bridge.subprocess.run", side_effect=subprocess.TimeoutExpired("Rscript", 30)):
        with pytest.raises(RScriptError, match="timed out"):
            run_risk_scoring(ENTITIES, RELS)


def test_call_r_raises_on_bad_json():
    with patch("app.services.r_bridge.subprocess.run", return_value=_mock_proc("Warning: not json")):
        with pytest.raises(RScriptError, match="non-JSON"):
            run_risk_scoring(ENTITIES, RELS)
