"""aish: say what you want in plain English, check the command, then run it."""
import platform
import subprocess
import sys

from . import llm, safety

HELP = """Type what you want, e.g. "show the 5 biggest files here".
  !<command>   run a command directly, no AI
  help         show this
  exit         quit"""


def run(command: str) -> int:
    if platform.system() == "Windows":
        args = ["powershell", "-NoProfile", "-Command", command]
    else:
        args = ["bash", "-c", command]
    return subprocess.run(args).returncode


def confirm(command: str) -> str | None:
    """Show the command, apply safety rules, ask the user. Returns the command to run or None."""
    verdict, reason = safety.check(command)
    if verdict == "block":
        print(f"  ✗ blocked: {reason}. Not running this.")
        return None
    if verdict == "warn":
        print(f"  ! careful: this {reason}.")
    answer = input("  Run it? [y]es / [n]o / [e]dit: ").strip().lower()
    if answer == "e":
        edited = input("  Type the command to run: ").strip()
        return confirm(edited) if edited else None
    return command if answer == "y" else None


def main() -> None:
    print(f"aish · model {llm.MODEL} · {llm.shell_name()} · type 'help'")
    while True:
        try:
            line = input("aish> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line in ("exit", "quit"):
            break
        if line == "help":
            print(HELP)
            continue
        if line.startswith("!"):
            command = line[1:].strip()
        else:
            try:
                command = llm.to_command(line)
            except RuntimeError as e:
                print(f"  {e}")
                continue
            if not command or command.startswith("# cannot"):
                print(f"  {command or 'No command came back. Try rephrasing.'}")
                continue
            print(f"  → {command}")
        command = confirm(command)
        if command:
            code = run(command)
            if code != 0:
                print(f"  (exit code {code})")


if __name__ == "__main__":
    sys.exit(main())
