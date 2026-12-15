import re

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