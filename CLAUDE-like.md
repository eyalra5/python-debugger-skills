# CLAUDE.md

This file provides guidance when working with code in this repository.

## Overview

This is a **Python Debugger Skill** — a lightweight, `bdb`-based debugger with breakpoints, stepping, variable inspection, and stack navigation. It is designed as an installable agent skill for debugging Python scripts.

## Repository Structure

```
scripts/
  debugger.py       # Main debugger (SimpleDebugger) + CLI entry point
  inspector.py      # VariableInspector — frame variable inspection
  sample.py         # Sample script with intentional bugs for testing
tests/
  conftest.py       # pytest fixtures (sample_frame, etc.)
  test_debugger.py  # Unit tests covering debugger, inspector, CLI, and sample bugs
skills/
  methodology.md           # Debugging methodology & best practices
  python-debugging/
    SKILL.md               # Skill definition, quick reference, workflows
requirements.txt           # Runtime dependencies (bdb is stdlib; pytest for testing)
```

## Key Components

### SimpleDebugger (`scripts/debugger.py`)
- Extends `bdb.Bdb` for breakpoint stepping and exception handling
- CLI entry point with `start`, `break`, and `--help` commands
- Automatically resolves imports when run directly via `sys.path` insertion

### VariableInspector (`scripts/inspector.py`)
- Inspects local/global variables from a frame
- Evaluates expressions in the frame's context
- Uses dict-style access (`f_locals[varname]`) instead of `getattr`

### Sample Script (`scripts/sample.py`)
- Contains `calculate_sum`, `calculate_average`, and `process_user_data`
- Includes intentional `None`-handling bugs for debugging practice

## Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test classes
python -m pytest tests/ -v -k "TestDebuggerInstantiation or TestBreakpoints"
python -m pytest tests/ -v -k "TestVariableInspector"
python -m pytest tests/ -v -k "TestCLIIntegration"
python -m pytest tests/ -v -k "TestSampleScriptFunctions"
python -m pytest tests/ -v -k "TestIntentionallyFailingTests"
```

**Note:** `TestIntentionallyFailingTests` are intentionally designed to fail — they demonstrate `None`-propagation bugs in `sample.py` for debugging practice.

## Debugger CLI

```bash
# Run directly (sys.path is auto-configured)
python scripts/debugger.py --help
python scripts/debugger.py start --help

# Start debugging a script
python scripts/debugger.py start scripts/sample.py
```

## Recent Fixes

| File | Change |
|------|--------|
| `scripts/debugger.py:6` | Fixed import: `from scripts.inspector import VariableInspector` (was `from inspector`) |
| `scripts/debugger.py:1-8` | Added `sys.path` auto-config for direct script execution |
| `scripts/inspector.py:27-40` | Fixed `inspect()`/`inspect_globals()`: dict access instead of `getattr` |
| `tests/test_debugger.py:7` | Removed stale `import inspector` |
| `tests/test_debugger.py:86` | Closed unterminated docstring |
