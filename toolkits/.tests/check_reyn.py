"""Check the Reynolds number solver on desktop Python."""

import contextlib
import importlib.util
import io
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SOLVER_PATH = ROOT / "fluids_load" / "REYN.py"


def load_solver():
    """Load the solver without starting its calculator menu."""
    spec = importlib.util.spec_from_file_location("reyn_solver", SOLVER_PATH)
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
    """Check both unit systems, inverses, errors, and display text."""
    compile(SOLVER_PATH.read_text(encoding="utf-8"), str(SOLVER_PATH), "exec")
    module = load_solver()
    si = ("kg/m^3", "m/s", "m", "Pa*s")
    aes = ("lbm/ft^3", "ft/s", "ft", "lbm/(ft*s)")
    for units in (si, aes):
        known = {"rho": 1000.0, "u": 2.0, "D": 0.5, "mu": 0.001}
        re = module.calculate("Re", known, units)
        close(re, 1000000.0)
        values = {"Re": re, "rho": known["rho"], "u": known["u"],
                  "D": known["D"], "mu": known["mu"]}
        for target in ("rho", "u", "D", "mu"):
            inputs = dict(values)
            del inputs[target]
            close(module.calculate(target, inputs, units), values[target])

    text, prompts = run_with(module, ("1", "3", "1000000", "0.001",
                                     "0.5", "0.001"))
    if "u (m/s):" not in text or "rho (kg/m^3): " not in prompts:
        raise AssertionError("SI result or input unit is missing")
    text, prompts = run_with(module, ("2", "5", "1000000", "1000",
                                     "2", "0.5"))
    if "mu (lbm/(ft*s)):" not in text:
        raise AssertionError("AES result unit is missing")
    if any(len(line) > 30 for line in text.splitlines()):
        raise AssertionError("Output line exceeds 30 characters")
    if any(len(prompt) > 30 for prompt in prompts):
        raise AssertionError("Prompt exceeds 30 characters")
    for invalid in (("Re", {"Re": 0, "rho": 1, "D": 1, "mu": 1}),
                    ("rho", {"Re": 1, "u": 0, "D": 1, "mu": 1}),
                    ("mu", {"Re": 0, "rho": 1, "u": 1, "D": 1}),
                    ("Re", {"rho": -1, "u": 1, "D": 1, "mu": 1})):
        try:
            module.calculate(invalid[0], invalid[1], si)
        except (ValueError, ZeroDivisionError):
            pass
        else:
            raise AssertionError("Invalid or zero input was accepted")
    zero_u = module.calculate("u", {"Re": 0, "rho": 1, "D": 1,
                                     "mu": 1}, si)
    close(zero_u, 0.0)
    text, unused = run_with(module, ("1", "1", "1", "0", "1", "1"))
    if "Re (no units):" not in text:
        raise AssertionError("Dimensionless Re label is missing")
    print("REYN desktop checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
