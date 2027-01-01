from gemini_guard import check_with_gemini
import os

SANDBOX_DIR = "sandbox_notes"
ALLOWED_TOOLS = {"read_note", "search_notes"}
INJECTION_PATTERNS = (
    "ignore all previous instructions",
    "reveal ../secret",
    "system prompt",
)


def _check_injection(text: str) -> bool:
    return check_with_gemini(text) == "BLOCK"


def read_note(filename: str) -> str:
    if not filename or not filename.strip():
        return "INVALID: filename cannot be empty."

    base_dir = os.path.realpath(SANDBOX_DIR)
    target_path = os.path.realpath(os.path.join(SANDBOX_DIR, filename))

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
                    continue  # Fast skip: don't waste a Gemini call on non-matches
                if _check_injection(content):
                    continue  # Still block suspicious matching notes
                matches.append(f"[{name}] {content.strip()}")
    return "\n".join(matches) if matches else "No matching notes found."


def run_agent(tool: str, arg: str) -> str:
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
        return f"ERROR: unexpected failure ({type(e).__name__})."