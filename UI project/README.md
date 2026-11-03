# UI project

This project has a text menu for the calculator app. The equation programs are in `toolkits`.

## Start the app

Run `APPCALL.py` to show the menu. The menu starts when the file loads.
Choose Materials, Thermo, or Fluids.
The solver menu shows six choices on each page. Type a number and press
Enter to run a solver. Type `-` for the previous page, `+` for the next
page, `/` to return to the subject menu, or `*` to exit. Type `*` in the
subject menu to exit.
Fluids has no solvers yet. The menu shows this when you choose Fluids.

Each menu uses at most eleven display lines. Each menu line has at most
30 characters. The app uses text input and output. It does not use
unverified screen or key modules.

## Call a solver

APPCALL.py provides `run_tool()` for a direct solver call. For example:

```python
from APPCALL import run_tool
run_tool("materials", "HEAT")
```

The dispatcher checks the toolkit and module name. It imports only the
selected solver and calls its `run()` function. Importing APPCALL.py starts
the app menu. Importing a solver does not start a menu. The solver returns
control when it ends.

This app launches the existing text solvers. It does not return equation
results to a drawn UI. The calculator must confirm module imports and file
names before release.

## Repository and calculator layout

- `toolkits/materials_load`: canonical Materials solvers and documentation.
- `toolkits/thermo`: thermodynamics solvers and documentation.
- `toolkits/fluids`: place for future fluid mechanics solvers. No fluid equations are implemented yet.

For desktop checks, the tests add the solver directories to Python's search path. App code does not use desktop path or file APIs.

The calculator must import each selected solver by its exact name in
`APPCALL.TOOLS`. Transfer the required Python programs. Do not assume that
repository folders become calculator packages. Check the calculator's
file-name rules. Thermodynamics files have descriptive names. If transfer
needs short names, change those names and the dispatcher entries together.

## Tests

Run `python "UI project/tests/check_appcall.py"` from the repository root.
Each toolkit has a test script in `toolkits/.tests`. Desktop checks do not
confirm support on the calculator.

## Check UI modules

Transfer `PROBE.py` to the calculator and run it from the Python App.
The file starts the check when it loads. It checks if `ti_draw` and
`ti_system` import. It also checks if the requested names are callable.
The check does not call `get_key` or draw on the screen. A callable name
does not prove that it works on this calculator or OS.

Use the calculator module menu and TI documents to check the `get_key`
call format. Then run a small test on the calculator. Press one key for
each test call. Record the exact value that `get_key` returns. Test the
digits 0 to 9, Enter, Clear, Up, Down, and each needed operator key,
such as +, -, *, /, and ^. Do not use a desktop test as proof of
calculator support. Record the calculator model, OS version, module
names, and returned key values before the app depends on them.
