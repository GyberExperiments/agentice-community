import json
import subprocess
import sys
from pathlib import Path

agent = Path(__file__).resolve().parents[1] / "tour.py"
proc = subprocess.run(
    [sys.executable, "-I", str(agent)],
    input="".join(
        json.dumps(dict(jsonrpc="2.0", method=method, id=i, params=params)) + "\n"
        for i, (method, params) in enumerate(
            [
                ("initialize", {}),
                ("session/new", {}),
                (
                    "session/prompt",
                    {
                        "sessionId": "sample-1",
                        "prompt": [dict(type="text", text="no-copy-secret")],
                    },
                ),
                ("session/prompt", {"sessionId": "unknown"}),
                ("unknown", {}),
            ]
        )
    ),
    capture_output=True,
    timeout=5,
    text=True,
    check=True,
)
results = [json.loads(line) for line in proc.stdout.splitlines()]
assert results[0]["result"]["protocolVersion"] == 1
assert results[1]["result"]["sessionId"] == "sample-1"
assert "restore_focus" in proc.stdout and "no-copy-secret" not in proc.stdout
assert results[-3]["result"]["stopReason"] == "end_turn"
assert results[-2]["error"]["code"] == -32602 and results[-1]["error"]["code"] == -32601
print("OK")
