"""Check syntax and the public contract for fluid solvers."""

import contextlib
import importlib.util
import io
from pathlib import Path
import sys
sys.dont_write_bytecode = True


FLUIDS_DIR = Path(__file__).resolve().parents[1] / "fluids"


def check_solver(path):
    """Compile and import one solver without allowing input or output."""
    source = path.read_text(encoding="utf-8")
    compile(source, str(path), "exec")

    spec = importlib.util.spec_from_file_location("fluid_solver", path)
    module = importlib.util.module_from_spec(spec)
    old_input = __builtins__["input"] if isinstance(__builtins__, dict) else __builtins__.input

    def no_input(*args, **kwargs):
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

    if output.getvalue():
        raise AssertionError("solver printed output during import")
    if not callable(getattr(module, "run", None)):
        raise AssertionError("solver must provide a callable run()")


def main():
    """Check all Python files in the fluids toolkit."""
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
            check_solver(path)
        except Exception as error:
            errors.append((path.name, error))

    if errors:
        for name, error in errors:
            print("FAIL {}: {}".format(name, error))
        return 1

    print("PASS: {} solver(s) compile and meet the import-safe run() contract".format(len(solvers)))
    print("Equation results were not tested.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
