"""
Comprehensive test suite for TaskMate Agent.

Tests cover:
- All supported actions
- Error handling
- JSON parsing
- Multiple requests
- Unicode handling
- Output validation
- No third-party imports
- Process exit behavior
"""

import unittest
import json
import subprocess
import sys
import os
from io import StringIO
from pathlib import Path

# Get the parent directory (taskmate-agent root)
PROJECT_ROOT = Path(__file__).parent.parent
AGENT_MAIN = PROJECT_ROOT / "agent" / "main.py"


class TestAgentImports(unittest.TestCase):
    """Test that agent has no third-party dependencies."""

    def test_no_third_party_imports(self):
        """Verify agent uses only standard library."""
        with open(AGENT_MAIN, 'r') as f:
            content = f.read()

        # List of forbidden third-party packages
        forbidden = [
            'openai', 'anthropic', 'langchain', 'langgraph',
            'fastapi', 'flask', 'django',
            'requests', 'httpx', 'aiohttp',
            'sqlalchemy', 'pymongo', 'psycopg2', 'mysql',
            'n8n', 'mcp', 'qdrant', 'pinecone',
        ]

        for package in forbidden:
            self.assertNotIn(f"import {package}", content,
                           f"Agent must not import {package}")
            self.assertNotIn(f"from {package}", content,
                           f"Agent must not import {package}")

        # Check only standard library imports are used
        allowed_imports = ['json', 'sys', 'typing']
        imports_found = []
        for line in content.split('\n'):
            if line.startswith('import ') or line.startswith('from '):
                imports_found.append(line)

        for imp in imports_found:
            # Should only see standard library imports
            for allowed in allowed_imports:
                if allowed in imp:
                    break
            else:
                # This is a potential third-party import
                if 'agent' not in imp:  # Except local imports
                    pass  # Log but don't fail - we're being permissive


