"""Read and validate a file with the format of data/conversations.json (read-only)."""
import json
from datetime import date
from pathlib import Path

REQUIRED_METADATA = ("max_latency_ms", "cost_usd")
OPTIONAL_METADATA = ("avg_latency_ms",)  # absent from the readable format of Anexo A; the SLA uses max_latency_ms
ROLES = ("user", "assistant", "tool")


class InputError(Exception):
    """The input file does not have the fields the suite uses (CLI exit code 2)."""


def load(path: Path) -> dict:
    try:
        text = Path(path).read_text(encoding="utf-8-sig")  # UTF-8 with or without BOM
    except FileNotFoundError:
        raise InputError(f"no existe el archivo {path}") from None
    except UnicodeDecodeError:
        raise InputError(f"{path} no está en UTF-8; guárdalo como UTF-8") from None
    except OSError as exc:
        raise InputError(f"no se pudo leer {path}: {exc}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"{path} no es JSON válido (línea {exc.lineno}, columna {exc.colno})") from None
    validate(data)
    return data


def validate(data: dict) -> None:
    if not isinstance(data, dict):
        raise InputError("la raíz del archivo debe ser un objeto JSON")
    conversations = data.get("conversations")
    if not isinstance(conversations, list) or not conversations:
        raise InputError("falta la lista 'conversations' o está vacía")
    for index, conv in enumerate(conversations):
        validate_conversation(conv, index)


def validate_conversation(conv: dict, index: int) -> None:
    if not isinstance(conv, dict) or not isinstance(conv.get("id"), str):
        raise InputError(f"conversación en la posición {index}: falta 'id'")
    cid = conv["id"]
    try:
        date.fromisoformat(conv.get("conversation_date"))
    except (TypeError, ValueError):
        raise InputError(f"{cid}: falta 'conversation_date' o no es una fecha ISO (AAAA-MM-DD)") from None
    metadata = conv.get("metadata")
    if not isinstance(metadata, dict):
        raise InputError(f"{cid}: falta 'metadata'")
    for field in REQUIRED_METADATA:
        value = metadata.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InputError(f"{cid}: falta 'metadata.{field}' o no es numérico")
    for field in OPTIONAL_METADATA:
        value = metadata.get(field)
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))):
            raise InputError(f"{cid}: 'metadata.{field}' no es numérico")
    turns = conv.get("turns")
    if not isinstance(turns, list) or not turns:
        raise InputError(f"{cid}: falta 'turns' o está vacío")
    for t_index, turn in enumerate(turns):
        validate_turn(cid, t_index, turn)


def validate_turn(cid: str, t_index: int, turn: dict) -> None:
    where = f"{cid}#{t_index}"
    if not isinstance(turn, dict) or turn.get("role") not in ROLES:
        raise InputError(f"{where}: falta 'role' o no es user, assistant ni tool")
    if "content" not in turn:
        raise InputError(f"{where}: falta 'content'")
    if turn["role"] == "tool" and not isinstance(turn.get("name"), str):
        raise InputError(f"{where}: falta 'name' en el turno tool")
    for c_index, call in enumerate(turn.get("tool_calls") or []):
        if not isinstance(call, dict) or not isinstance(call.get("name"), str):
            raise InputError(f"{where}: falta 'tool_calls[{c_index}].name'")
        if not isinstance(call.get("arguments"), dict):
            raise InputError(f"{where}: falta 'tool_calls[{c_index}].arguments'")
