# Electric field energy density

EPS0 = 8.8541878188e-12


def main():
    print("Field energy density")
    print("u=0.5*er*eps0*Eb^2")
    print("1: u (J/m^3)")
    print("2: er (no units)")
    print("3: Eb (V/m)")
    n = input("Select 1-3: ")
    if n not in ("1", "2", "3"):
        print("Invalid choice")
        return
    x = int(n)
    if x == 1:
        er = float(input("er no units: "))
        eb = float(input("Eb V/m: "))
        if er <= 0 or eb < 0:
            print("Use er > 0, Eb >= 0")
            return
        v = 0.5 * er * EPS0 * eb * eb
        u = "u J/m^3"
    elif x == 2:
        energy = float(input("u J/m^3: "))
        eb = float(input("Eb V/m: "))
        if energy < 0 or eb == 0:
            print("No unique er")
            return
        v = 2 * energy / (EPS0 * eb * eb)
        u = "er no units"
    else:
        energy = float(input("u J/m^3: "))
        er = float(input("er no units: "))
        if energy < 0 or er <= 0:
            print("Use u >= 0, er > 0")
            return
        v = (2 * energy / (er * EPS0)) ** 0.5
        u = "Eb V/m"
    print(u)
    print(v)


def run():
    try:
        main()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Check inputs and numeric range")


if __name__ == "__main__":
    run()
