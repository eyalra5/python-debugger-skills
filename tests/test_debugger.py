"""Unit tests for the Python debugger (scripts/debugger.py)."""

import os
import sys
import subprocess
import pytest

# Add the project root to sys.path so we can import scripts/*
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from scripts.debugger import SimpleDebugger


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def debugger():
    """Return a fresh SimpleDebugger instance."""
    return SimpleDebugger()


# ---------------------------------------------------------------------------
# SimpleDebugger instantiation & initial state
# ---------------------------------------------------------------------------

class TestDebuggerInstantiation:
    """Tests for debugger creation and initial state."""

    def test_can_instantiate(self, debugger):
        """Debugger instance should be created without errors."""
        assert debugger is not None

    def test_initial_breaks_empty(self, debugger):
        """No breakpoints should be set initially."""
        assert debugger._breaks == {}

    def test_initial_stepping_false(self, debugger):
        """Stepping should be disabled initially."""
        assert debugger._stepping is False


# ---------------------------------------------------------------------------
# Breakpoint functionality
# ---------------------------------------------------------------------------

class TestBreakpoints:
    """Tests for setting and managing breakpoints."""

    def test_set_breakpoint_adds_to_breaks(self, debugger, tmp_path):
        """set_breakpoint() should register a line breakpoint."""
        dummy = tmp_path / "script.py"
        dummy.write_text("x = 1\n")
        debugger.set_breakpoint(str(dummy), 1)
        assert str(dummy) in debugger._breaks
        assert 1 in debugger._breaks[str(dummy)]

    def test_set_breakpoint_multiple_lines(self, debugger, tmp_path):
        """Multiple breakpoints in the same file should all be tracked."""
        dummy = tmp_path / "script.py"
        dummy.write_text("x = 1\n")
        debugger.set_breakpoint(str(dummy), 1)
        debugger.set_breakpoint(str(dummy), 5)
        assert debugger._breaks[str(dummy)] == {1, 5}

    def test_set_breakpoint_multiple_files(self, debugger, tmp_path):
        """Breakpoints in different files should be tracked separately."""
        a = tmp_path / "a.py"; a.write_text("")
        b = tmp_path / "b.py"; b.write_text("")
        debugger.set_breakpoint(str(a), 1)
        debugger.set_breakpoint(str(b), 10)
        assert 1 in debugger._breaks[str(a)]
        assert 10 in debugger._breaks[str(b)]


# ---------------------------------------------------------------------------
# VariableInspector (integration)
# ---------------------------------------------------------------------------

class TestVariableInspector:
    """Tests for the VariableInspector used by the debugger."""

    def test_inspector_importable(self):
        """The inspector module should be importable."""
        from scripts.inspector import VariableInspector
        assert VariableInspector is not None

    def test_get_locals(self, sample_frame):
        """get_locals() should return the frame's local variables."""
        from scripts.inspector import VariableInspector
        insp = VariableInspector(sample_frame)
        assert insp.get_locals() == {'a': 42, 'b': 'hello', 'c': [1, 2, 3]}

    def test_get_globals(self, sample_frame):
        """get_globals() should return the frame's global variables."""
        from scripts.inspector import VariableInspector
        insp = VariableInspector(sample_frame)
        assert insp.get_globals()['x'] == 10
        assert insp.get_globals()['name'] == 'test'

    def test_evaluate_expression(self, sample_frame):
        """evaluate() should evaluate expressions in the frame context."""
        from scripts.inspector import VariableInspector
        insp = VariableInspector(sample_frame)
        assert insp.evaluate("a + 1") == 43
        assert insp.evaluate("b.upper()") == "HELLO"
        assert insp.evaluate("sum(c)") == 6


# ---------------------------------------------------------------------------
# CLI integration
# ---------------------------------------------------------------------------

