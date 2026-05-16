import inspect

class VariableInspector:
    """Handles variable inspection for the debugger."""

    def __init__(self, frame):
        self.frame = frame

    def get_locals(self):
        """Return local variables from the current frame."""
        return self.frame.f_locals

    def get_globals(self):
        """Return global variables from the current frame."""
        return self.frame.f_globals

    def evaluate(self, expression):
        """Evaluate an expression in the current context."""
        try:
            return eval(expression, self.frame.f_globals, self.frame.f_locals)
        except Exception as e:
            return f"Error evaluating {expression}: {e}"

    def inspect(self, variable_name):
        """Inspect a specific variable in the current context."""
        if variable_name in self.frame.f_locals:
            value = self.frame.f_locals[variable_name]
            return f"{variable_name} = {repr(value)}"
        return f"{variable_name} not found in locals"

    def inspect_globals(self, variable_name):
        """Inspect a global variable."""
        if variable_name in self.frame.f_globals:
            value = self.frame.f_globals[variable_name]
            return f"{variable_name} = {repr(value)}"
        return f"{variable_name} not found in globals"