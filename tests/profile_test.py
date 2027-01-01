from pathlib import Path
import json
import runpy
import tempfile

root = Path(__file__).resolve().parents[1]
prepare = runpy.run_path(str(root / "launcher.py"))["prepare"]
with tempfile.TemporaryDirectory() as tmp:
    state = Path(tmp)
    real, paths = prepare(state, [str(root)])
    assert paths == [str(root)]
    settings = real / "config/settings.json"
    assert "agent_servers" not in json.loads(settings.read_text())
    settings.write_text("{}")
    prepare(state, [str(root)])
    assert settings.read_text() == "{}"
    demo, paths = prepare(state, ["--tour"])
    assert real != demo and Path(paths[1]).is_file()
    config = json.loads((demo / "config/settings.json").read_text())
    assert config["agent_servers"]["Offline Tour"]["args"][0] == "-I"
    # In stock Zed the composer takes Alt+Shift+A, the key shown next to Allow.
    keys = json.loads((demo / "config/keymap.json").read_text())
    composer = [item for item in keys if item["context"] == "AcpThread > Editor"]
    assert composer[0]["bindings"]["alt-shift-a"] == "agent::AllowOnce"
    assert config["agent_servers"]["Offline Tour"]["args"][1] == str(root / "tour.py")
    locate = runpy.run_path(str(root / "launcher.py"))["state_root"]
    assert locate("relative") == Path.home() / ".local/share/agentice-community"
    assert locate(tmp) == state / "agentice-community"
    assert not config.get("session", {}).get("trust_all_worktrees")
    assert not (real / "example").exists()
    assert (
        real / "extensions/installed/agentice-community/themes/agentice.json"
    ).exists()
    for flag in ["--user-data-dir", "--help", "--tour"]:
        try:
            prepare(state, [flag, str(root)])
        except SystemExit:
            continue
        raise AssertionError(flag)
print("Profile separation and existing settings OK")
