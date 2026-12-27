import json
import pathlib
import subprocess
from typing import Any

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent.parent.parent / "analytics"


class RScriptError(Exception):
    pass


def _call_r(script_name: str, entities: list[dict], relationships: list[dict]) -> Any:
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        raise RScriptError(f"R script not found: {script_path}")
    payload = json.dumps({"entities": entities, "relationships": relationships})
    try:
        result = subprocess.run(  # noqa: PLW1510 — returncode handled below
            ["Rscript", str(script_path)],
            input=payload,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        raise RScriptError("R script timed out after 30 seconds")
    if result.returncode != 0:
        raise RScriptError(result.stderr)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RScriptError(f"R script returned non-JSON stdout: {result.stdout!r}") from exc


def run_risk_scoring(entities: list[dict], relationships: list[dict]) -> list[dict]:
    return _call_r("risk_scoring.R", entities, relationships)


def run_network_analysis(entities: list[dict], relationships: list[dict]) -> dict:
    return _call_r("network_analysis.R", entities, relationships)


def run_anomaly_detection(entities: list[dict], relationships: list[dict]) -> list[dict]:
    return _call_r("anomaly_detection.R", entities, relationships)
