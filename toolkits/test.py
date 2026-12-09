import math

# Given data at 55 °C
T = 55.0 + 273.15          # K
R = 8314.0                 # cm^3 * kPa / (mol * K)
P1_sat = 82.37             # kPa
P2_sat = 37.31             # kPa

# Margules parameters: G^E/RT = (A21*x1 + A12*x2)*x1*x2
A21 = 1.42
A12 = 0.59

# Second virial coefficients (cm^3 / mol)
B11 = -963.0
B22 = -1523.0
B12 = 52.0
delta12 = 2 * B12 - B11 - B22

def bubl_p(x1, include_virial=True, tol=1e-9, max_iter=100):
    x2 = 1.0 - x1
    gamma1 = math.exp((x2**2) * (A12 + 2 * (A21 - A12) * x1))
    gamma2 = math.exp((x1**2) * (A21 + 2 * (A12 - A21) * x2))

    phi1, phi2 = 1.0, 1.0
    for _ in range(max_iter):
        P_old = x1 * gamma1 * P1_sat / phi1 + x2 * gamma2 * P2_sat / phi2
        y1 = (x1 * gamma1 * P1_sat) / (phi1 * P_old)
        y2 = 1.0 - y1

        if not include_virial:
            return phi1, phi2, gamma1, gamma2, P_old, y1

        phi1 = math.exp((B11 * (P_old - P1_sat) + P_old * (y2**2) * delta12) / (R * T))
        phi2 = math.exp((B22 * (P_old - P2_sat) + P_old * (y1**2) * delta12) / (R * T))
        P_new = x1 * gamma1 * P1_sat / phi1 + x2 * gamma2 * P2_sat / phi2

        if abs(P_new - P_old) < tol:
            y1 = (x1 * gamma1 * P1_sat) / (phi1 * P_new)
            return phi1, phi2, gamma1, gamma2, P_new, y1

    raise RuntimeError("Did not converge")

print("PART (a) - Modified Raoult's Law (phi_1 = phi_2 = 1)")
print(f"{'x1':>6} {'gamma1':>8} {'gamma2':>8} {'P (kPa)':>10} {'y1':>8}")
for x1 in [0.25, 0.50, 0.75]:
    _, _, g1, g2, P, y1 = bubl_p(x1, include_virial=False)
    print(f"{x1:6.2f} {g1:8.4f} {g2:8.4f} {P:10.3f} {y1:8.5f}")

print("\nPART (b) - Gamma/Phi with Virial Coefficients")
print(f"{'x1':>6} {'phi1':>8} {'phi2':>8} {'gamma1':>8} {'gamma2':>8} {'P (kPa)':>10} {'y1':>8}")
for x1 in [0.25, 0.50, 0.75]:
    phi1, phi2, g1, g2, P, y1 = bubl_p(x1, include_virial=True)
    print(f"{x1:6.2f} {phi1:8.5f} {phi2:8.5f} {g1:8.4f} {g2:8.4f} {P:10.3f} {y1:8.5f}")