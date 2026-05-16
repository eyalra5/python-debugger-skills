# Python Debugger Plugin Marketplace

A mini Claude Code plugin for Python Debugger plugin - Python scripts.

## Why Use This Skill?

### The Problem

When Claude Code encounters a bug in Python code, it typically resorts to:
- Adding print statements and re-running
- Reading code and guessing what's wrong
- Making changes based on assumptions without verifying them

This is inefficient. Real developers don't debug this way—they use debuggers.

### The full Solution

gives Claude Code the same debugging capabilities methodology as on plugin: alonw0/python-debugger-skill:

- **Set breakpoints** at specific lines or on exceptions
- **Step through code** line by line to see exactly what happens
- **Inspect variables** at any point during execution
- **Navigate the call stack** to understand how execution reached a certain point
- **Evaluate expressions** in the current context to test hypotheses

## Available Plugins

### What Claude Code Can Debug

Just describe the problem naturally:
- "This script crashes sometimes, help me find why"
- "Why does this function return None?"
- "Debug this - the loop skips some items"
- "Set a breakpoint at line 45 and show me what's in the data variable"
- "Step through the calculate function and explain what's happening"

## Limitation

external plugin may have some risk inside. for that reason this project is a simple one, and would be develop later. 