#!/bin/bash
# Run from the management Mac. No tender analysis, scheduled task or SMTP send.
set -eu
tim_ssh() {
    ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 winad-tim "$@"
}
# Match the interpreter selection in C:\TenderBot\run_tenderbot.bat.
venv=$(tim_ssh 'powershell.exe -NoProfile -NonInteractive -Command "if (Test-Path C:\TenderBot\venv\Scripts\python.exe) { Write-Output venv } elseif (Test-Path C:\TenderBot\.venv\Scripts\python.exe) { Write-Output .venv }"' </dev/null)
venv=${venv%$'\r'}
case "$venv" in
    venv|.venv) ;;
    *) echo "Could not identify the TenderBot virtual environment on TIM." >&2; exit 1 ;;
esac
tim_ssh "C:\\TenderBot\\$venv\\Scripts\\python.exe -X utf8 -" <<'PYTHON'
import os
import re
import socket
from io import StringIO
from pathlib import Path

from dotenv import dotenv_values
from openai import OpenAI

if socket.gethostname().split('.')[0].upper() != "TIM":
    raise SystemExit("Unexpected host. No change.")
path = Path(r"C:\TenderBot\.env")
target = "gpt-6.2-sol"
original = path.read_bytes()
source = original.decode("utf-8")
if source.startswith("\ufeff"):
    raise SystemExit("Unexpected .env encoding. No change.")
if os.getenv("GPT_MODEL", target) != target or os.getenv("GPT_FALLBACK_MODEL"):
    raise SystemExit("An inherited model setting overrides .env. No change.")

# Keep all other lines, comments, and CRLF endings intact.
updated = source
for key, value in (("GPT_MODEL", target), ("GPT_FALLBACK_MODEL", '""')):
    pattern = rf"""(?m)^([ \t]*(?:export[ \t]+)?{key}[ \t]*=[ \t]*)(?:"[^"\r\n]*"|'[^'\r\n]*'|[^ \t\r\n#'"]*)([ \t]*(?:#[^\r\n]*)?\r?)$"""
    updated, count = re.subn(pattern, rf'\g<1>{value}\g<2>', updated)
    if count > 1 or (key == "GPT_MODEL" and not count):
        raise SystemExit(f"Unexpected {key} entry. No change.")

def settings(text):
    return dotenv_values(stream=StringIO(text), interpolate=False)

before = settings(source)
expected = {**before, "GPT_MODEL": target}
if "GPT_FALLBACK_MODEL" in before:
    expected["GPT_FALLBACK_MODEL"] = ""
if settings(updated) != expected:
    raise SystemExit("Unexpected settings change. No change.")
config = dotenv_values(stream=StringIO(updated))
try:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY") or config.get("OPENAI_API_KEY"),
                    timeout=20, max_retries=0)
    client.models.retrieve(target)
except Exception as error:
    raise SystemExit(f"Model access check failed ({type(error).__name__}). No change.") from None

# Preserve the existing Windows file permissions. Never copy credentials off TIM.
with path.open("r+b") as env:
    if env.read() != original:
        raise SystemExit("Configuration changed during verification. No change.")
    def write_config(data):
        env.seek(0)
        env.write(data)
        env.truncate()
        env.flush()
        os.fsync(env.fileno())
    if source != updated:
        try:
            write_config(updated.encode("utf-8"))
            if settings(path.read_text(encoding="utf-8")) != expected:
                raise RuntimeError("Configuration verification failed")
        except BaseException:
            write_config(original)
            raise SystemExit("Update failed. Original settings restored.") from None
print("TIM verified: GPT_MODEL=gpt-6.2-sol, fallback disabled. No email sent.")
PYTHON