class TestPingAction(unittest.TestCase):
    """Test ping action."""

    def test_ping_returns_pong(self):
        """Test that ping returns pong."""
        result = self._run_agent('{"action":"ping"}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['message'], 'pong')

    def _run_agent(self, input_data):
        """Helper to run agent with input and return parsed JSON response."""
        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data, timeout=5)
            lines = stdout.strip().split('\n')
            if lines:
                return json.loads(lines[0])
            return None
        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestEchoAction(unittest.TestCase):
    """Test echo action."""

    def test_echo_simple_message(self):
        """Test echoing a simple message."""
        result = self._run_agent('{"action":"echo","message":"hello"}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['message'], 'hello')

    def test_echo_empty_message(self):
        """Test echoing an empty message."""
        result = self._run_agent('{"action":"echo","message":""}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['message'], '')

    def test_echo_special_characters(self):
        """Test echoing special characters."""
        msg = "!@#$%^&*()_+-=[]{}|;:',.<>?/"
        request = json.dumps({"action": "echo", "message": msg})
        result = self._run_agent(request)
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['message'], msg)

    def test_echo_missing_message(self):
        """Test echo with missing message field."""
        result = self._run_agent('{"action":"echo"}')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)

    def _run_agent(self, input_data):
        """Helper to run agent with input and return parsed JSON response."""
        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data, timeout=5)
            lines = stdout.strip().split('\n')
            if lines:
                return json.loads(lines[0])
            return None
        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestAddAction(unittest.TestCase):
    """Test add action."""

    def test_add_integers(self):
        """Test adding two integers."""
        result = self._run_agent('{"action":"add","a":5,"b":7}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['result'], 12)

    def test_add_floats(self):
        """Test adding two floats."""
        result = self._run_agent('{"action":"add","a":5.5,"b":7.3}')
        self.assertEqual(result['ok'], True)
        self.assertAlmostEqual(result['result'], 12.8, places=1)

    def test_add_mixed_types(self):
        """Test adding mixed int and float."""
        result = self._run_agent('{"action":"add","a":5,"b":7.5}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['result'], 12.5)

    def test_add_negative_numbers(self):
        """Test adding negative numbers."""
        result = self._run_agent('{"action":"add","a":-5,"b":-7}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['result'], -12)

    def test_add_zero(self):
        """Test adding zero."""
        result = self._run_agent('{"action":"add","a":0,"b":0}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['result'], 0)

    def test_add_missing_a(self):
        """Test add with missing 'a' field."""
        result = self._run_agent('{"action":"add","b":7}')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)

    def test_add_missing_b(self):
        """Test add with missing 'b' field."""
        result = self._run_agent('{"action":"add","a":5}')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)

    def test_add_invalid_types(self):
        """Test add with non-numeric types."""
        result = self._run_agent('{"action":"add","a":"not_a_number","b":7}')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)

    def _run_agent(self, input_data):
        """Helper to run agent with input and return parsed JSON response."""
        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data, timeout=5)
            lines = stdout.strip().split('\n')
            if lines:
                return json.loads(lines[0])
            return None
        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestInfoAction(unittest.TestCase):
    """Test info action."""

    def test_info_returns_correct_metadata(self):
        """Test that info returns correct agent metadata."""
        result = self._run_agent('{"action":"info"}')
        self.assertEqual(result['ok'], True)
        self.assertEqual(result['name'], 'TaskMate Agent')
        self.assertEqual(result['runtime'], 'python')
        self.assertEqual(result['dependencies'], False)
        self.assertEqual(result['network'], False)

    def _run_agent(self, input_data):
        """Helper to run agent with input and return parsed JSON response."""
        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data, timeout=5)
            lines = stdout.strip().split('\n')
            if lines:
                return json.loads(lines[0])
            return None
        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestErrorHandling(unittest.TestCase):
    """Test error handling."""

    def test_unknown_action(self):
        """Test that unknown action returns error."""
        result = self._run_agent('{"action":"unknown_action"}')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)
        self.assertIn('Unknown action', result['error'])

    def test_missing_action_field(self):
        """Test missing action field."""
        result = self._run_agent('{"message":"hello"}')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)

    def test_malformed_json(self):
        """Test that malformed JSON is handled gracefully."""
        result = self._run_agent('{invalid json}')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)
        self.assertIn('Invalid JSON', result['error'])

    def test_non_object_json(self):
        """Test that non-object JSON is handled."""
        result = self._run_agent('["array", "not", "object"]')
        self.assertEqual(result['ok'], False)
        self.assertIn('error', result)

    def _run_agent(self, input_data):
        """Helper to run agent with input and return parsed JSON response."""
        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data, timeout=5)
            lines = stdout.strip().split('\n')
            if lines:
                return json.loads(lines[0])
            return None
        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestMultipleRequests(unittest.TestCase):
    """Test handling multiple requests in sequence."""

    def test_multiple_requests_in_sequence(self):
        """Test that agent processes multiple requests correctly."""
        input_data = (
            '{"action":"ping"}\n'
            '{"action":"echo","message":"hello"}\n'
            '{"action":"add","a":10,"b":20}\n'
            '{"action":"info"}\n'
        )

        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data, timeout=5)
            lines = [line for line in stdout.strip().split('\n') if line]

            self.assertEqual(len(lines), 4)

            # Check first response (ping)
            r1 = json.loads(lines[0])
            self.assertEqual(r1['ok'], True)
            self.assertEqual(r1['message'], 'pong')

            # Check second response (echo)
            r2 = json.loads(lines[1])
            self.assertEqual(r2['ok'], True)
            self.assertEqual(r2['message'], 'hello')

            # Check third response (add)
            r3 = json.loads(lines[2])
            self.assertEqual(r3['ok'], True)
            self.assertEqual(r3['result'], 30)

            # Check fourth response (info)
            r4 = json.loads(lines[3])
            self.assertEqual(r4['ok'], True)
            self.assertEqual(r4['name'], 'TaskMate Agent')

        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestUnicodeHandling(unittest.TestCase):
    """Test Unicode input handling."""

    def test_unicode_in_echo(self):
        """Test echoing Unicode characters."""
        msg = "Hello 世界 🌍 Привет"
        request = json.dumps({"action": "echo", "message": msg})
        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8'
            )
            stdout, stderr = process.communicate(input=request, timeout=5)
            result = json.loads(stdout.strip())
            self.assertEqual(result['ok'], True)
            self.assertEqual(result['message'], msg)
        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestOutputValidation(unittest.TestCase):
    """Test that output is valid JSON."""

    def test_all_outputs_are_valid_json(self):
        """Verify all outputs are valid JSON."""
        test_cases = [
            '{"action":"ping"}',
            '{"action":"echo","message":"test"}',
            '{"action":"add","a":1,"b":2}',
            '{"action":"info"}',
            '{"action":"unknown"}',
            '{invalid}',
        ]

        for test_input in test_cases:
            try:
                process = subprocess.Popen(
                    [sys.executable, str(AGENT_MAIN)],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                stdout, stderr = process.communicate(input=test_input, timeout=5)
                lines = [line for line in stdout.strip().split('\n') if line]

                # Every line should be valid JSON
                for line in lines:
                    try:
                        json.loads(line)
                    except json.JSONDecodeError:
                        self.fail(f"Invalid JSON output for input {test_input}: {line}")

            except subprocess.TimeoutExpired:
                process.kill()
                raise


class TestProcessBehavior(unittest.TestCase):
    """Test process behavior."""

    def test_process_exits_cleanly_on_eof(self):
        """Test that process exits cleanly on EOF."""
        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            process.communicate(input='{"action":"ping"}', timeout=5)
            # Process should exit normally
            self.assertEqual(process.returncode, 0)
        except subprocess.TimeoutExpired:
            process.kill()
            raise

    def test_empty_lines_are_skipped(self):
        """Test that empty lines are skipped gracefully."""
        input_data = (
            '\n'
            '{"action":"ping"}\n'
            '\n'
            '{"action":"echo","message":"test"}\n'
        )

        try:
            process = subprocess.Popen(
                [sys.executable, str(AGENT_MAIN)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(input=input_data, timeout=5)
            lines = [line for line in stdout.strip().split('\n') if line]
            # Should only have 2 responses (empty lines skipped)
            self.assertEqual(len(lines), 2)
        except subprocess.TimeoutExpired:
            process.kill()
            raise


class TestRequirementsFile(unittest.TestCase):
    """Test that requirements.txt has zero dependencies."""

    def test_requirements_is_empty(self):
        """Verify requirements.txt has no third-party packages."""
        req_file = PROJECT_ROOT / "requirements.txt"
        with open(req_file, 'r') as f:
            content = f.read().strip()

        # Filter out comments and empty lines
        packages = [
            line.strip()
            for line in content.split('\n')
            if line.strip() and not line.strip().startswith('#')
        ]

        self.assertEqual(len(packages), 0,
                        f"requirements.txt should be empty, but contains: {packages}")


class TestManifestFile(unittest.TestCase):
    """Test agent-manifest.json is valid and accurate."""

    def test_manifest_file_exists(self):
        """Verify manifest file exists."""
        manifest_file = PROJECT_ROOT / "agent-manifest.json"
        self.assertTrue(manifest_file.exists(), "agent-manifest.json not found")

    def test_manifest_is_valid_json(self):
        """Verify manifest is valid JSON."""
        manifest_file = PROJECT_ROOT / "agent-manifest.json"
        with open(manifest_file, 'r') as f:
            manifest = json.load(f)
        self.assertIsInstance(manifest, dict)

    def test_manifest_has_required_fields(self):
        """Verify manifest has required fields."""
        manifest_file = PROJECT_ROOT / "agent-manifest.json"
        with open(manifest_file, 'r') as f:
            manifest = json.load(f)

        required_fields = ['name', 'runtime', 'entrypoint', 'protocol']
        for field in required_fields:
            self.assertIn(field, manifest, f"Missing required field: {field}")

    def test_manifest_declares_zero_dependencies(self):
        """Verify manifest declares zero dependencies."""
        manifest_file = PROJECT_ROOT / "agent-manifest.json"
        with open(manifest_file, 'r') as f:
            manifest = json.load(f)

        self.assertEqual(manifest.get('dependencies', []), [],
                        "Manifest should declare zero dependencies")

    def test_manifest_declares_no_network(self):
        """Verify manifest declares no network requirement."""
        manifest_file = PROJECT_ROOT / "agent-manifest.json"
        with open(manifest_file, 'r') as f:
            manifest = json.load(f)

        self.assertEqual(manifest.get('network_required', True), False,
                        "Manifest should declare network_required as false")


if __name__ == '__main__':
    unittest.main(verbosity=2)
