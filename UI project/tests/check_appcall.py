"""Check the toolkit launcher on desktop Python."""
from pathlib import Path
import importlib.util
import sys
sys.dont_write_bytecode = True
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "toolkits" / name) for name in ("materials_load", "thermo", "fluids")]
spec = importlib.util.spec_from_file_location("APPCALL", ROOT / "UI project" / "APPCALL.py")
app = importlib.util.module_from_spec(spec)
startup_output = StringIO()
with patch("builtins.input", side_effect=["*"]), redirect_stdout(startup_output):
    spec.loader.exec_module(app)
assert "TI-84 Evo Tools" in startup_output.getvalue()
assert app.TOOLS["fluids"] == ()
assert callable(app.run)
for group, names in app.TOOLS.items():
    for name in names:
        with patch("builtins.input", side_effect=AssertionError("Input during import")), redirect_stdout(StringIO()) as output:
            module = __import__(name)
        assert output.getvalue() == "", name
        assert callable(module.run), name
with patch("builtins.input", side_effect=["1", "2", "3", "500", "300"]), redirect_stdout(StringIO()) as output:
    app.run_tool("materials", "HEAT")
assert "1200" in output.getvalue(), output.getvalue()
with patch("builtins.input", side_effect=["1", "0", "1", "0", "1"]), redirect_stdout(StringIO()) as output:
    app.run_tool("thermo", "antoine_equation")
assert "Pressure P" in output.getvalue()

# Subject headings use supported literal labels.
with patch("builtins.input", side_effect=["1", "/", "*"]), redirect_stdout(StringIO()) as output:
    app.run()
assert "Materials 1/5" in output.getvalue()

# The app menu keeps each displayed menu within 11 lines.
menu_output = StringIO()
answers = iter(["2", "+", "-", "/", "*"])
last_line_count = 0
def menu_input(prompt):
    global last_line_count
    lines = menu_output.getvalue().splitlines()
    assert len(lines) - last_line_count + 1 <= 11, lines
    last_line_count = len(lines)
    assert len(prompt) <= 30, prompt
    return next(answers)
with patch("builtins.input", side_effect=menu_input), redirect_stdout(menu_output):
    app.run()
assert "Thermo 1/3" in menu_output.getvalue()
assert "Thermo 2/3" in menu_output.getvalue()
assert "-: Previous  +: Next" in menu_output.getvalue()
assert "/: Subjects  *: Exit" in menu_output.getvalue()
assert "*: Exit" in menu_output.getvalue()
assert menu_output.getvalue().count("Thermo 1/3") == 2

# Empty tool groups remain usable and return to the subject menu.
with patch("builtins.input", side_effect=["3", "/", "*"]), redirect_stdout(StringIO()) as output:
    app.run()
assert "No solvers yet" in output.getvalue()
try:
    app.run_tool("fluids", "missing")
    raise AssertionError("Unknown tool was accepted")
except ValueError:
    pass
print("App launcher: startup, headings, toolkit calls, and invalid selection passed.")
