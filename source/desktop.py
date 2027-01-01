"""Write the desktop entry to stdout for this installation."""
from pathlib import Path
import re
import sys

def render(root, *, source=None):
    product = ((source if source is not None else root) / "PRODUCT_NAME").read_text().strip()
    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9]*", product):
        raise ValueError("Invalid product name")
    command = str(root / "run.sh")
    if not root.is_absolute() or any(char in command for char in '\n\r\t"\\$`%'):
        raise ValueError("Move the application to a simple absolute path first")
    return f"""[Desktop Entry]
Type=Application
Name={product} Community
Comment=Open a project in the Community editor
Exec="{command}" %F
Icon={product.lower()}-community
Terminal=false
StartupWMClass={product}Community
StartupNotify=true
Categories=Development;IDE;
Actions=Tour;

[Desktop Action Tour]
Name=Open Offline Tour
Exec="{command}" --tour
"""


if __name__ == "__main__":
    sys.stdout.write(render(Path(__file__).resolve().parents[1]))
