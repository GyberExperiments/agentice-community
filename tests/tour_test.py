import json
from pathlib import Path
import queue
import runpy
import shutil
import tempfile

root = Path(__file__).resolve().parents[1]
Tour = runpy.run_path(str(root / "tour.py"))["Tour"]


class Output:
    def __init__(self):
        self.lines = queue.Queue()

    def write(self, text):
        for line in text.splitlines():
            if line:
                self.lines.put(json.loads(line))

    def flush(self):
        pass


out = Output()
tour = Tour(out, pace=0.01)


def send(method=None, **fields):
    tour.handle({"jsonrpc": "2.0", **({"method": method} if method else {}), **fields})


def until(match):
    seen = []
    while True:
        seen.append(out.lines.get(timeout=5))
        if match(seen[-1]):
            return seen


def prompt(identifier, sid, text):
    content = [{"type": "text", "text": text}]
    send("session/prompt", id=identifier, params={"sessionId": sid, "prompt": content})


def answered(identifier):
    return lambda line: line.get("id") == identifier and "method" not in line


def asks(method):
    return lambda line: line.get("method") == method


with tempfile.TemporaryDirectory() as tmp:
    project = Path(tmp) / "example"
    shutil.copytree(root / "example", project)
    source = project / "src/restore.rs"
    original = source.read_text()

    send("initialize", id=0)
    assert until(answered(0))[-1]["result"]["protocolVersion"] == 1
    for identifier in (1, 2, 3, 4):
        send("session/new", id=identifier, params={"cwd": str(project)})
        sid = until(answered(identifier))[-1]["result"]["sessionId"]
        assert sid == f"sample-{identifier}"

    prompt(10, "sample-1", "no-copy-secret")
    lines = until(answered(10))
    assert lines[-1]["result"]["stopReason"] == "end_turn"
    assert "restore_focus" in str(lines) and "no-copy-secret" not in str(lines)

    prompt(11, "sample-2", "Check the closed tab")
    assert "on purpose" in until(answered(11))[-1]["error"]["message"]

    prompt(12, "sample-3", "Explain the swap")
    assert until(answered(12))[-1]["result"]["stopReason"] == "end_turn"

    # A refused edit never reaches the file.
    prompt(13, "sample-4", "Add the missing test")
    request = until(asks("session/request_permission"))[-1]
    send(id=request["id"], result={"outcome": {"outcome": "selected", "optionId": "reject"}})
    lines = until(answered(13))
    assert not any(asks("fs/write_text_file")(line) for line in lines)

    # A turn stopped while it waits for approval ends, and a late answer is ignored.
    prompt(14, "sample-4", "Add the missing test")
    request = until(asks("session/request_permission"))[-1]
    send("session/cancel", params={"sessionId": "sample-4"})
    assert until(answered(14))[-1]["result"]["stopReason"] == "cancelled"
    send(id=request["id"], result={"outcome": {"outcome": "selected", "optionId": "allow"}})

    prompt(15, "sample-4", "Add the missing test")
    request = until(asks("session/request_permission"))[-1]
    send(id=request["id"], result={"outcome": {"outcome": "selected", "optionId": "allow"}})
    write = until(asks("fs/write_text_file"))[-1]
    assert write["params"]["path"] == str(source) and source.read_text() == original
    edited = write["params"]["content"]
    assert edited.startswith(original.rstrip()[:-1].rstrip()) and "last_tab_closes" in edited
    source.write_text(edited)
    send(id=write["id"], result=None)
    assert until(answered(15))[-1]["result"]["stopReason"] == "end_turn"

    # Another project with a file of the same name stays untouched.
    source.write_text("fn main() {}\n")
    prompt(18, "sample-4", "Add the missing test")
    lines = until(answered(18))
    assert not any(asks("session/request_permission")(line) for line in lines)

    prompt(16, "unknown", "")
    assert until(answered(16))[-1]["error"]["code"] == -32602
    send("unknown", id=17)
    assert until(answered(17))[-1]["error"]["code"] == -32601
print("Running, failed, refused, cancelled and approved turns OK")
