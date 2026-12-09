"""Check the pipe calculator equations and input paths on desktop Python."""

import contextlib
import importlib.util
import io
import math
from pathlib import Path
import sys
import types


ROOT = Path(__file__).resolve().parents[1]
PIPE_PATH = ROOT / "fluids_load" / "PIPE.py"


def load_pipe():
    """Load PIPE and suppress its start menu."""
    spec = importlib.util.spec_from_file_location("pipe_solver", PIPE_PATH)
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
    if not callable(module.run):
        raise AssertionError("PIPE must provide run()")
    return module


def run_with(module, answers, include_prompts=False):
    """Run one case and return its printed text."""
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
    if include_prompts:
        return output.getvalue(), prompts
    return output.getvalue()


def main():
    """Check pressure drop, iteration output, and zero pressure handling."""
    compile(PIPE_PATH.read_text(encoding="utf-8"), str(PIPE_PATH), "exec")
    module = load_pipe()
    if abs(module.fanning_factor(1, 1000.0, 0.0, 0.1) - 0.016) > 1e-12:
        raise AssertionError("laminar factor is incorrect")
    factor = module.fanning_factor(2, 10000.0, 0.0001, 0.1)
    if not (factor > 0 and factor < 0.1):
        raise AssertionError("turbulent factor is outside its expected range")
    text = run_with(module, ("1", "1", "1000", "0.001", "10", "0.1",
                             "0.01", "2", "0.0001", "1"))
    area = math.pi * 0.01 * 0.01 / 4.0
    velocity = 0.1 / area
    reynolds = 1000.0 * velocity * 0.01 / 0.001
    expected = 2.0 * (16.0 / reynolds) * 10.0 * 1000.0 * velocity ** 2 / 0.01
    lines = text.splitlines()
    drop_index = lines.index("dp (Pa):")
    actual = float(lines[drop_index + 1])
    expected_total = expected + 1000.0 * 9.80665 * 2.0
    if abs(actual - expected_total) > 1e-10 * expected_total:
        raise AssertionError("case 1 pressure drop is incorrect")
    text, prompts = run_with(
        module, ("1", "2", "1000", "0.001", "10", "0.1",
                 "0", "0.0001", "100000", "2", "1000", "0"), True)
    lines = text.splitlines()
    if not all(any(line.startswith(label) for line in lines)
               for label in ("Step ", "Re guess:", "f_F:", "u_m (m/s):",
                             "Re calc:", "Q (m^3/s):")):
        raise AssertionError("case 2 must show each iteration")
    if any(len(line) > 30 for line in lines):
        raise AssertionError("Case 2 output exceeds 30 characters per line")
    if any(len(prompt) > 30 for prompt in prompts):
        raise AssertionError("Case 2 input prompt exceeds 30 characters")
    iteration_index = next(i for i, line in enumerate(lines)
                           if line.startswith("Step "))
    iteration_lines = lines[iteration_index:iteration_index + 6]
    if len(iteration_lines) + 1 > 11:
        raise AssertionError("Case 2 iteration must fit with its prompt")
    if "Enter=next, 0=stop: " not in prompts:
        raise AssertionError("Case 2 must show the iteration control prompt")
    text = run_with(module, ("1", "2", "1000", "0.001", "10", "0.1",
                             "0", "0.0001", "0", "2"))
    if "Check input:" not in text:
        raise AssertionError("zero pressure drop must be rejected")
    text, prompts = run_with(
        module, ("1", "3", "1000", "0.001", "10", "0.01", "0",
                 "0.0001", "10000", "2", "0.1", "0"), True)
    lines = text.splitlines()
    if any(len(line) > 30 for line in lines):
        raise AssertionError("Case 3 output exceeds 30 characters per line")
    if any(len(prompt) > 30 for prompt in prompts):
        raise AssertionError("Case 3 input prompt exceeds 30 characters")
    iteration_index = next(i for i, line in enumerate(lines)
                           if line.startswith("It: "))
    iteration_lines = lines[iteration_index:iteration_index + 7]
    if len(iteration_lines) + 1 > 11:
        raise AssertionError("Case 3 iteration must fit with its prompt")
    if len(iteration_lines) != 7:
        raise AssertionError("Case 3 must show six fields and iteration")
    if not all(":" in line for line in iteration_lines):
        raise AssertionError("Case 3 values must share lines with labels")
    for label in ("D guess (m):", "u_m (m/s):", "Re:", "epsilon/D:",
                  "f_F:", "D calc (m):"):
        if not any(line.startswith(label) for line in iteration_lines):
            raise AssertionError("Case 3 output is missing " + label)
    if "Enter=next, 0=stop: " not in prompts:
        raise AssertionError("Case 3 must show the iteration control prompt")
    actual_d = float(iteration_lines[-1].split(": ", 1)[1])
    guess_re = 1000.0 * (0.01 / (math.pi * 0.1 * 0.1 / 4.0)) * 0.1 / 0.001
    guess_factor = module.fanning_factor(2, guess_re, 0.0001, 0.1)
    expected_d = ((32.0 * guess_factor * 10.0 * 1000.0 * 0.01 ** 2 /
                   (math.pi * math.pi * 10000.0)) ** 0.2)
    if abs(actual_d - expected_d) > 1e-5 * expected_d:
        raise AssertionError("case 3 fifth-root update is incorrect")
    for value in (1.0e308, -1.0e308, 1.0e-308, -1.0e-308):
        shown = module._display_num(value)
        if len(shown) > 13 or "e" not in shown:
            raise AssertionError("Case 3 numeric format must stay compact")
    text = run_with(module, ("1", "2", "1000", "0.001", "10", "0.1",
                             "2", "0.0001", "1000"))
    if "No positive friction dp" not in text:
        raise AssertionError("elevation must reduce available friction dp")
    text = run_with(module, ("2", "1", "62.4", "0.000672", "10", "0.1",
                             "0.5", "3", "0.001", "1"))
    lines = text.splitlines()
    drop_index = lines.index("dp (lbf/ft^2):")
    actual = float(lines[drop_index + 1])
    velocity = 0.1 / (math.pi * 0.5 * 0.5 / 4.0)
    reynolds = 62.4 * velocity * 0.5 / 0.000672
    friction = (2.0 * (16.0 / reynolds) * 10.0 * 62.4 * velocity ** 2 /
                (0.5 * 32.174))
    expected = friction + 62.4 * 32.174 * 3.0 / 32.174
    if abs(actual - expected) > 1e-10 * expected:
        raise AssertionError("AES pressure terms must use gc")
    text = run_with(module, ("2", "2", "62.4", "0.001", "10", "0.5",
                             "0", "0", "100", "2", "1000", "0"))
    lines = text.splitlines()
    q_line = next(line for line in lines if line.startswith("Q (ft^3/s):"))
    actual_q = float(q_line.split(": ", 1)[1])
    guess_factor = module.fanning_factor(2, 1000.0, 0.0, 0.5)
    velocity = math.sqrt(100.0 * 0.5 * 32.174 /
                         (2.0 * guess_factor * 10.0 * 62.4))
    expected_q = velocity * math.pi * 0.5 * 0.5 / 4.0
    if abs(actual_q - expected_q) > 1e-5 * expected_q:
        raise AssertionError("AES flow update must use gc")
    text = run_with(module, ("2", "3", "62.4", "0.000672", "10", "0.1",
                             "0", "0.001", "100", "2", "0.5", "0"))
    lines = text.splitlines()
    d_line = next(line for line in lines if line.startswith("D calc (ft):"))
    actual_d = float(d_line.split(": ", 1)[1])
    guess_velocity = 0.1 / (math.pi * 0.5 * 0.5 / 4.0)
    guess_re = 62.4 * guess_velocity * 0.5 / 0.000672
    guess_factor = module.fanning_factor(2, guess_re, 0.001, 0.5)
    expected_d = ((32.0 * guess_factor * 10.0 * 62.4 * 0.1 ** 2 /
                   (math.pi * math.pi * 32.174 * 100.0)) ** 0.2)
    if abs(actual_d - expected_d) > 1e-5 * expected_d:
        raise AssertionError("AES diameter update must use gc")
    print("PIPE desktop checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
