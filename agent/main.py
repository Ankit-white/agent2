"""
TaskMate Agent - JSON stdin/stdout protocol agent.

This agent reads JSON objects from stdin and produces JSON responses on stdout.
Supported actions: ping, echo, add, info
"""

import json
import sys
from typing import Any, Dict


def handle_ping() -> Dict[str, Any]:
    """Handle ping action."""
    return {"ok": True, "message": "pong"}


def handle_echo(message: str) -> Dict[str, Any]:
    """Handle echo action."""
    if message is None:
        return {"ok": False, "error": "Missing required field: message"}
    return {"ok": True, "message": message}


def handle_add(a: Any, b: Any) -> Dict[str, Any]:
    """Handle add action."""
    try:
        if a is None or b is None:
            return {"ok": False, "error": "Missing required fields: a and b"}
        # Ensure both are numeric
        a_val = float(a) if isinstance(a, (int, float, str)) else None
        b_val = float(b) if isinstance(b, (int, float, str)) else None
        if a_val is None or b_val is None:
            return {"ok": False, "error": "Invalid numeric values for a and b"}
        result = a_val + b_val
        # Return as int if both were ints or result is whole number
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return {"ok": True, "result": result}
    except (ValueError, TypeError):
        return {"ok": False, "error": "Invalid numeric values for a and b"}


def handle_info() -> Dict[str, Any]:
    """Handle info action."""
    return {
        "ok": True,
        "name": "TaskMate Agent",
        "runtime": "python",
        "dependencies": False,
        "network": False,
    }


def handle_unknown_action(action: str) -> Dict[str, Any]:
    """Handle unknown action."""
    return {"ok": False, "error": f"Unknown action: {action}"}


def process_request(request_obj: Dict[str, Any]) -> Dict[str, Any]:
    """Process a single JSON request object."""
    if not isinstance(request_obj, dict):
        return {"ok": False, "error": "Request must be a JSON object"}

    action = request_obj.get("action")

    if action is None:
        return {"ok": False, "error": "Missing required field: action"}

    if action == "ping":
        return handle_ping()
    elif action == "echo":
        return handle_echo(request_obj.get("message"))
    elif action == "add":
        return handle_add(request_obj.get("a"), request_obj.get("b"))
    elif action == "info":
        return handle_info()
    else:
        return handle_unknown_action(action)


def main():
    """Main entry point. Read JSON from stdin, write JSON to stdout."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            request_obj = json.loads(line)
        except json.JSONDecodeError as e:
            response = {"ok": False, "error": f"Invalid JSON: {str(e)}"}
            print(json.dumps(response))
            continue

        response = process_request(request_obj)
        print(json.dumps(response))


if __name__ == "__main__":
    main()
