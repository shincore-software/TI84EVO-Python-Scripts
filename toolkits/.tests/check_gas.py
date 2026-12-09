"""Check gas flow equations and calculator display limits."""

import contextlib
import importlib.util
import io
import math
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SOLVER = ROOT / "fluids_load" / "GASFLOW.py"


def load_solver():
    spec = importlib.util.spec_from_file_location("gas_flow_solver", SOLVER)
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


def close(actual, expected, message):
    if abs(actual - expected) > 3e-6 * max(abs(expected), 1e-300):
        raise AssertionError(message + ": " + str(actual) + " != " + str(expected))


def main():
    compile(SOLVER.read_text(encoding="utf-8"), str(SOLVER), "exec")
    gas = load_solver()
    gamma = 1.4
    critical = gas.critical_ratio(gamma)
    close(critical, (2.0 / 2.4) ** 3.5, "critical ratio")
    si = gas.mass_flow(1, 1, 0.8, 0.01, 500000.0, 300000.0,
                       0.028, 8.314462618, 300.0, gamma, 1.0)
    # Convert the same gas and state to AES units.
    aes = gas.mass_flow(1, 2, 0.8, 0.01 * 10.7639104167,
                        500000.0 / 47.88025898, 300000.0 / 47.88025898,
                        0.028 * 453.59237 * 2.20462262185, 1545.35,
                        300.0 * 1.8, gamma, 32.174)
    close(aes / 2.20462262185, si, "SI and AES unchoked conversion")
    si_choked = gas.mass_flow(2, 1, 1.0, 0.02, 500000.0,
                              None, 0.028,
                              8.314462618, 300.0, gamma, 1.0)
    aes_choked = gas.mass_flow(2, 2, 1.0, 0.02 * 10.7639104167,
                               500000.0 / 47.88025898,
                               None,
                               28.0, 1545.35,
                               540.0, gamma, 32.174)
    close(aes_choked / 2.20462262185, si_choked,
          "SI and AES choked conversion")
    # Check analytic flow, coefficient, and area results.
    base = gas.mass_flow(1, 1, 1.0, 1.0, 500000.0, 300000.0,
                         0.028, 8.314462618, 300.0, gamma, 1.0)
    close(gas.mass_flow(1, 1, 0.8, 0.01, 500000.0, 300000.0,
                        0.028, 8.314462618, 300.0, gamma, 1.0),
          0.008 * base, "flow scale")
    try:
        gas.mass_flow(1, 1, 1, 1, 500000, critical * 0.9 * 500000,
                      0.028, 8.314462618, 300, gamma, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("choked state must be rejected in unchoked mode")
    try:
        gas.mass_flow(1, 1, 1, 1, 500000, 500001, 0.028,
                      8.314462618, 300, gamma, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("downstream pressure above upstream was accepted")
    text, prompts = run_with(gas, ("1", "1", "1", "0.8", "0.01",
                                   "500000", "300000", "0.028", "300",
                                   "1.4"))
    lines = text.splitlines()
    if any(len(line) > 30 for line in lines + prompts):
        raise AssertionError("calculator text exceeds 30 characters")
    if "Unchoked" not in lines or not any(line.startswith("Qm (kg/s)") for line in lines):
        raise AssertionError("output must name mode and flow units")
    text, prompts = run_with(gas, ("1", "2", "1", "0.8", "0.01",
                                   "500000", "0.028", "300", "1.4"))
    if any(prompt.startswith("P abs") for prompt in prompts):
        raise AssertionError("choked mode must not ask for downstream pressure")
    choked_flow = gas.mass_flow(2, 1, 0.8, 0.01, 500000, None,
                                0.028, 8.314462618, 300, gamma, 1)
    target_flow = choked_flow
    inverse_cases = (
        (2, ("1", "2", "2", "0.01", "500000", "0.028", "300",
             "1.4", str(target_flow)), "Co (no units):", 0.8, "Co (no units):"),
        (3, ("1", "2", "3", "0.8", "500000", "0.028", "300",
             "1.4", str(target_flow)), "A (m^2):", 0.01, "A (m^2):"),
        (4, ("1", "2", "4", "0.8", "0.01", "500000", "0.028",
             "1.4", str(target_flow)), "T0 (K):", 300.0, "T0 (K):"),
        (5, ("1", "2", "5", "0.8", "0.01", "500000", "300",
             "1.4", str(target_flow)), "M (kg/mol):", 0.028, "M (kg/mol):"),
        (6, ("1", "2", "6", "0.8", "0.01", "0.028", "300",
             "1.4", str(target_flow)), "P0 abs (Pa):", 500000.0,
         "P0 abs (Pa):"),
    )
    for target, answers, label, expected, missing_prompt in inverse_cases:
        text, prompts = run_with(gas, answers)
        lines = text.splitlines()
        index = lines.index(label)
        close(float(lines[index + 1]), expected, "choked inverse " + label)
        if missing_prompt in prompts:
            raise AssertionError("unknown must not be requested: " + missing_prompt)
    text, _ = run_with(gas, ("1", "1", "1", "0.8", "0.01",
                             "500000", str(critical * 0.9 * 500000),
                             "0.028", "300", "1.4"))
    if "Choked: select choked" not in text:
        raise AssertionError("unchoked selection must report choked state")
    print("Gas flow desktop checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
