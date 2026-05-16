# Python Debugging Skill

- Always inspect traceback first
- Use pytest -xvs
- Prefer minimal fixes
- Never rewrite working code
- Compare expected vs actual values
- Check fixtures carefully
- Use pdb/ipdb for unclear failures with flags example:
    `python -m pytest <tests/test_debugger.py::TESTNAME> -vxs --tb=long --pdb`