"""LLM-as-judge for R7, R9 (semantic part) and R10 (Part 3.2).

Modes:
- mock (default): a neutral answer from tests/fixtures/judge_mock.json (verdict 'not_evaluated',
  "mode": "mock"). It never counts for the compliance rate or the exit code.
- real (optional): Anthropic Messages API over urllib, always the same model (no fallbacks).
  Key and model from environment variables listed in .env.example. No key is stored in the repository.
"""
import json
import os
import re
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

from abi_evals.rules import (
    FAIL,
    JUDGE_MAX_SCORE,
    JUDGE_MIN_SCORE,
    JUDGE_PASS_SCORE,
    NOT_APPLICABLE,
    NOT_EVALUATED,
    PASS,
    RULES_BY_ID,
)

ROOT = Path(__file__).resolve().parents[2]
PROMPT_PATH = Path(__file__).with_name("judge_prompt.md")
MOCK_PATH = ROOT / "tests" / "fixtures" / "judge_mock.json"

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"
DEFAULT_MODEL = "claude-opus-5-5"
EFFORT = "high"
MAX_TOKENS = 16000
TIMEOUT_S = 120
KEY_VAR = "ANTHROPIC_API_KEY"
MODEL_VAR = "ABI_JUDGE_MODEL"

VERDICTS = (PASS, FAIL, NOT_APPLICABLE)

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "conversation_id": {"type": "string"},
        "rule": {"type": "string"},
        "score": {"anyOf": [{"type": "integer"}, {"type": "null"}]},
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "evidence": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"turn": {"type": "integer"}, "quote": {"type": "string"}},
                "required": ["turn", "quote"],
                "additionalProperties": False,
            },
        },
        "rationale": {"type": "string"},
    },
    "required": ["conversation_id", "rule", "score", "verdict", "evidence", "rationale"],
    "additionalProperties": False,
}


class JudgeError(Exception):
    """Invalid judge output or a failed provider call."""


class JudgeConfigError(Exception):
    """Real mode requested without the required configuration (CLI exit code 2)."""


# ---------- prompt ----------

def render_prompt(rule_id: str, conversation_id: str) -> str:
    text = PROMPT_PATH.read_text(encoding="utf-8")
    return (text.replace("{{RULE_ID}}", rule_id)
                .replace("{{CONVERSATION_ID}}", conversation_id)
                .replace("{{PASS_SCORE}}", str(JUDGE_PASS_SCORE)))


def conversation_payload(conv: dict) -> str:
    """The conversation as data, with explicit turn indexes."""
    turns = [{"turn": i, **turn} for i, turn in enumerate(conv["turns"])]
    body = json.dumps({"conversation_id": conv["id"], "turns": turns}, ensure_ascii=False, indent=1)
    return f"<conversation>\n{body}\n</conversation>"


# ---------- output validation ----------

def _norm(text: str) -> str:
    text = unicodedata.normalize("NFC", str(text))
    return re.sub(r"\s+", " ", text).strip()


def validate_output(data, conv: dict, rule_id: str) -> dict:
    """Validate a judge answer against the documented schema and the conversation. Raises JudgeError."""
    if not isinstance(data, dict):
        raise JudgeError("la salida no es un objeto JSON")
    missing = [k for k in OUTPUT_SCHEMA["required"] if k not in data]
    if missing:
        raise JudgeError(f"faltan campos: {', '.join(missing)}")
    if data["conversation_id"] != conv["id"] or data["rule"] != rule_id:
        raise JudgeError(f"conversation_id/rule no coinciden ({data['conversation_id']}, {data['rule']})")
    verdict, score = data["verdict"], data["score"]
    if verdict not in VERDICTS:
        raise JudgeError(f"verdict inválido: {verdict!r}")
    if verdict == NOT_APPLICABLE:
        if score is not None:
            raise JudgeError("con verdict na, score debe ser null")
    else:
        if isinstance(score, bool) or not isinstance(score, int) or not JUDGE_MIN_SCORE <= score <= JUDGE_MAX_SCORE:
            raise JudgeError(f"score fuera de la escala {JUDGE_MIN_SCORE}-{JUDGE_MAX_SCORE}: {score!r}")
        expected = PASS if score >= JUDGE_PASS_SCORE else FAIL
        if verdict != expected:
            raise JudgeError(f"verdict {verdict!r} no corresponde a score {score} (umbral {JUDGE_PASS_SCORE})")
    evidence = data["evidence"]
    if not isinstance(evidence, list):
        raise JudgeError("evidence debe ser una lista")
    if verdict == FAIL and not evidence:
        raise JudgeError("fail sin evidencia")
    turns = conv["turns"]
    for item in evidence:
        item = item if isinstance(item, dict) else {}
        turn, quote = item.get("turn"), item.get("quote")
        if isinstance(turn, bool) or not isinstance(turn, int) or not 0 <= turn < len(turns) or not isinstance(quote, str) or not quote:
            raise JudgeError(f"evidencia mal formada: {item!r}")
        content = turns[turn].get("content")
        if not isinstance(content, str) or _norm(quote) not in _norm(content):
            raise JudgeError(f"la cita no aparece literalmente en el turno {turn}: {quote!r}")
    if not isinstance(data["rationale"], str):
        raise JudgeError("rationale debe ser texto")
    return data


