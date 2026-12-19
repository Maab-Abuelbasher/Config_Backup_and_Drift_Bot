# Config Backup and Drift Bot

Pulls running configs from network devices with Nornir and Netmiko, commits each change to a private Git repo, and sends the diff to Telegram.

## Features

- Multi-vendor: Cisco IOS, FortiGate, F5 BIG-IP
- Parallel config pulls with Nornir
- Volatile lines filtered out, so only real changes count as drift
- One Git commit per changed device, pushed to a private GitHub repo
- Telegram alert with the diff (sent as a file if it is too long)
- Secrets masked in alerts
- Separate alert for unreachable devices
- Exit code is non-zero if any device fails

## How it works

1. Nornir connects to each device and runs its show command.
2. The output is validated and filtered, then saved to `configs/<hostname>.cfg`.
3. `git status` finds changed files, and the diff is captured before committing.
4. Each changed device gets its own commit, then everything is pushed once.
5. A Telegram message is sent for each diff, plus one for any unreachable device.

The first run for a device commits a baseline and sends no alert.

## Requirements

- Python 3.10+
- A private GitHub repo for the backups
- A Telegram bot token and chat ID

## Setup

```bash
git clone <this-repo> config-drift-bot
cd config-drift-bot
python3 -m venv .venv
source .venv/bin/activate
pip install nornir nornir-netmiko python-dotenv requests
git clone git@github.com:Maab-Abuelbasher/Config_Backup_and_Drift_Bot.git
```

`configs/` and `.env` are in `.gitignore`.

## Configuration

**Inventory:** add devices in `inventory/hosts.yaml` and set each device's platform and show command in `inventory/groups.yaml`.

| Vendor | Platform | Command |
|---|---|---|
| Cisco | `cisco_ios` | `show running-config` |
| FortiGate | `fortinet` | `show full-configuration` |
| F5 | `f5_linux` | `cat /config/bigip.conf` |

**Secrets:** create `.env` in the project root:

```
<HOST>_USERNAME=
<HOST>_PASSWORD=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

Set one username/password pair per device.

## Usage

```bash
python main.py                      # all devices
python main.py --host <name>        # one device
python main.py --group <group>      # one vendor group
python main.py --no-notify          # skip Telegram
python main.py --no-push            # skip git push
```

## Notes

- Stored configs contain real hashes, so keep the backup repo private.
- Only the diffs sent to Telegram have secrets masked.
- Test on lab devices before production.