class TestCLIIntegration:
    """Tests for the CLI start command."""

    def test_start_help(self):
        """Running with --help should exit with code 0."""
        result = subprocess.run(
            [sys.executable, 'scripts/debugger.py', '--help'],
            capture_output=True, text=True, cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        assert result.returncode == 0
        assert 'usage' in result.stdout.lower()

    def test_start_command_help(self):
        """Running 'start --help' should show script argument."""
        result = subprocess.run(
            [sys.executable, 'scripts/debugger.py', 'start', '--help'],
            capture_output=True, text=True, cwd=os.path.join(os.path.dirname(__file__), '..')
        )
        assert result.returncode == 0
        assert 'script' in result.stdout


# ---------------------------------------------------------------------------
# Sample script functional tests (basic arithmetic)
# ---------------------------------------------------------------------------

class TestSampleScriptFunctions:
    """Tests for the core functions defined in the sample script."""

    SAMPLE_PATH = os.path.join(os.path.dirname(__file__), '..', 'scripts', 'sample.py')

    def _exec_sample(self):
        """Helper: exec the sample script and return its module-level names."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("sample", self.SAMPLE_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_calculate_sum_valid(self):
        """calculate_sum with valid ints should return correct sum."""
        mod = self._exec_sample()
        assert mod.calculate_sum([1, 2, 3]) == 6

    def test_calculate_sum_empty(self):
        """calculate_sum with empty list should return 0."""
        mod = self._exec_sample()
        assert mod.calculate_sum([]) == 0

    def test_calculate_average_valid(self):
        """calculate_average with valid numbers should return float average."""
        mod = self._exec_sample()
        assert mod.calculate_average([2, 4, 6]) == 4.0

    def test_sample_is_running_in_debugger(self):
        """The sample script should be importable without errors for its functions."""
        # This test verifies the import doesn't fail; __name__ != '__main__' so main() won't run
        mod = self._exec_sample()
        assert callable(mod.calculate_sum)
        assert callable(mod.calculate_average)
        assert callable(mod.process_user_data)


# ---------------------------------------------------------------------------
# INTENTIONALLY FAILING TESTS  (bugs baked into the sample script)
# These demonstrate the debugging methodology  - run with pytest -v to see failures
# ---------------------------------------------------------------------------

class TestIntentionallyFailingTests:
    """
    These tests capture real bugs present in scripts/sample.py.

    Run with:  pytest tests/ -v --tb=short  to see the failures.
    Use the debugger to investigate why they fail.
    """

    SAMPLE_PATH = os.path.join(os.path.dirname(__file__), '..', 'scripts', 'sample.py')

    def _exec_sample(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("sample", self.SAMPLE_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    # ── Bug 1: calculate_sum crashes when a list contains None ──────────
    def test_calculate_sum_with_none_fails(self):
        """
        BUG: calculate_sum([10, None, 20]) raises TypeError.
        
        calculate_sum() uses 'total += num' but when num is None the
        augmented assignment fails with: TypeError: unsupported operand
        type(s) for +=: 'int' and 'NoneType'.
        
        Expected fix: skip or convert None values.
        """
        mod = self._exec_sample()
        # This line will FAIL because None is not a valid operand for +=
        result = mod.calculate_sum([10, None, 20])
        assert result == 30, f"Expected 30 but got {result}"

    # ── Bug 2: process_user_data crashes when an age is None ──────────
    def test_process_user_data_with_missing_age_fails(self):
        """
        BUG: process_user_data() calls max(ages) but ages contains None.
        
        When Diana's age is None, max(ages) raises: TypeError: '>'
        not supported between instances of 'NoneType' and 'int'.
        
        Expected fix: filter out None values before computing statistics.
        """
        mod = self._exec_sample()
        users = [
            {'name': 'Alice', 'age': 30},
            {'name': 'Bob', 'age': 25},
            {'name': 'Charlie', 'age': 35},
            {'name': 'Diana', 'age': None},   # ← the bug
        ]
        result = mod.process_user_data(users)
        # This assertion will never be reached because the call above raises
        assert result['oldest_age'] == 35

    # ── Bug 3: calculate_sum with all-None list ────────────────────────
    def test_calculate_sum_all_none_fails(self):
        """
        BUG: An all-None list also crashes.
        
        Even if every value is None, calculate_sum tries total += None
        and fails on the first iteration.
        """
        mod = self._exec_sample()
        result = mod.calculate_sum([None, None, None])
        assert result == 0, f"Expected 0 but got {result}"

    # ── Bug 4: calculate_average with None in list ─────────────────────
    def test_calculate_average_with_none_fails(self):
        """
        BUG: calculate_average delegates to calculate_sum, so it inherits
        the None crash.
        """
        mod = self._exec_sample()
        # calculate_average([10, None, 20]) internally calls
        # calculate_sum([10, None, 20]) which crashes
        avg = mod.calculate_average([10, None, 20])
        assert avg == 15.0, f"Expected 15.0 but got {avg}"