# Electrical carrier conductivity

E = 1.602176634e-19


def main():
    print("Carrier conductivity")
    print("kappa=nv*e*(mue+muh)")
    print("rho=1/kappa")
    print("1: kappa (S/m)")
    print("2: rho (ohm*m)")
    print("3: nv (1/m^3)")
    print("4: mue (m^2/(V*s))")
    print("5: muh (m^2/(V*s))")
    n = input("Select 1-5: ")
    if n not in ("1", "2", "3", "4", "5"):
        print("Invalid choice")
        return
    x = int(n)
    if x == 1:
        nv = float(input("nv 1/m^3: "))
        mue = float(input("mue m^2/(V*s): "))
        muh = float(input("muh m^2/(V*s): "))
        if nv < 0 or mue < 0 or muh < 0:
            print("Use nv,mobility >= 0")
            return
        v = nv * E * (mue + muh)
        rho = 1.0 / v if v > 0 else 0
        if v == 0:
            print("rho is undefined")
            return
        print("kappa S/m")
        print(v)
        print("rho ohm*m")
        print(rho)
        return
    elif x == 2:
        nv = float(input("nv 1/m^3: "))
        mue = float(input("mue m^2/(V*s): "))
        muh = float(input("muh m^2/(V*s): "))
        if nv < 0 or mue < 0 or muh < 0 or nv * (mue + muh) <= 0:
            print("No unique rho")
            return
        v = 1.0 / (nv * E * (mue + muh))
        u = "rho ohm*m"
    else:
        kappa = float(input("kappa S/m: "))
        if x == 3:
            mue = float(input("mue m^2/(V*s): "))
            muh = float(input("muh m^2/(V*s): "))
            if kappa < 0 or mue < 0 or muh < 0:
                print("Use values >= 0")
                return
            d = E * (mue + muh)
            if d == 0:
                print("No unique nv")
                return
            v = kappa / d
            u = "nv 1/m^3"
        else:
            nv = float(input("nv 1/m^3: "))
            other = float(input("Other mobility m^2/(V*s): "))
            if nv < 0 or other < 0 or nv == 0 or kappa / (nv * E) - other < 0:
                print("No valid mobility")
                return
            v = kappa / (nv * E) - other
            u = "mue m^2/(V*s)" if x == 4 else "muh m^2/(V*s)"
    if x == 3 and v < 0:
        print("nv must be >= 0")
        return
    print(u)
    print(v)


def run():
    try:
        main()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Check inputs and numeric range")


if __name__ == "__main__":
    run()
