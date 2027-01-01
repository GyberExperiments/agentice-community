"""Scripted ACP walkthrough for the bundled example. No model, no commands.

Three prompts put three chats in three states, so that "Needs you" has something to show:
  Explain the swap       keeps writing for about a minute
  Check the closed tab   fails on purpose
  Add the missing test   asks before it edits the tour's own copy of the example
Anything else gets a fixed reply.
"""

import json
from pathlib import Path
import sys
import threading

EXAMPLE = Path(__file__).resolve().parent / "example/src/restore.rs"
FOCUS = (
    "### Focus follows the tab\n\n"
    "Swap the editor and terminal. The old index now points to the editor. "
    "The stable identifier still points to the terminal.\n\n"
    "In `src/restore.rs`, `restore_focus` looks up that identifier **after** the swap.\n\n"
    "• `follows_the_tab_after_reorder` expects index 0.\n\n"
    "• `leaves_a_closed_tab_alone` expects `None`.\n\n"
    "Now try *Add the missing test* in a new chat."
)
END = (
    "### End of the example\n\nSelect **+** and choose your agent to work on a real project. "
    "This walkthrough uses fixed replies. It reads and edits only its own copy of the example."
)
STEPS = (
    "### Before the swap\n\n",
    "The editor is at index 0 and the terminal at index 1. ",
    "The terminal has focus, so the stored identifier is `TabId(2)`.\n\n",
    "### The swap\n\n",
    "`tabs.swap(0, 1)` moves the terminal to index 0. ",
    "An index saved earlier would now select the editor.\n\n",
    "### After the swap\n\n",
    "`restore_focus` ignores the old index. ",
    "It walks the new order and compares identifiers.\n\n",
    "The terminal is found at index 0 and keeps the focus.\n\n",
    "### A closed tab\n\n",
    "Its identifier is no longer in the list. ",
    "`position` returns `None`, and the caller decides what to focus.\n\n",
    "### What is still untested\n\n",
    "An empty list, after the last tab closes. ",
    "Ask for the missing test in another chat.",
)
TEST = """
    #[test]
    fn last_tab_closes() {
        assert_eq!(restore_focus(&[], TabId(1)), None);
    }
}
"""
OPTIONS = [
    {"optionId": "allow", "name": "Allow", "kind": "allow_once"},
    {"optionId": "reject", "name": "Reject", "kind": "reject_once"},
]


class Cancelled(Exception):
    pass


