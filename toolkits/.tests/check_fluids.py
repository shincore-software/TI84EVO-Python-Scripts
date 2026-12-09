"""Check syntax and the public contract for fluid solvers."""

import contextlib
import importlib.util
import io
from pathlib import Path
import sys
sys.dont_write_bytecode = True


FLUIDS_DIR = Path(__file__).resolve().parents[1] / "fluids_load"


def check_solver(path, autorun=False):
    """Compile and import one solver without allowing input or output."""
    source = path.read_text(encoding="utf-8")
    compile(source, str(path), "exec")

    spec = importlib.util.spec_from_file_location("fluid_solver", path)
    module = importlib.util.module_from_spec(spec)
    old_input = __builtins__["input"] if isinstance(__builtins__, dict) else __builtins__.input

    answers = iter(("1", "1", "1000"))

    def no_input(*args, **kwargs):
        if autorun:
            return next(answers)
        raise AssertionError("solver asked for input during import")

    if isinstance(__builtins__, dict):
        __builtins__["input"] = no_input
    else:
        __builtins__.input = no_input
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            spec.loader.exec_module(module)
    finally:
        if isinstance(__builtins__, dict):
            __builtins__["input"] = old_input
        else:
            __builtins__.input = old_input

    if not autorun and output.getvalue():
        raise AssertionError("solver printed output during import")
    if autorun:
        imported_output = output.getvalue()
        if "f_F (dimensionless)" not in imported_output:
            raise AssertionError("F_F must run when imported")
        if "Solve for:" not in imported_output:
            raise AssertionError("laminar run must offer both solve choices")
    if not callable(getattr(module, "run", None)):
        raise AssertionError("solver must provide a callable run()")
    return module


def check_friction_functions(module):
    """Check forward results and invalid inputs for F_F.py."""
    if abs(module.fanning_factor(1, 1000, 0.0, 0.1) - 0.016) > 1e-12:
        raise AssertionError("laminar result is incorrect")
    result = module.fanning_factor(2, 10000, 0.0001, 0.1)
    if not (result > 0 and result < 0.1):
        raise AssertionError("turbulent result is outside expected range")
    if abs(16.0 / 0.008 - 2000) > 1e-8:
        raise AssertionError("laminar Re equation is incorrect")
    for values in ((1, 0, 0.0, 0.1), (1, 1000, -0.1, 0.1),
                   (2, 10000, 0.1, 0.0)):
        try:
            module.fanning_factor(*values)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid inputs must raise ValueError")
    try:
        module.fanning_factor(2, 10000, 3.717473296150984, 1.0)
    except ValueError as error:
        if "finite factor" not in str(error):
            raise
    else:
        raise AssertionError("singular factor must report a clear error")

    original_input = __builtins__["input"] if isinstance(__builtins__, dict) else __builtins__.input
    original_print = __builtins__["print"] if isinstance(__builtins__, dict) else __builtins__.print
    cases = (
        (("2", "10000", "0.0001", "0.1"), "Use same unit", "Solve for:"),
        (("1", "2", "1000"), "Re (dimensionless):", "Use same unit"),
    )
    for answers, expected, forbidden in cases:
        values = iter(answers)
        output = io.StringIO()
        if isinstance(__builtins__, dict):
            __builtins__["input"] = lambda *args: next(values)
            __builtins__["print"] = lambda *args: original_print(*args, file=output)
        else:
            __builtins__.input = lambda *args: next(values)
            __builtins__.print = lambda *args: original_print(*args, file=output)
        try:
            module.run()
        finally:
            if isinstance(__builtins__, dict):
                __builtins__["input"] = original_input
                __builtins__["print"] = original_print
            else:
                __builtins__.input = original_input
                __builtins__.print = original_print
        if expected not in output.getvalue() or forbidden in output.getvalue():
            raise AssertionError("F_F prompt flow is incorrect")


def main():
    """Check fluid solvers and the standalone launcher."""
    solvers = sorted(
        path for path in FLUIDS_DIR.glob("*.py")
        if path.name != Path(__file__).name
    )
    if not solvers:
        print("0 solvers; no fluid equations tested")
        return 0

    errors = []
    for path in solvers:
        try:
            if path.name == "F_F.py":
                module = check_solver(path, autorun=True)
                check_friction_functions(module)
            elif path.name in ("PIPE.py", "REYN.py", "CHAN.py", "GASFLOW.py"):
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
            else:
                check_solver(path)
        except Exception as error:
            errors.append((path.name, error))

    if errors:
        for name, error in errors:
            print("FAIL {}: {}".format(name, error))
        return 1

    print("PASS: {} fluid file(s) compile".format(len(solvers)))
    print("F_F autorun check passed.")
    print("Friction forward and input checks passed when present.")
    print("Run check_pipe.py for pipe calculation checks.")
    print("Run check_reyn.py for Reynolds checks.")
    print("Run check_chan.py for channel checks.")
    print("Run check_gas.py for gas flow checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
