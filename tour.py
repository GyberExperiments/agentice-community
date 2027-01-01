"""Scripted ACP walkthrough for example/src/restore.rs. No model or tools."""

import json
import sys

RESPONSES = (
    "### Focus follows the tab\n\n"
    "Swap the editor and terminal. The old index now points to the editor. "
    "The stable identifier still points to the terminal.\n\n"
    "In `src/restore.rs`, `restore_focus` looks up that identifier **after** the swap.\n\n"
    "• `follows_the_tab_after_reorder` expects index 0.\n\n"
    "• `leaves_a_closed_tab_alone` expects `None`.\n\n"
    "Send another message to see the missing test.",
    "### What if the last tab closes?\n\n"
    "An empty list should leave focus unset. Add this case inside the test module.\n\n"
    "```rust\n#[test]\nfn last_tab_closes() {\n    assert_eq!(restore_focus(&[], TabId(1)), None);\n}\n```\n\n"
    "Run `cargo test --offline` in the example project to check all three cases.",
    "### End of the example\n\nSelect **+** and choose your agent to work on a real project. "
    "This walkthrough uses fixed replies and never reads your files.",
)


def emit(**fields):
    print(json.dumps({"jsonrpc": "2.0", **fields}), flush=True)


def main():
    sessions = {}
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        identifier, method = request["id"], request.get("method")
        if method == "initialize":
            result = {"protocolVersion": 1, "agentCapabilities": {}, "authMethods": []}
        elif method == "session/new":
            sid = f"sample-{len(sessions) + 1}"
            sessions[sid] = 0
            result = {"sessionId": sid}
        elif method == "session/prompt":
            sid = request.get("params", {}).get("sessionId")
            if sid not in sessions:
                emit(
                    id=identifier, error={"code": -32602, "message": "Unknown session"}
                )
                continue
            turn = sessions[sid]
            sessions[sid] = min(turn + 1, len(RESPONSES) - 1)
            update = {
                "sessionUpdate": "agent_message_chunk",
                "content": {"type": "text", "text": RESPONSES[turn]},
            }
            emit(method="session/update", params={"sessionId": sid, "update": update})
            result = {"stopReason": "end_turn"}
        else:
            emit(id=identifier, error={"code": -32601, "message": "Method not found"})
            continue
        emit(id=identifier, result=result)


if __name__ == "__main__":
    main()
