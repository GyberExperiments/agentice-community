"""Start the editor in a dedicated data directory. Seed each profile once."""

import json
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent


def state_root(xdg):
    home = Path(xdg) if Path(xdg).is_absolute() else Path.home() / ".local/share"
    if not home.is_absolute():
        raise SystemExit("Expected an absolute home directory")
    return home / "agentice-community"


def prepare(state, args):
    tour = args == ["--tour"]
    if not tour and any(item.startswith("-") for item in args):
        raise SystemExit("Usage: ./run.sh [project or file ...] | ./run.sh --tour")
    data = state / ("tour" if tour else "workspace")
    config = data / "config"
    config.mkdir(parents=True, exist_ok=True)
    extension = data / "extensions/installed/agentice-community"
    if not extension.exists():
        shutil.copytree(ROOT / "extension", extension)
    settings = json.loads((ROOT / "settings.json").read_text())
    keymap = json.loads((ROOT / "keymap.json").read_text())
    if tour:
        example = data / "example"
        if not example.exists():
            shutil.copytree(ROOT / "example", example)
        script = ROOT / "tour.py"
        settings["agent_servers"] = {
            "Offline Tour": {
                "type": "custom",
                "command": sys.executable,
                "args": ["-I", str(script)],
            }
        }
        settings["languages"] = {"Rust": {"enable_language_server": False}}
        keymap[0]["bindings"]["ctrl-k 0"] = [
            "agent::NewExternalAgentThread",
            {"agent": "Offline Tour"},
        ]
        args = [str(example), str(example / "src/restore.rs")]
    for name, value in [("settings", settings), ("keymap", keymap)]:
        try:
            with (config / (name + ".json")).open("x") as output:
                json.dump(value, output, indent=2)
                output.write("\n")
        except FileExistsError:
            pass
    return data, [str(Path(item).absolute()) for item in args]


if __name__ == "__main__":
    os.umask(0o077)
    state = state_root(os.environ.get("XDG_DATA_HOME", ""))
    data, paths = prepare(state.resolve(), sys.argv[1:])
    binary = ROOT / "bin/editor"
    os.execv(binary, [str(binary), "--user-data-dir", str(data), *paths])
