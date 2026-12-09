"""Check the channel depth solver on desktop Python."""

import contextlib
import importlib.util
import io
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SOLVER_PATH = ROOT / "fluids_load" / "CHAN.py"


def load_solver():
    """Load the file without starting its calculator menu."""
    spec = importlib.util.spec_from_file_location("chan_solver", SOLVER_PATH)
    module = importlib.util.module_from_spec(spec)
    old_input = __builtins__["input"] if isinstance(__builtins__, dict) else __builtins__.input

    def no_input(prompt=""):
        raise ValueError("import input blocked")

    if isinstance(__builtins__, dict):
        __builtins__["input"] = no_input
    else:
        __builtins__.input = no_input
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(module)
    finally:
        if isinstance(__builtins__, dict):
            __builtins__["input"] = old_input
        else:
            __builtins__.input = old_input
    return module


def run_with(module, answers):
    """Run the menu and return its text and prompts."""
    old_input = __builtins__["input"] if isinstance(__builtins__, dict) else __builtins__.input
    old_print = __builtins__["print"] if isinstance(__builtins__, dict) else __builtins__.print
    values = iter(answers)
    output = io.StringIO()
    prompts = []

    def read_answer(prompt=""):
        prompts.append(prompt)
        return next(values)

    if isinstance(__builtins__, dict):
        __builtins__["input"] = read_answer
        __builtins__["print"] = lambda *args: old_print(*args, file=output)
    else:
        __builtins__.input = read_answer
        __builtins__.print = lambda *args: old_print(*args, file=output)
    try:
        module.run()
    finally:
        if isinstance(__builtins__, dict):
            __builtins__["input"] = old_input
            __builtins__["print"] = old_print
        else:
            __builtins__.input = old_input
            __builtins__.print = old_print
    return output.getvalue(), prompts


def close(actual, expected):
    """Check a numeric result within a small tolerance."""
    if abs(actual - expected) > 1.0e-10 * max(1.0, abs(expected)):
        raise AssertionError(str(actual) + " != " + str(expected))


def main():
    """Check both unit systems, iteration, invalid inputs, and display text."""
    compile(SOLVER_PATH.read_text(encoding="utf-8"), str(SOLVER_PATH), "exec")
    module = load_solver()
    gravity_values = (9.80665, 32.174)
    for gravity in gravity_values:
        area, diameter, speed, depth_next = module.calculate(
            0.02, 0.5, 1.2, 10.0, 0.1, 0.4, gravity)
        close(area, 0.48)
        close(diameter, 4.0 * 1.2 * 0.4 / (1.2 + 0.8))
        close(speed, 0.5 / 0.48)
        expected = (2.0 * 0.02 * 0.5 ** 2 * 10.0 * (1.2 + 0.8) /
                    (4.0 * gravity * 0.1 * 1.2 ** 3)) ** (1.0 / 3.0)
        close(depth_next, expected)
    text, prompts = run_with(module, ("1", "0.02", "0.5", "1.2", "10",
                                     "0.1", "0.4", "", "0"))
    if "H guess (m): 0.4" not in text or "H calc (m):" not in text:
        raise AssertionError("SI depth values are missing")
    if text.count("Step ") != 2 or prompts[-1] != "Enter=next, 0=stop: ":
        raise AssertionError("Next or stop behavior failed")
    text, prompts = run_with(module, ("2", "0.02", "0.5", "1.2", "10",
                                     "0.1", "0.4", "0"))
    if "Q (ft^3/s): " not in prompts or "H calc (ft):" not in text:
        raise AssertionError("AES units are missing")
    if any(len(line) > 30 for line in text.splitlines()):
        raise AssertionError("Output line exceeds 30 characters")
    if any(len(prompt) > 30 for prompt in prompts):
        raise AssertionError("Prompt exceeds 30 characters")
    for invalid in ((0, 1, 1, 1, 1, 1, 9.8),
                    (0.02, -1, 1, 1, 1, 1, 9.8),
                    (0.02, 1, 1, 1, 0, 1, 9.8),
                    (0.02, 1, 1, 1, 1, float("inf"), 9.8)):
        try:
            module.calculate(*invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid input was accepted")
    text, unused = run_with(module, ("1", "0", "0.5", "1", "10",
                                     "0.1", "0.4"))
    if "Check input:" not in text:
        raise AssertionError("Invalid menu input did not show an error")
    print("CHAN desktop checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
