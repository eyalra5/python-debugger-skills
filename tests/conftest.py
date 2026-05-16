import sys
import os

# Ensure the scripts directory is importable for tests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from scripts.inspector import VariableInspector


@pytest.fixture
def sample_globals():
    """Provide a simple global namespace for testing."""
    return {'__builtins__': __builtins__, 'x': 10, 'name': 'test'}


@pytest.fixture
def sample_locals():
    """Provide a simple local namespace for testing."""
    return {'a': 42, 'b': 'hello', 'c': [1, 2, 3]}


@pytest.fixture
def sample_frame(sample_globals, sample_locals):
    """Create a mock frame object for inspector tests."""
    class MockFrame:
        f_globals = sample_globals
        f_locals = sample_locals
        f_code = type('MockCode', (), {
            'co_filename': '<test>',
            'co_name': '<module>',
        })()
        f_lineno = 1
        f_back = None
    return MockFrame()