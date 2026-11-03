# Fluids

This folder holds fluid mechanics programs for the TI-84 Evo Python App.

There are no fluid mechanics programs in this folder yet. Do not add an empty
program as a placeholder.

When you add a solver, describe its equation, purpose, inputs, units, and use
steps here. Give each solver a public `run()` function. Keep prompts and
calculator output inside `run()`. Importing a solver must not ask for input or
print output. The UI project can call `run()` on a solver after the solver is
ready.

The desktop check at `toolkits/.tests/check_fluids.py` checks Python syntax and this
import-safe `run()` contract. It does not check equation results. It uses
desktop Python and cannot confirm TI-84 Evo support. Flat TI imports in the UI
project are unverified on the calculator.