class Tour:
    def __init__(self, output, pace=1.0):
        self.output, self.pace = output, pace
        self.lock = threading.Lock()
        self.sessions, self.waiting, self.calls = {}, {}, 0

    def emit(self, **fields):
        with self.lock:
            print(json.dumps({"jsonrpc": "2.0", **fields}), file=self.output, flush=True)

    def update(self, sid, kind, /, **fields):
        update = {"sessionUpdate": kind, **fields}
        self.emit(method="session/update", params={"sessionId": sid, "update": update})

    def say(self, sid, text):
        self.update(sid, "agent_message_chunk", content={"type": "text", "text": text})

    def pause(self, sid, seconds):
        if self.sessions[sid]["cancel"].wait(seconds * self.pace):
            raise Cancelled

    def ask(self, sid, method, **params):
        """Call the editor and wait for its answer or for a cancelled turn."""
        ready = threading.Event()
        with self.lock:
            self.calls += 1
            identifier = f"tour-{self.calls}"
            self.waiting[identifier] = [ready, {}]
        self.emit(id=identifier, method=method, params={"sessionId": sid, **params})
        while not ready.wait(0.1):
            if self.sessions[sid]["cancel"].is_set():
                raise Cancelled
        answer = self.waiting.pop(identifier)[1]
        if "error" in answer:
            raise RuntimeError(answer["error"].get("message", "The editor refused"))
        return answer.get("result") or {}

    def explain(self, sid):
        for step in STEPS:
            self.say(sid, step)
            self.pause(sid, 4)

    def add_test(self, sid):
        path = Path(self.sessions[sid]["cwd"]) / "src/restore.rs"
        before = path.read_text() if path.is_file() else ""
        if "fn last_tab_closes" in before:
            return self.say(sid, "The test is already in `src/restore.rs`.")
        if before != EXAMPLE.read_text():
            return self.say(sid, "This step works only in the unchanged example that comes with the tour.")
        after = before.rstrip().removesuffix("}").rstrip() + "\n" + TEST
        self.say(sid, "Nothing covers an empty list. I would add one test to `src/restore.rs`.\n\n")
        self.pause(sid, 9)
        call = {
            "toolCallId": f"{sid}-edit",
            "title": "Add last_tab_closes to src/restore.rs",
            "kind": "edit",
            "status": "pending",
            "locations": [{"path": str(path)}],
            "content": [{"type": "diff", "path": str(path), "oldText": before, "newText": after}],
        }
        self.update(sid, "tool_call", **call)
        answer = self.ask(sid, "session/request_permission", toolCall=call, options=OPTIONS)
        chosen = answer.get("outcome", {})
        if chosen.get("optionId") != "allow":
            self.update(sid, "tool_call_update", toolCallId=call["toolCallId"], status="failed")
            return self.say(sid, "Left the file as it was.")
        self.ask(sid, "fs/write_text_file", path=str(path), content=after)
        self.update(sid, "tool_call_update", toolCallId=call["toolCallId"], status="completed")
        self.say(sid, "Added. Press **Ctrl+K**, then **3** to review the change.")

    def turn(self, identifier, sid, text):
        session, text = self.sessions[sid], text.casefold()
        try:
            if "explain the swap" in text:
                self.explain(sid)
            elif "closed tab" in text:
                self.say(sid, "Looking for the tab in the list.\n\n")
                self.pause(sid, 4)
                raise RuntimeError("Scripted failure. The tour stops this chat on purpose.")
            elif "missing test" in text:
                self.add_test(sid)
            else:
                self.say(sid, END if session["turns"] else FOCUS)
            session["turns"] += 1
            self.emit(id=identifier, result={"stopReason": "end_turn"})
        except Cancelled:
            self.emit(id=identifier, result={"stopReason": "cancelled"})
        except (OSError, RuntimeError) as error:
            self.emit(id=identifier, error={"code": -32603, "message": str(error)})

    def handle(self, message):
        identifier, method = message.get("id"), message.get("method")
        params = message.get("params") or {}
        sid = params.get("sessionId")
        if method is None:
            if identifier in self.waiting:
                ready, answer = self.waiting[identifier]
                answer.update(message)
                ready.set()
        elif method == "session/cancel":
            if sid in self.sessions:
                self.sessions[sid]["cancel"].set()
        elif identifier is None:
            return
        elif method == "initialize":
            result = {"protocolVersion": 1, "agentCapabilities": {}, "authMethods": []}
            self.emit(id=identifier, result=result)
        elif method == "session/new":
            sid = f"sample-{len(self.sessions) + 1}"
            self.sessions[sid] = {
                "cwd": params.get("cwd", "."),
                "turns": 0,
                "cancel": threading.Event(),
            }
            self.emit(id=identifier, result={"sessionId": sid})
        elif method != "session/prompt":
            self.emit(id=identifier, error={"code": -32601, "message": "Method not found"})
        elif sid not in self.sessions:
            self.emit(id=identifier, error={"code": -32602, "message": "Unknown session"})
        else:
            self.sessions[sid]["cancel"].clear()
            text = " ".join(part.get("text", "") for part in params.get("prompt", []))
            threading.Thread(
                target=self.turn, args=(identifier, sid, text), daemon=True
            ).start()


if __name__ == "__main__":
    tour = Tour(sys.stdout)
    for line in sys.stdin:
        tour.handle(json.loads(line))