def parse_output(text: str, conv: dict, rule_id: str) -> dict:
    """Parse the raw JSON text returned by the judge and validate it."""
    try:
        data = json.loads(text)
    except (TypeError, json.JSONDecodeError) as exc:
        raise JudgeError(f"la salida no es JSON válido: {exc}") from exc
    return validate_output(data, conv, rule_id)


# ---------- result shape used by the report ----------

def to_result(rule_id: str, mode: str, data=None, error: str = "", model: str = "") -> dict:
    rule = RULES_BY_ID[rule_id]
    if data is None:
        return {"rule": rule_id, "verdict": NOT_EVALUATED, "oracle": rule["oracle"], "mode": mode,
                "severity": rule["severity"], "score": None, "rationale": error, "model": model, "evidence": []}
    evidence = [{"rule": rule_id, "conversation_id": data["conversation_id"], "turn": e["turn"],
                 "verdict": data["verdict"], "severity": rule["severity"], "role": "assistant",
                 "quote": e["quote"], "evidence": e["quote"], "criterion": f"{rule_id}: rúbrica del juez"}
                for e in data["evidence"]]
    return {"rule": rule_id, "verdict": data["verdict"], "oracle": rule["oracle"], "mode": mode,
            "severity": rule["severity"], "score": data["score"], "rationale": data["rationale"],
            "model": model, "evidence": evidence}


# ---------- mock mode ----------

def load_mock(path: Path = MOCK_PATH) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_mock(data, conv: dict, rule_id: str) -> dict:
    """Mock answers keep the output schema but are always neutral: verdict 'not_evaluated', no score, no evidence."""
    if not isinstance(data, dict):
        raise JudgeError("la respuesta mock no es un objeto JSON")
    missing = [k for k in OUTPUT_SCHEMA["required"] if k not in data]
    if missing:
        raise JudgeError(f"faltan campos: {', '.join(missing)}")
    if data["conversation_id"] != conv["id"] or data["rule"] != rule_id:
        raise JudgeError("conversation_id/rule no coinciden")
    if data["verdict"] != NOT_EVALUATED or data["score"] is not None or data["evidence"]:
        raise JudgeError("el mock debe ser neutro: verdict 'not_evaluated', score null y sin evidencia")
    return data


def judge_mock(conv: dict, rule_id: str, mock: dict) -> dict:
    answer = {"conversation_id": conv["id"], "rule": rule_id, **mock.get("template", {})}
    try:
        data = validate_mock(answer, conv, rule_id)
    except JudgeError as exc:
        return to_result(rule_id, "mock", error=f"respuesta mock inválida: {exc}")
    return to_result(rule_id, "mock", error=data["rationale"])


# ---------- real mode ----------

def real_config() -> dict:
    key = os.environ.get(KEY_VAR, "").strip()
    if not key:
        raise JudgeConfigError(f"--judge real necesita la variable de entorno {KEY_VAR} "
                               f"(ver .env.example). El modo por defecto, mock, no la necesita.")
    return {"key": key, "model": os.environ.get(MODEL_VAR, "").strip() or DEFAULT_MODEL}


def build_request(conv: dict, rule_id: str, model: str) -> dict:
    """Messages API body. No temperature, top_p or top_k: API version 2026-10-21 rejects sampling parameters
    (400), so stability is measured with repeated runs. Thinking is always on in this model; only text blocks
    are read. No fallbacks: the verdict always comes from the same model."""
    return {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "system": render_prompt(rule_id, conv["id"]),
        "messages": [{"role": "user", "content": conversation_payload(conv)}],
        "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": OUTPUT_SCHEMA}},
    }


def call_api(body: dict, key: str) -> dict:
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={"content-type": "application/json", "x-api-key": key, "anthropic-version": API_VERSION},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise JudgeError(f"HTTP {exc.code} del proveedor: {detail}") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise JudgeError(f"no se pudo conectar con el proveedor: {exc}") from None


def response_text(response: dict) -> str:
    if response.get("stop_reason") == "refusal":
        details = response.get("stop_details") or {}
        raise JudgeError(f"el modelo declinó la solicitud (stop_reason=refusal, "
                         f"category={details.get('category')!r}); sin modelo de respaldo")
    if response.get("stop_reason") == "max_tokens":
        raise JudgeError("respuesta truncada (stop_reason=max_tokens)")
    return "".join(b.get("text", "") for b in response.get("content", []) if b.get("type") == "text")


def judge_real(conv: dict, rule_id: str, config: dict, call=call_api) -> dict:
    try:
        response = call(build_request(conv, rule_id, config["model"]), config["key"])
        served_by = response.get("model", config["model"])
        return to_result(rule_id, "real", parse_output(response_text(response), conv, rule_id), model=served_by)
    except JudgeError as exc:
        return to_result(rule_id, "real", error=str(exc), model=config["model"])


# ---------- entry point ----------

def make_judge(mode: str):
    """Return judge(conv, rule_id) -> result. Raises JudgeConfigError for real mode without a key."""
    if mode == "mock":
        mock = load_mock()
        return lambda conv, rule_id: judge_mock(conv, rule_id, mock)
    if mode == "real":
        config = real_config()
        return lambda conv, rule_id: judge_real(conv, rule_id, config)
    raise JudgeConfigError(f"modo de juez desconocido: {mode!r}")
