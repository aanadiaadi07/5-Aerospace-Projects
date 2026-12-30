
# ============================================================
# STEP 1: IMPORT LIBRARIES
# ============================================================

import numpy as np
import matplotlib.pyplot as plt

from scipy.integrate import solve_ivp


# ============================================================
# STEP 2: DEFINE CONSTANTS AND ROCKET PARAMETERS
# ============================================================

# Rocket parameters
v_e = 3000.0          # Effective exhaust velocity (m/s)
m_initial = 100.0     # Initial total rocket mass (kg)
delta_m = 0.1         # Propellant mass flow rate (kg/s)

# Initial rocket velocity
v_initial = 0.0       # Initial velocity (m/s)

# Time range for integration
t_start = 0.0
t_end = 10.0
t_span = (t_start, t_end)

# Number of evaluation points
num_points = 1000

# Time evaluation array
t_eval = np.linspace(t_start, t_end, num_points)


# ============================================================
# STEP 3: DEFINE THE ROCKET EQUATION
# ============================================================

def rocket_equation(t, v):
    """
    Defines the differential equation governing rocket velocity.

    Parameters
    ----------
    t : float
        Current time (seconds).

    v : array
        Current rocket velocity (m/s).

    Returns
    -------
    list
        Rate of change of rocket velocity (m/s²).

    Mathematical model:

        dv/dt = (ve * delta_m) / m(t)

    Where:

        m(t) = m_initial - delta_m * t
    """

    # Calculate instantaneous rocket mass
    current_mass = m_initial - delta_m * t

    # Prevent physically invalid mass values
    if current_mass <= 0:
        raise ValueError("Rocket mass cannot be zero or negative.")

    # Calculate rate of change of velocity
    dv_dt = (v_e * delta_m) / current_mass

    return [dv_dt]


# ============================================================
# STEP 4: SOLVE THE DIFFERENTIAL EQUATION
# ============================================================

# Numerically integrate the rocket equation
solution = solve_ivp(
    fun=rocket_equation,
    t_span=t_span,
    y0=[v_initial],
    t_eval=t_eval,
    method="RK45",
    rtol=1e-9,
    atol=1e-11
)

# Check whether numerical integration was successful
if not solution.success:
    raise RuntimeError(
        f"Numerical integration failed: {solution.message}"
    )

# Extract numerical results
t_eval = solution.t
v_numerical = solution.y[0]


# ============================================================
# STEP 5: CALCULATE ROCKET MASS OVER TIME
# ============================================================

# Calculate remaining rocket mass
mass_over_time = m_initial - delta_m * t_eval

# Validate mass values
if np.any(mass_over_time <= 0):
    raise ValueError("Invalid rocket mass encountered.")


# ============================================================
# STEP 6: CALCULATE ANALYTICAL ROCKET EQUATION
# ============================================================

"""
The analytical Tsiolkovsky Rocket Equation is:

    delta_v = ve * ln(m_initial / m_final)

For constant exhaust velocity and mass flow rate:

    m(t) = m_initial - delta_m * t

Therefore:

    v(t) = v_initial + ve * ln(m_initial / m(t))
"""

v_analytical = (
    v_initial
    + v_e * np.log(m_initial / mass_over_time)
)


# ============================================================
# STEP 7: CALCULATE NUMERICAL ERRORS
# ============================================================

# Absolute difference between numerical and analytical solutions
absolute_error = np.abs(v_numerical - v_analytical)

# Maximum absolute error
max_error = np.max(absolute_error)

# Mean absolute error
mean_error = np.mean(absolute_error)

# Final velocity
final_velocity = v_numerical[-1]

# Final rocket mass
final_mass = mass_over_time[-1]

# Total velocity change
delta_v = final_velocity - v_initial

# Calculate ideal theoretical velocity change
theoretical_delta_v = (
    v_e * np.log(m_initial / final_mass)
)


# ============================================================
# STEP 8: DISPLAY NUMERICAL RESULTS
# ============================================================

print("\n" + "=" * 60)
print("          ROCKET EQUATION NUMERICAL SOLVER")
print("=" * 60)

print("\nROCKET PARAMETERS")
print("-" * 60)

print(f"Effective exhaust velocity : {v_e:.2f} m/s")
print(f"Initial rocket mass        : {m_initial:.2f} kg")
print(f"Mass flow rate             : {delta_m:.4f} kg/s")
print(f"Initial velocity           : {v_initial:.2f} m/s")

print("\nSIMULATION PARAMETERS")
print("-" * 60)

print(f"Initial time               : {t_start:.2f} seconds")
print(f"Final time                 : {t_end:.2f} seconds")
print(f"Evaluation points          : {num_points}")
print(f"Integration method         : RK45")

print("\nSIMULATION RESULTS")
print("-" * 60)

print(f"Final rocket mass          : {final_mass:.6f} kg")
print(f"Final rocket velocity      : {final_velocity:.6f} m/s")
print(f"Velocity change            : {delta_v:.6f} m/s")
print(f"Theoretical velocity       : {theoretical_delta_v:.6f} m/s")

print("\nNUMERICAL ACCURACY")
print("-" * 60)

print(f"Maximum absolute error     : {max_error:.12e} m/s")
print(f"Mean absolute error        : {mean_error:.12e} m/s")

print("\n" + "=" * 60)
print("          SIMULATION COMPLETED SUCCESSFULLY")
print("=" * 60)


# ============================================================
# STEP 9: PLOT NUMERICAL AND ANALYTICAL VELOCITY
# ============================================================

plt.figure(figsize=(10, 6))

plt.plot(
    t_eval,
    v_numerical,
    color="blue",
    linewidth=2.5,
    label="Numerical Solution (solve_ivp)"
)

plt.plot(
    t_eval,
    v_analytical,
    color="red",
    linestyle="--",
    linewidth=2,
    label="Analytical Solution"
)

plt.xlabel("Time (seconds)", fontsize=12)
plt.ylabel("Rocket Velocity (m/s)", fontsize=12)

plt.title(
    "Rocket Velocity vs Time",
    fontsize=16,
    fontweight="bold"
)

plt.grid(True, linestyle="--", alpha=0.6)
plt.legend(fontsize=10)

plt.tight_layout()


# ============================================================
# STEP 10: PLOT ROCKET MASS OVER TIME
# ============================================================

plt.figure(figsize=(10, 6))

plt.plot(
    t_eval,
    mass_over_time,
    color="green",
    linewidth=2.5,
    label="Rocket Mass"
)

plt.xlabel("Time (seconds)", fontsize=12)
plt.ylabel("Rocket Mass (kg)", fontsize=12)

plt.title(
    "Rocket Mass vs Time",
    fontsize=16,
    fontweight="bold"
)

plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()

plt.tight_layout()


# ============================================================
# STEP 11: PLOT VELOCITY ERROR
# ============================================================

plt.figure(figsize=(10, 6))

plt.plot(
    t_eval,
    absolute_error,
    color="purple",
    linewidth=2,
    label="Absolute Numerical Error"
)

plt.xlabel("Time (seconds)", fontsize=12)
plt.ylabel("Absolute Error (m/s)", fontsize=12)

plt.title(
    "Numerical Solver Accuracy",
    fontsize=16,
    fontweight="bold"
)

plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()

plt.tight_layout()


# ============================================================
# STEP 12: DISPLAY ALL GRAPHS
# ============================================================

plt.show()