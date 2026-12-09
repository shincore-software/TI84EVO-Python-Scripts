# rho=n*A/(a^3*NA); R is entered in nm, rho is in g/cm^3


def _run():
    print("Crystal density")
    print("rho=n*A/(a^3*NA)")
    print("BCC: a=4*R/sqrt(3)")
    print("FCC: a=2*sqrt(2)*R")
    print("1: rho (g/cm^3)")
    print("2: R (nm)")
    print("3: A (g/mol)")
    mode = input("Select 1-3: ")
    if mode not in ("1", "2", "3"):
        print("Select 1-3")
        return
    print("Crystal type")
    print("1: BCC")
    print("2: FCC")
    crystal = input("Select 1-2: ")
    if crystal == "1":
        n = 2.0
        factor = 4.0 / (3.0 ** 0.5)
    elif crystal == "2":
        n = 4.0
        factor = 2.0 * (2.0 ** 0.5)
    else:
        print("Select BCC or FCC")
        return
    na = 6.02214076e23
    if mode != "1":
        rho = float(input("rho g/cm^3: "))
        if rho <= 0:
            print("rho must be > 0")
            return
    if mode != "2":
        radius = float(input("R nm: "))
        if radius <= 0:
            print("R must be > 0")
            return
    if mode != "3":
        mass = float(input("A g/mol: "))
        if mass <= 0:
            print("A must be > 0")
            return
    if mode == "1":
        cell_cm = factor * radius * 1.0e-7
        result = n * mass / (cell_cm * cell_cm * cell_cm * na)
        label = "rho g/cm^3"
    elif mode == "2":
        cell_cm = (n * mass / (rho * na)) ** (1.0 / 3.0)
        result = cell_cm * 1.0e7 / factor
        label = "R nm"
    else:
        cell_cm = factor * radius * 1.0e-7
        result = rho * cell_cm * cell_cm * cell_cm * na / n
        label = "A g/mol"
    print(label + "=\n" + str(result))


def run():
    try:
        _run()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Invalid values")


if __name__ == "__main__":
    run()
