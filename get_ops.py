import subprocess
from pathlib import Path


REPO = "configs"

def git(*args):
    r = subprocess.run(["git", *args], cwd=REPO,
                       capture_output=True, text=True, check=True)
    return r.stdout

def changed_files():
    out = git("status", "--porcelain")
    files = []
    for line in out.splitlines():
        status = line[:2].strip()
        filename = line[3:]
        host = Path(filename).stem 
        files.append((status, filename,host))
    return files

def commit_changes():
    alerts = []
    committed = False
    for status, filename, host in changed_files():
        if status == "??":
            git("add", filename)
            git("commit", "-m", f"baseline: {host}")
            committed = True
        elif status == "M":
            diff = git("diff", "--", filename)
            git("add", filename)
            git("commit", "-m", f"config change: {host}")
            alerts.append((host, diff))
            committed = True
    if committed:
        git("push")
    return alerts

if __name__ == "__main__":
    for host, diff in commit_changes():
        print(f"=== {host} ===")
        print(diff)