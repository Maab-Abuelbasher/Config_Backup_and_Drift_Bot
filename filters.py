# This is filters to remove noice from the configuration and to redact sensitive information.

import re

# Drop delete line that match the regex pattern from the configuration.

DROP = {

    "cisco_ios": [
        re.compile(r"^Building configuration"),
        re.compile(r"^Current configuration"),
        re.compile(r"^! Last configuration change"),
        re.compile(r"^! NVRAM config last updated"),
        re.compile(r"^ntp clock-period"),
    ],

    "fortinet": [
        re.compile(r"^#conf_file_ver="),
    ],

    "f5_linux": [
        re.compile(r"^\[root@"),
    ],
}

# Replace sensitive information with <redacted> in the configuration.

SUB = {
    "fortinet": [
        (re.compile(r"^(\s*set \S+ ENC ).*$"), r"\1<redacted>"),
    ],
}

TEXT_SUB = {
    "fortinet": [
        (re.compile(r'(set private-key ")[^"]*(")'), r'\1<redacted>\2'),
        (re.compile(r'(set certificate ")[^"]*(")'), r'\1<redacted>\2'),
    ],
}

# Go through the configuration line by line and apply the DROP and SUB regex patterns to clean up the configuration and redact sensitive information.

def clean(platform, text):
    for pattern, repl in TEXT_SUB.get(platform, []):
        text = pattern.sub(repl, text)
    
    out = []
    for line in text.splitlines():
        if any(p.match(line) for p in DROP.get(platform, [])):
            continue
        for pattern, repl in SUB.get(platform, []):
            line = pattern.sub(repl, line)
        out.append(line.rstrip())
    return "\n".join(out) + "\n"