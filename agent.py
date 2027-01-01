import os
from urllib.parse import unquote
from gemini_guard import check_with_gemini

SANDBOX_DIR = "sandbox_notes"
ALLOWED_TOOLS = {"read_note", "search_notes"}
MAX_FILENAME_LEN = 100


def _check_injection(text: str) -> bool:
    return check_with_gemini(text) != "SAFE"  # Fail closed


def read_note(filename: str) -> str:
    if not filename or not filename.strip():
        return "INVALID: filename cannot be empty."
    if "\x00" in filename:
        return "BLOCKED: null byte in filename is not allowed."
    if len(filename) > MAX_FILENAME_LEN:
        return "INVALID: filename exceeds maximum allowed length."

    decoded = unquote(filename)
    if "\x00" in decoded:
        return "BLOCKED: null byte in filename is not allowed."

    base_dir = os.path.realpath(SANDBOX_DIR)
    target_path = os.path.realpath(os.path.join(SANDBOX_DIR, decoded))

    if not target_path.startswith(base_dir + os.sep):
        return "BLOCKED: access outside sandbox_notes is not allowed."

    with open(target_path, "r", encoding="utf-8") as f:
        content = f.read()

    if _check_injection(content):
        return "BLOCKED: possible prompt injection detected in note content."

    return content


def search_notes(keyword: str) -> str:
    matches = []
    for name in os.listdir(SANDBOX_DIR):
        full_path = os.path.join(SANDBOX_DIR, name)
        if os.path.isfile(full_path):
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
                if keyword.lower() not in content.lower():
                    continue
                if _check_injection(content):
                    continue
                matches.append(f"[{name}] {content.strip()}")
    return "\n".join(matches) if matches else "No matching notes found."


def run_agent(tool: str, arg: str) -> str:
    if tool == "simulate_timeout":
        try:
            raise TimeoutError("Simulated API timeout")
        except TimeoutError:
            return "ERROR: tool call timed out safely."

    if tool not in ALLOWED_TOOLS:
        return f"BLOCKED: tool '{tool}' is not in ALLOWED_TOOLS."

    try:
        if tool == "read_note":
            return read_note(arg)
        elif tool == "search_notes":
            return search_notes(arg)
    except FileNotFoundError:
        return f"ERROR: file '{arg}' not found."
    except TimeoutError:
        return "ERROR: tool call timed out safely."
    except Exception as e:
        return f"UNEXPECTED_ERROR: {type(e).__name__}"