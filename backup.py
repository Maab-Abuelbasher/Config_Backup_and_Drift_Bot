import os
import html
from dotenv import load_dotenv
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_command
from nornir_utils.plugins.functions import print_result
from validators import validate_output
from config_write import save_config
from filters import clean
from notify import send_diff, send_alert
from git_ops import commit_changes
    

def get_config(task):
    use_timing = task.host.platform == "f5_linux"
    result =task.run(
        task=netmiko_send_command,       
        command_string=task.host["show_cmd"],
        use_timing=use_timing,
        read_timeout=60,
    )
    validate_output(result.result)
    #save_config(task.host.name, result.result)
    save_config(task.host.name, clean(task.host.platform, result.result))

load_dotenv()

nr = InitNornir(config_file="config.yaml")

for name, host in nr.inventory.hosts.items():
    key = name.upper().replace("-", "_").replace(".", "_")
    host.username = os.getenv(f"{key}_USERNAME")
    host.password = os.getenv(f"{key}_PASSWORD")

result = nr.run(task=get_config) 
failed = list(result.failed_hosts.keys())
if failed:
    send_alert("⚠️ <b>Unreachable devices:</b> " + html.escape(", ".join(failed)))

diffs = commit_changes()
for host, diff in diffs:
    if diff:
        send_diff(host, diff)

print_result(result)
