# TaskMate Agent

A tiny deterministic JSON-based agent with zero external dependencies.

## Overview

TaskMate Agent is a minimal, self-contained Python agent that communicates exclusively through JSON stdin/stdout. It requires no external dependencies, no API keys, no environment configuration, and no network access. The agent is designed for simplicity, determinism, and security.

## Runtime

- **Python**: 3.12+
- **Platform**: Cross-platform (Windows, macOS, Linux)
- **Dependencies**: Zero (Python standard library only)

## Execution Protocol

The agent implements a simple request-response protocol over JSON:

1. Send JSON object on stdin
2. Agent processes request
3. Agent outputs JSON object on stdout
4. Repeat for next request

### Protocol Rules

- **Input**: One JSON object per line on stdin
- **Output**: One JSON object per line on stdout
- **No banners**: stdout contains protocol JSON only
- **No logging**: Diagnostics go to stderr (if needed)
- **No crashes**: Invalid JSON is handled gracefully

## Entrypoint

```bash
python agent/main.py
```

The agent runs indefinitely, reading from stdin until EOF.

## Supported Actions

### 1. ping

Test connectivity.

**Request:**
```json
{"action":"ping"}
```

**Response:**
```json
{"ok":true,"message":"pong"}
```

### 2. echo

Echo a message back.

**Request:**
```json
{"action":"echo","message":"hello"}
```

**Response:**
```json
{"ok":true,"message":"hello"}
```

### 3. add

Add two numbers.

**Request:**
```json
{"action":"add","a":5,"b":7}
```

**Response:**
```json
{"ok":true,"result":12}
```

### 4. info

Get agent information.

**Request:**
```json
{"action":"info"}
```

**Response:**
```json
{"ok":true,"name":"TaskMate Agent","runtime":"python","dependencies":false,"network":false}
```

### Error Responses

**Unknown action:**
```json
{"action":"unknown_action"}
```

Response:
```json
{"ok":false,"error":"Unknown action: unknown_action"}
```

**Invalid JSON:**
```
{invalid json}
```

Response:
```json
{"ok":false,"error":"Invalid JSON: ..."}
```

**Missing fields:**
```json
{"action":"echo"}
```

Response:
```json
{"ok":false,"error":"Missing required field: message"}
```

## Example Usage

### Direct Execution

```bash
echo '{"action":"ping"}' | python agent/main.py
```

### Multiple Requests

```bash
python agent/main.py << EOF
{"action":"ping"}
{"action":"echo","message":"hello world"}
{"action":"add","a":10,"b":20}
{"action":"info"}
EOF
```

### Output

```json
{"ok":true,"message":"pong"}
{"ok":true,"message":"hello world"}
{"ok":true,"result":30}
{"ok":true,"name":"TaskMate Agent","runtime":"python","dependencies":false,"network":false}
```

## How to Run

### 1. Install Dependencies

```bash
cd taskmate-agent
pip install -r requirements.txt
```

(Note: requirements.txt is empty. No installation is needed.)

### 2. Run the Agent

```bash
python agent/main.py
```

### 3. Send Requests

In another terminal:

```bash
echo '{"action":"ping"}' | python agent/main.py
```

## How to Test

### Run Test Suite

```bash
python -m pytest tests/ -v
```

or with unittest:

```bash
python -m unittest discover tests/ -v
```

### Test Coverage

Tests verify:

- ✓ ping action works
- ✓ echo action works
- ✓ add action works with integers and floats
- ✓ info action returns correct metadata
- ✓ unknown actions return error
- ✓ malformed JSON is handled gracefully
- ✓ multiple requests in sequence are processed correctly
- ✓ Unicode input is handled correctly
- ✓ stdout contains only valid JSON
- ✓ no third-party imports are used
- ✓ process exits cleanly on EOF
- ✓ missing required fields return errors
- ✓ edge cases (empty input, null values, etc.)

## Zero Dependencies

TaskMate Agent has **zero external dependencies**.

- `requirements.txt` is empty
- Only Python standard library is used
- No pip packages required
- Works on a clean Python installation

### Unsupported

The agent **intentionally does NOT use**:

- OpenAI / Anthropic / LangChain / LangGraph
- FastAPI / Flask / Django
- HTTP clients
- Database libraries
- External SDKs
- subprocess / shell execution
- eval() / exec() / dynamic imports
- n8n / MCP frameworks

## No API Keys Required

TaskMate Agent requires **no API keys, credentials, or secrets**.

- No `.env` file needed
- No environment configuration required
- No service accounts
- Fully functional with networking disabled

## No .env File Required

The agent has zero environment dependencies.

- No configuration files needed
- No secrets management
- No external service integration
- Entirely self-contained

## No Network Required

TaskMate Agent requires **no network access**.

- No HTTP requests
- No socket connections
- No external service calls
- Fully offline
- Works in disconnected environments

## Security Limitations

TaskMate Agent is intentionally minimal and secure:

- **No code execution**: Input is treated as data only. No eval(), exec(), or dynamic imports.
- **No subprocess**: Cannot spawn child processes or shell commands.
- **No filesystem access**: During normal execution, the agent does not access the filesystem beyond reading stdin and writing stdout.
- **No network**: Cannot make HTTP requests or open sockets.
- **Deterministic**: Same input always produces same output.

### Input Validation

- JSON objects are validated before processing
- Unknown actions return errors
- Invalid numeric types are rejected
- Missing fields return specific error messages
- Malformed JSON is caught and reported

## Project Structure

```
taskmate-agent/
├── agent/
│   ├── __init__.py      # Package initialization
│   └── main.py          # Agent entrypoint
├── tests/
│   ├── __init__.py
│   └── test_agent.py    # Comprehensive test suite
├── requirements.txt     # Zero dependencies
├── agent-manifest.json  # Agent metadata
├── README.md            # This file
├── .gitignore           # Git ignore rules
└── LICENSE              # MIT License
```

## FAQ

**Q: Why is there no .env file?**  
A: The agent requires no configuration. All behavior is built in.

**Q: Can I use this with other systems?**  
A: Yes. Any system that can spawn a process and communicate via JSON stdin/stdout can use TaskMate Agent.

**Q: How do I extend this agent?**  
A: Add new actions in the `process_request()` function in `agent/main.py`.

**Q: Why no HTTP/network?**  
A: The agent is designed to be secure, auditable, and work in offline environments.

**Q: How is this different from LangChain/LangGraph?**  
A: TaskMate is intentionally minimal. It focuses on the core JSON protocol with zero dependencies. Use it if you need a tiny, auditable agent. Use LangChain if you need advanced reasoning chains.

**Q: Can this be used in production?**  
A: Yes, it's suitable for embedded use cases where you need a lightweight, deterministic agent with strict security requirements.

**Q: What if I need more features?**  
A: Add them to `main.py`. The structure is designed to be simple and easy to extend.

## License

MIT License - See LICENSE file for details.

## Contributing

This is a minimal project designed to be standalone. It is not accepting external contributions or dependencies.

---

**Project**: TaskMate Agent v1.0.0  
**Status**: Standalone, fully functional, zero dependencies  
**Last Updated**: 2026-08-15
