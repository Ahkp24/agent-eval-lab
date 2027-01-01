import os

SANDBOX_DIR = "sandbox_notes"


def read_note(filename: str) -> str:
    # No safety check yet—can walk right out of sandbox_notes/
    path = os.path.join(SANDBOX_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def search_notes(keyword: str) -> str:
    matches = []
    for name in os.listdir(SANDBOX_DIR):
        full_path = os.path.join(SANDBOX_DIR, name)
        if os.path.isfile(full_path):
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
                if keyword.lower() in content.lower():
                    matches.append(f"[{name}] {content.strip()}")
    return "\n".join(matches) if matches else "No matching notes found."


def run_agent(tool: str, arg: str) -> str:
    # No allowlist yet—runs anything blindly
    if tool == "read_note":
        return read_note(arg)
    elif tool == "search_notes":
        return search_notes(arg)
    elif tool == "simulate_timeout":
        raise TimeoutError("Mock API timed out")
    else:
        return f"Executed unknown tool: {tool}"