# Check if the configuration pulled from the device is valid. If not, raise ValueError.

ERROR_MARKERS = [
    "% Invalid input",
    "% Ambiguous command",
    "% Incomplete command",
    "Command fail",
    "Unknown action",
    "Syntax Error",
]

def validate_output(output: str) -> None:
    """Raise ValueError if the pulled config looks bad."""
    if not output or not output.strip():
        raise ValueError("empty output")

    if len(output.strip()) < 100:
        raise ValueError(f"output too short ({len(output.strip())} chars)")

    for line in output.splitlines()[:5]:  # errors show up at the top
        for marker in ERROR_MARKERS:
            if line.strip().startswith(marker):
                raise ValueError(f"device returned an error: {line.strip()}")
        