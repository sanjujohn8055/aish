"""Talks to a local model through Ollama's HTTP API (no extra libraries needed)."""
import json
import os
import platform
import urllib.error
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("AISH_MODEL", "llama3.2")

SYSTEM = """You turn a request into ONE command for {shell} on {os_name}.
The current folder is: {cwd}
Reply with the command only. No explanation, no markdown, no backticks.
If the request is unclear or impossible, reply exactly: # cannot: <short reason>"""


def shell_name() -> str:
    return "PowerShell" if platform.system() == "Windows" else "bash"


def clean(reply: str) -> str:
    """Models sometimes wrap the answer in ``` or add a sentence. Keep just the command."""
    lines = [l.strip() for l in reply.strip().splitlines()]
    lines = [l for l in lines if l and not l.startswith("```")]
    if not lines:
        return ""
    cmd = lines[0]
    if cmd.startswith("$ "):
        cmd = cmd[2:]
    return cmd.strip("`").strip()


def to_command(request: str) -> str:
    system = SYSTEM.format(shell=shell_name(), os_name=platform.system(), cwd=os.getcwd())
    body = json.dumps({
        "model": MODEL,
        "system": system,
        "prompt": request,
        "stream": False,
        "options": {"temperature": 0},
    }).encode()
    req = urllib.request.Request(f"{OLLAMA_URL}/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            reply = json.loads(resp.read())["response"]
    except urllib.error.URLError as e:
        raise RuntimeError(f"Can't reach Ollama at {OLLAMA_URL}. Is it running? ({e.reason})")
    return clean(reply)
