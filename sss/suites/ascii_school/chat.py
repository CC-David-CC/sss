"""An ASCII model format projected from a small, typed Responses subset. No executor."""

import json

PAD, BOS, EOM, DEVELOPER, USER, ASSISTANT, CALL, RESULT, END_TURN = range(9)
TOOLS, END_CALL, DOCUMENT = 11, 12, 13
ROLES = {"developer": DEVELOPER, "user": USER, "assistant": ASSISTANT}
CONTROLS = {
    0: "PAD",
    1: "BOS",
    2: "EOM",
    3: "DEVELOPER",
    4: "USER",
    5: "ASSISTANT",
    6: "CALL",
    7: "RESULT",
    8: "END_TURN",
    11: "TOOLS",
    12: "END_CALL",
    13: "DOCUMENT",
}
TEXT = frozenset([9, 10, *range(32, 127)])
VOCAB = 128


def compact(obj):
    return json.dumps(
        obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True
    )


def chars(s):
    b = s.encode("ascii")
    if not TEXT.issuperset(b):
        raise ValueError("Outside the ASCII text alphabet")
    return b


def message(role, text):
    if role not in ROLES or not text:
        raise ValueError("Expected a complete text message")
    kind = "output_text" if role == "assistant" else "input_text"
    return {"type": "message", "role": role, "content": [{"type": kind, "text": text}]}


def text(item):
    assert item["type"] == "message" and len(item["content"]) == 1
    part = item["content"][0]
    assert part["type"] == (
        "output_text" if item["role"] == "assistant" else "input_text"
    )
    assert part["text"]
    return part["text"]


def declaration(name, description, arg, namespace=None):
    f = {
        "type": "function",
        "name": name,
        "description": description,
        "strict": True,
        "parameters": {
            "type": "object",
            "required": [arg],
            "additionalProperties": False,
            "properties": {arg: {"type": "string"}},
        },
    }
    if namespace:
        return {
            "type": "namespace",
            "name": namespace,
            "description": "Weather for a city.",
            "tools": [f],
        }
    return f


LOOK = declaration("read_box", "Read one box by its label.", "label")
WEATHER = declaration(
    "forecast",
    "Find the weather. If there is more than one city, ask which one.",
    "city",
    "mcp__weather",
)


def call(number, name, **args):
    obj = {
        "type": "function_call",
        "call_id": f"c{number}",
        "name": name,
        "arguments": compact(args),
    }
    if name == "forecast":
        obj["namespace"] = "mcp__weather"
    return obj


def output(number, **data):
    return {
        "type": "function_call_output",
        "call_id": f"c{number}",
        "output": compact(data),
    }


def payload(item):
    action = {"name": item["name"], "arguments": json.loads(item["arguments"])}
    if "namespace" in item:
        action["namespace"] = item["namespace"]
    return action


def validate(action, tools):
    if not isinstance(action, dict) or not isinstance(action.get("arguments"), dict):
        raise ValueError("Expected function arguments")
    ns = action.get("namespace")
    if set(action) != {"name", "arguments"} | ({"namespace"} if ns else set()):
        raise ValueError("Unexpected action field")
    for group in tools:
        if ns is None and group == LOOK:
            spec = LOOK
        elif ns == "mcp__weather" and group == WEATHER:
            spec = WEATHER["tools"][0]
        else:
            continue
        arg = spec["parameters"]["required"][0]
        args = action["arguments"]
        if (
            action["name"] == spec["name"]
            and set(args) == {arg}
            and isinstance(args[arg], str)
            and args[arg].strip()
        ):
            chars(args[arg])
            return
    raise ValueError("Function or arguments outside the fixture schema")


