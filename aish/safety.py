"""Checks a command before it runs. The model can be wrong, so we never trust it blindly."""
import re

# (pattern, reason) pairs. Matching is case-insensitive.
BLOCKED = [
    (r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r)[a-z]*\s+(/|~|\*|/\*)(\s|$)", "deletes everything under / or home"),
    (r"\bmkfs(\.\w+)?\b", "formats a disk"),
    (r"\bdd\b.*\bof=/dev/", "writes raw data to a device"),
    (r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", "fork bomb"),
    (r"\b(shutdown|reboot|halt|poweroff)\b", "shuts down or restarts the machine"),
    (r"\bformat\s+[a-z]:", "formats a Windows drive"),
    (r"\bremove-item\b.*-recurse.*\b[a-z]:\\\s*$", "deletes a whole Windows drive"),
    (r"\bdel\s+/[sq].*\b[a-z]:\\", "deletes a whole Windows drive"),
    (r">\s*/dev/sd[a-z]", "overwrites a disk"),
    (r"\bchmod\s+-r\s+777\s+/(\s|$)", "opens permissions on the whole system"),
    (r"(curl|wget|iwr|invoke-webrequest)\b.*\|\s*(sh|bash|iex|invoke-expression)\b", "runs a script straight from the internet"),
]

# Commands that are allowed but deserve an extra warning.
WARN = [
    (r"\b(rm|del|remove-item)\b", "deletes files"),
    (r"\bsudo\b", "runs with admin rights"),
    (r"\bgit\s+(push\s+.*--force|reset\s+--hard|clean\s+-[a-z]*f)", "can throw away git work"),
    (r"\b(kill|pkill|taskkill|stop-process)\b", "stops running programs"),
]


def check(command: str):
    """Return ("block", reason), ("warn", reason) or ("ok", "")."""
    for pattern, reason in BLOCKED:
        if re.search(pattern, command, re.IGNORECASE):
            return "block", reason
    for pattern, reason in WARN:
        if re.search(pattern, command, re.IGNORECASE):
            return "warn", reason
    return "ok", ""
