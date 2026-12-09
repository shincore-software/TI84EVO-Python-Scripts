# TI-84 Evo Python scripts

This repository contains Python programs for the TI-84 Evo. The Python App uses Python syntax with calculator-specific limits. It does not use every feature from desktop Python.  
  
Please note, this repository is optimized to display well the TI84 EVO. The programs will run on any enabled python enabled TI calculator, but the menus and screens are optimized for a screen size of 30 charaters wide and 11 charaters tall. 

## Enter significant figures with scientific notation

Use scientific notation to show trailing zeros in an input value. Type the significant digits, including trailing zeros, then press **2nd** and **comma** to enter `E`. Type the exponent after `E`.

Example: enter `1.20`, press **2nd**, **comma**, then enter `3`. The value is `1.20E3`, or `1.20 × 10^3`. The two zeros after the decimal show three significant figures.

The `E` notation records the trailing zeros in the input text. Python converts the input to a numeric value. It does not keep track of measurement precision during later calculations.

## Use the programs

- Read the README in the program's folder before you run it.
- Enter values in the units required by the equation and constants.
- Check that the input values and model assumptions match your course problem.

## TI references

- [TI-84 Evo Python guide](https://education.ti.com/en/product-resources/eguides/eguide-84-evo/python)
- [TI Python keypad guide for TI-84 Plus CE Python](https://education.ti.com/-/media/ti/education/files/product-resources/guide/ti-pyappprgg_v570_en.pdf)
- [TI guide to scientific notation entry](https://education.ti.com/en/customer-support/knowledge-base/ti-83-84-plus-family/product-usage/34512)


## Project layout

- [Materials toolkit](toolkits/materials_load/README.md)
- [Thermodynamics toolkit](toolkits/thermo/README.md)
- [Fluids toolkit](toolkits/fluids_load/README.md)
- [UI experiment and app entry](UI%20project/README.md)

Toolkit test scripts are in `toolkits/.tests`. The UI project calls solver modules through their `run()` entry point. Calculator imports remain unverified until tested on the target Evo.