def strict_object(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("Duplicate action key")
        out[k] = v
    return out


def parse_turn(token_ids, tools, first_id=1):
    """Convert one completed model answer to typed items. A caller supplies IDs."""
    b = bytes(token_ids)
    if len(b) < 2 or b[-1] != END_TURN or END_TURN in b[:-1]:
        raise ValueError("Incomplete or multiple turns")
    rest = b[:-1]
    if rest[0] != CALL:
        chars(rest.decode("ascii"))
        return [message("assistant", rest.decode("ascii"))]
    actions = []
    while rest:
        if rest[0] != CALL or END_CALL not in rest or len(actions) >= 2:
            raise ValueError("Incomplete or unexpected call")
        end = rest.index(END_CALL)
        obj = json.loads(
            chars(rest[1:end].decode("ascii")), object_pairs_hook=strict_object
        )
        validate(obj, tools)
        item = call(first_id + len(actions), obj["name"], **obj["arguments"])
        if payload(item) != obj:
            raise ValueError("Noncanonical tool namespace")
        actions.append(item)
        rest = rest[end + 1 :]
    return actions


def transcript(row):
    """Return input bytes and a 0/1 label mask. No item ID, skill tag or grade is a feature."""
    ids = bytearray([BOS])
    mask = bytearray([0])

    def add(b, learn=False):
        if isinstance(b, int):
            b = bytes([b])
        elif isinstance(b, str):
            b = chars(b)
        ids.extend(b)
        mask.extend(bytes([int(learn)]) * len(b))

    if "document" in row:
        add(DOCUMENT)
        add(row["document"], True)
        add(END_TURN, True)
        return bytes(ids), bytes(mask)
    tools = row["tools"]
    if tools:
        add(TOOLS)
        add(compact(tools))
        add(EOM)
    items = row["items"]
    pending = {}
    count = 0
    i = 0
    last = "start"
    while i < len(items):
        r = items[i]
        if r["type"] == "message":
            role = r["role"]
            assert not pending and role in ROLES
            if role == "assistant":
                assert last in ("user", "result")
            elif role == "developer":
                assert last == "start"
            else:
                assert last in ("start", "developer", "assistant")
            add(ROLES[role])
            add(text(r), role == "assistant")
            add(END_TURN if role == "assistant" else EOM, role == "assistant")
            last = role
        elif r["type"] == "function_call":
            assert not pending and last in ("user", "result")
            add(ASSISTANT)
            while True:
                count += 1
                assert r["call_id"] == f"c{count}" and r["call_id"] not in pending
                action = payload(r)
                validate(action, tools)
                pending[r["call_id"]] = action
                add(CALL, True)
                add(compact(action), True)
                add(END_CALL, True)
                if i + 1 == len(items) or items[i + 1]["type"] != "function_call":
                    break
                i += 1
                r = items[i]
            assert len(pending) <= 2
            add(END_TURN, True)
            last = "call"
        elif r["type"] == "function_call_output":
            cid = r["call_id"]
            assert cid in pending and last in ("call", "result")
            pending.pop(cid)
            add(RESULT)
            add(compact({"call_id": cid, "output": json.loads(r["output"])}))
            add(EOM)
            last = "result"
        else:
            raise ValueError("Unknown item")
        i += 1
    assert not pending and last == "assistant"
    return bytes(ids), bytes(mask)


def model_steps(row):
    """Yield (request body, expected output items). Replayed results come from fixtures only."""
    items = row["items"]
    i = 0
    while i < len(items):
        a = items[i]
        if a["type"] == "function_call" or a.get("role") == "assistant":
            start = i
            i += 1
            if a["type"] == "function_call":
                while i < len(items) and items[i]["type"] == "function_call":
                    i += 1
            yield (
                {
                    "input": items[:start],
                    "tools": row["tools"],
                    "store": False,
                    "stream": True,
                },
                items[start:i],
            )
        else:
            i += 1


def spans(ids, mask):
    start = None
    for i, flag in enumerate(mask):
        if flag and start is None:
            start = i
        if start is not None and (not flag or i + 1 == len(mask)):
            yield start, ids[start : i + int(flag)]
            start = None
