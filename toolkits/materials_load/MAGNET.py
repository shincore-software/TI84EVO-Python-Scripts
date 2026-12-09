# Magnetization and flux density

MUB = 9.2740100783e-24
MU0 = 1.25663706127e-6


def main():
    print("Magnetization")
    print("Ms=nm*muB/Omega")
    print("Bs=mu0*Ms")
    print("muB is approx.")
    print("1: Ms (A/m)")
    print("2: Bs (T)")
    print("3: nm (1/cell)")
    print("4: Omega (m^3/cell)")
    n = input("Select 1-4: ")
    if n not in ("1", "2", "3", "4"):
        print("Invalid choice")
        return
    x = int(n)
    if x == 1 or x == 2:
        if x == 1:
            nm = float(input("nm Bohr magnetons/cell: "))
            omega = float(input("Omega m^3/cell: "))
            if nm < 0 or omega <= 0:
                print("Use nm >= 0, Omega > 0")
                return
            ms = nm * MUB / omega
            bs = MU0 * ms
        else:
            ms = float(input("Ms A/m: "))
            if ms < 0:
                print("Ms must be >= 0")
                return
            bs = MU0 * ms
        if ms < 0:
            print("Ms must be >= 0")
            return
        v = ms if x == 1 else bs
        u = "Ms A/m" if x == 1 else "Bs T"
    elif x == 3:
        ms = float(input("Ms A/m: "))
        omega = float(input("Omega m^3/cell: "))
        if ms < 0 or omega <= 0:
            print("Use Ms >= 0, Omega > 0")
            return
        v = ms * omega / MUB
        u = "nm 1/cell"
    else:
        ms = float(input("Ms A/m: "))
        nm = float(input("nm 1/cell: "))
        if ms < 0 or nm < 0 or ms == 0:
            print("No unique volume")
            return
        v = nm * MUB / ms
        u = "Omega m^3/cell"
    print(u)
    print(v)
    if x == 1:
        print("Bs T")
        print(bs)


def run():
    try:
        main()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Check inputs and numeric range")


if __name__ == "__main__":
    run()
