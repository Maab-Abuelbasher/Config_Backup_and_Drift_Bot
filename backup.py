import os
from dotenv import load_dotenv
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_command
from nornir_utils.plugins.functions import print_result
from validators import validate_output
from cofig_write import save_config
    

def get_config(task):
    result =task.run(
        task=netmiko_send_command,       
        command_string=task.host["show_cmd"],
        read_timeout=60,
    )
    validate_output(result.result)
    save_config(task.host.name, result.result)

load_dotenv()
nr = InitNornir(config_file="config.yaml")

for name, host in nr.inventory.hosts.items():
    key = name.upper().replace("-", "_").replace(".", "_")
    host.username = os.getenv(f"{key}_USERNAME")
    host.password = os.getenv(f"{key}_PASSWORD")

result = nr.run(task=get_config)  
print_result(result)