import os
from dotenv import load_dotenv
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_command
from nornir_utils.plugins.functions import print_result

def get_config(task):
    task.run(
        task=netmiko_send_command,       # what to run
        command_string=task.host["command"],
    )

load_dotenv()
nr = InitNornir(config_file="config.yaml")

nr.inventory.defaults.username = os.getenv("DEVICE_USERNAME")
nr.inventory.defaults.password = os.getenv("DEVICE_PASSWORD")

result = nr.run(task=get_config)  
print_result(result)