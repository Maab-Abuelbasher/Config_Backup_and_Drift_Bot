import os
from pathlib import Path

def save_config(hostname: str, text: str) -> Path:
    path = Path("configs") / f"{hostname}.cfg"
    tmp = path.with_suffix(".cfg.tmp")
    tmp.write_text(text)
    os.replace(tmp, path)   # atomic: old backup is never half-written
    return path