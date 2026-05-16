import sys
import os
import argparse
import bdb
import traceback
import runpy

# Ensure the project root is on sys.path so that 'scripts.inspector' is importable
# when debugger.py is run directly as a script (e.g. via subprocess).
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from scripts.inspector import VariableInspector

class SimpleDebugger(bdb.Bdb):
    """A minimal debugger implementing breakpoints, stepping and variable inspection."""

    def __init__(self):
        super().__init__()
        self._breaks = {}
        self._stepping = False
        self._last_frame = None

    # Breakpoint handling -------------------------------------------------
    def set_breakpoint(self, filename: str, lineno: int):
        """Set a line breakpoint in *filename* at *lineno*."""
        self.set_break(filename, lineno)
        self._breaks.setdefault(filename, set()).add(lineno)
        print(f"Breakpoint set at {filename}:{lineno}")

    # Stepping functionality ----------------------------------------------
    def set_step(self):
        """Enable stepping into the next line or function."""
        self._stepping = True

    def set_next(self, frame):
        """Enable stepping over the current line."""
        self._stepping = False

    # Bdb callbacks -------------------------------------------------------
    def user_line(self, frame):
        """Called when the debugger stops at a line.
        Handles stepping and breakpoint pausing."""
        filename = self.canonic(frame.f_code.co_filename)
        lineno = frame.f_lineno
        if self._stepping or (filename in self._breaks and lineno in self._breaks[filename]):
            self._last_frame = frame
            self.interaction(frame)
        # Continue execution otherwise
        self.set_continue()

    def user_exception(self, frame, exc_info):
        """Called when an exception occurs.
        Pauses at the frame so the user can inspect variables before the traceback."""
        exc_type, exc_value, exc_tb = exc_info
        if frame is not None:
            filename = self.canonic(frame.f_code.co_filename)
            lineno = frame.f_lineno
            func = frame.f_code.co_name
            print(f"\nException: {exc_type.__name__}: {exc_value}")
            print(f"Location: {filename}:{lineno} in {func}")
            self._last_frame = frame
            self.interaction(frame)
        else:
            print(f"\nUnhandled exception: {exc_type.__name__}: {exc_value}")

    def interaction(self, frame):
        """Simple REPL for debugging commands."""
        inspector = VariableInspector(frame)
        while True:
            try:
                cmd = input('(debug) ').strip()
            except EOFError:
                cmd = 'quit'
            if not cmd:
                continue
            parts = cmd.split()
            if parts[0] in ('c', 'continue'):
                self.set_continue()
                return
            if parts[0] in ('s', 'step'):
                self.set_step()
                return
            if parts[0] in ('n', 'next'):
                self.set_next(frame)
                return
            if parts[0] in ('p', 'print') and len(parts) > 1:
                expr = ' '.join(parts[1:])
                try:
                    value = eval(expr, frame.f_globals, frame.f_locals)
                    print(repr(value))
                except Exception as e:
                    print(f"Error evaluating {expr}: {e}")
                continue
            if parts[0] in ('l', 'locals'):
                print('Locals:')
                for k, v in frame.f_locals.items():
                    print(f'  {k} = {repr(v)}')
                continue
            if parts[0] in ('g', 'globals'):
                print('Globals:')
                for k, v in frame.f_globals.items():
                    print(f'  {k} = {repr(v)}')
                continue
            if parts[0] in ('i', 'inspect') and len(parts) > 1:
                var_name = ' '.join(parts[1:])
                print(inspector.inspect(var_name))
                continue
            if parts[0] in ('gi', 'inspect_globals') and len(parts) > 1:
                var_name = ' '.join(parts[1:])
                print(inspector.inspect_globals(var_name))
                continue
            if parts[0] in ('bt', 'backtrace'):
                self.print_stack(frame)
                continue
            if parts[0] in ('u', 'up'):
                self.print_stack(frame.f_back)
                continue
            if parts[0] in ('d', 'down'):
                self.print_stack(frame)
                continue
            if parts[0] in ('q', 'quit'):
                sys.exit(0)
            print('Unknown command. Commands: continue(c), step(s), next(n), print(p) <expr>, locals(l), globals(g), inspect(i) <var>, inspect_globals(gi) <var>, backtrace(bt), up(u), down(d), quit(q)')

    def print_stack(self, frame):
        """Print a simple call stack from the current frame upwards."""
        depth = 0
        while frame:
            filename = self.canonic(frame.f_code.co_filename)
            lineno = frame.f_lineno
            func = frame.f_code.co_name
            print(f"#{depth} {filename}:{lineno} in {func}")
            frame = frame.f_back
            depth += 1

def main():
    parser = argparse.ArgumentParser(description='Minimal Python debugger')
    subparsers = parser.add_subparsers(dest='command')

    # start command -------------------------------------------------------
    start = subparsers.add_parser('start', help='Start debugging a script')
    start.add_argument('script', help='Path to the Python script to debug')
    start.add_argument('script_args', nargs=argparse.REMAINDER, help='Arguments for the script')

    # break command -------------------------------------------------------
    brk = subparsers.add_parser('break', help='Set a line breakpoint')
    brk.add_argument('-f', '--file', required=True, help='Target script file')
    brk.add_argument('-l', '--line', type=int, required=True, help='Line number for breakpoint')

    args = parser.parse_args()
    dbg = SimpleDebugger()

    if args.command == 'start':
        sys.argv = [args.script] + args.script_args
        # Read the script and execute it in a dedicated namespace
        with open(args.script, 'r') as f:
            script_code = f.read()
        script_globals = {
            '__name__': '__main__',
            '__file__': args.script,
            '__builtins__': __builtins__,
        }
        # Use the same dict for globals and locals so function definitions
        # are visible to each other within the script namespace
        try:
            dbg.run(script_code, script_globals, script_globals)
        except bdb.BdbQuit:
            pass
        except Exception:
            # Enter debugging REPL on unhandled exceptions
            exc_type, exc_value, exc_tb = sys.exc_info()
            print(f"\nException: {exc_type.__name__}: {exc_value}")
            import traceback as tb_module
            tb_module.print_exc()
            # Navigate to the innermost frame from the traceback
            tb = exc_tb
            while tb.tb_next:
                tb = tb.tb_next
            if tb is not None:
                dbg.interaction(tb.tb_frame)
    elif args.command == 'break':
        dbg.set_breakpoint(args.file, args.line)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
