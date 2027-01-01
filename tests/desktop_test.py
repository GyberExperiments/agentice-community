from configparser import ConfigParser
from pathlib import Path
import runpy
import tempfile

root = Path(__file__).resolve().parents[1]
render = runpy.run_path(str(root / "source/desktop.py"))["render"]
with tempfile.TemporaryDirectory() as parent:
    folder = Path(parent) / "User Apps"
    folder.mkdir()
    (folder / "PRODUCT_NAME").write_text("Sample\n")
    config = ConfigParser(interpolation=None)
    config.read_string(render(folder))
    app = config["Desktop Entry"]
    assert app["StartupWMClass"] == "SampleCommunity"
    assert app["Name"] == "Sample Community"
    assert app["Icon"] == "sample-community"
    assert app["Exec"] == f'"{folder}/run.sh" %F'
    assert config["Desktop Action Tour"]["Exec"] == f'"{folder}/run.sh" --tour'
    assert "MimeType" not in app
    fresh = folder / "New location"
    assert not fresh.exists()
    assert f'Exec="{fresh}/run.sh" %F' in render(fresh, source=folder)
    assert not fresh.exists()
    for suffix in ['x"\nExec=', "x%F", "x$HOME", "x\\y"]:
        path = folder / suffix
        path.mkdir()
        (path / "PRODUCT_NAME").write_text("Sample")
        try:
            render(path)
        except ValueError:
            continue
        raise AssertionError("Unexpected path in desktop file")
print("Desktop identity, project paths, tour and field codes OK")
