# Toolkit launcher for the UI experiment.
# Transfer the selected solver modules with this file.
# Calculator imports require a device test.

TOOLS = {
    "materials": (
        "AMOUNT", "CELL_V", "CHAIN", "CONDUCT", "CORRODE", "CRYSTAL",
        "DEGPOLY", "DIFFUSE", "ERF", "FARADAY", "FICK", "FRAC", "HEAT",
        "LATENT", "LINEXP", "MN", "MOLAR", "MW", "NERNST", "OXIDE",
        "PARABOL", "PDI", "POWER", "THDEPTH", "THDIFF", "VOLEXP"
    ),
    "thermo": (
        "activity_coefficients", "antoine_equation", "azeotrope",
        "bilinear_interpolation", "bubble_pressure", "bubble_temperature",
        "dew_pressure", "dew_temperature", "excess_gibbs_temperature",
        "flash_solver", "gibbs_duhem_check", "henry_law",
        "infinite_dilution", "linear_interpolation", "poynting_factor",
        "stability_check"
    ),
    "fluids": ()
}


def run_tool(group, name):
    # Import only the selected tool. Do not load all solvers at startup.
    if group not in TOOLS or name not in TOOLS[group]:
        raise ValueError("Unknown toolkit or solver")
    module = __import__(name)
    return module.run()


def _label(name):
    # Keep each solver choice within the calculator's 30-character line.
    labels = {
        "activity_coefficients": "Activity coefficients",
        "antoine_equation": "Antoine equation",
        "bilinear_interpolation": "Bilinear interpolation",
        "bubble_temperature": "Bubble temperature",
        "excess_gibbs_temperature": "Excess Gibbs temp.",
        "gibbs_duhem_check": "Gibbs-Duhem check",
        "infinite_dilution": "Infinite dilution",
        "linear_interpolation": "Linear interpolation",
        "stability_check": "Stability check",
    }
    if name in labels:
        return labels[name]
    return name[:26]


def _menu(title, rows, prompt):
    print(title)
    for row in rows:
        print(row)
    return input(prompt).strip().lower()


def run():
    """Show the text launcher and run selected toolkit solvers."""
    groups = ("materials", "thermo", "fluids")
    while True:
        choice = _menu("TI-84 Evo Tools", (
            "1: Materials", "2: Thermo", "3: Fluids", "*: Exit"
        ), "Choice: ")
        if choice == "*":
            return
        if choice not in ("1", "2", "3"):
            print("Invalid choice")
            continue

        group = groups[int(choice) - 1]
        names = TOOLS[group]
        page = 0
        page_size = 6
        while True:
            start = page * page_size
            current = names[start:start + page_size]
            rows = ["%s: %s" % (i + 1, _label(name))
                    for i, name in enumerate(current)]
            if not names:
                rows.append("No solvers yet")
            rows.append("-: Previous  +: Next")
            rows.append("/: Subjects  *: Exit")
            page_count = max(1, (len(names) + page_size - 1) // page_size)
            headings = {
                "materials": "Materials",
                "thermo": "Thermo",
                "fluids": "Fluids",
            }
            choice = _menu("%s %d/%d" % (headings[group], page + 1, page_count),
                           rows, "Choice: ")
            if choice == "*":
                return
            if choice == "/":
                break
            if choice == "-":
                if page > 0:
                    page -= 1
                else:
                    print("First page")
                continue
            if choice == "+":
                if start + page_size < len(names):
                    page += 1
                else:
                    print("Last page")
                continue
            if choice.isdigit() and 1 <= int(choice) <= len(current):
                run_tool(group, current[int(choice) - 1])
                continue
            print("Invalid choice")


run()
