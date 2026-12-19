import os
import html
import sys
from dotenv import load_dotenv
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_command
from nornir_utils.plugins.functions import print_result
from validators import validate_output
from config_write import save_config
from filters import clean
from notify import send_diff, send_alert
from git_ops import commit_changes
import argparse
from nornir.core.filter import F

load_dotenv()

# Argparse setup to allow filtering by host or group, and to control notifications and git push behavior
p = argparse.ArgumentParser()
target = p.add_mutually_exclusive_group()
target.add_argument("--host")
target.add_argument("--group")
p.add_argument("--no-notify", action="store_true")
p.add_argument("--no-push", action="store_true")
args = p.parse_args()
    
# Function to retrieve and save the configuration from a device
def get_config(task):
    use_timing = task.host.platform == "f5_linux"
    result =task.run(
        task=netmiko_send_command,       
        command_string=task.host["show_cmd"],
        use_timing=use_timing,
        read_timeout=60,
    )
    validate_output(result.result)
    save_config(task.host.name, clean(task.host.platform, result.result))


nr = InitNornir(config_file="config.yaml")

# Load credentials from environment variables.
for name, host in nr.inventory.hosts.items():
    key = name.upper().replace("-", "_").replace(".", "_")
    host.username = os.getenv(f"{key}_USERNAME")
    host.password = os.getenv(f"{key}_PASSWORD")

# Filter hosts based on command-line arguments. If no hosts match, exit with an error message.
if args.host:
    nr = nr.filter(name=args.host)
elif args.group:
    nr = nr.filter(F(groups__contains=args.group))
if not nr.inventory.hosts:
    print("No matching hosts")
    sys.exit(2)

result = nr.run(task=get_config)
print_result(result)

failed = list(result.failed_hosts.keys())
if failed and not args.no_notify:
    send_alert("⚠️ <b>Unreachable devices:</b> " + html.escape(", ".join(failed)))

diffs = commit_changes(push=not args.no_push)
for host, diff in diffs:
    if diff and not args.no_notify:
        send_diff(host, diff)

sys.exit(1 if failed else 0)