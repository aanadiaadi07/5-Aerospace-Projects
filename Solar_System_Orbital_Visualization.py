import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D

# ============================================================
# 1. PLANETARY DATA
# ============================================================

planet_names = [
    "Mercury",
    "Venus",
    "Earth",
    "Mars",
    "Jupiter",
    "Saturn",
    "Uranus",
    "Neptune"
]

# Semi-major axis (Astronomical Units)
semi_major_axis = np.array([
    0.39,
    0.72,
    1.00,
    1.52,
    5.20,
    9.58,
    19.22,
    30.05
])

# Orbital periods (Earth years)
orbit_period = np.array([
    0.24,
    0.62,
    1.00,
    1.88,
    11.86,
    29.46,
    84.01,
    164.80
])

# Orbital eccentricity
eccentricity = np.array([
    0.2056,
    0.0067,
    0.0167,
    0.0934,
    0.0489,
    0.0565,
    0.0461,
    0.0086
])

# Orbital inclination (degrees)
inclination = np.array([
    7.005,
    3.394,
    0.000,
    1.850,
    1.305,
    2.485,
    0.772,
    1.769
])

# Planet colors
planet_colors = [
    "#A9A9A9",
    "#E6B566",
    "#3498DB",
    "#E74C3C",
    "#D4A373",
    "#E5C07B",
    "#76D7C4",
    "#4169E1"
]

# Planet sizes (visual representation)
planet_sizes = [
    35,
    55,
    65,
    45,
    180,
    150,
    110,
    105
]

# ============================================================
# 2. GLOBAL VISUALIZATION SETTINGS
# ============================================================

plt.style.use("dark_background")

BACKGROUND_COLOR = "#050816"
ORBIT_COLOR = "#555555"
SUN_COLOR = "#FFD700"

THETA = np.linspace(0, 2 * np.pi, 500)

# ============================================================
# 3. 2D SOLAR SYSTEM VISUALIZATION
# ============================================================

def visualize_2d():

    fig, ax = plt.subplots(figsize=(12, 12))

    fig.patch.set_facecolor(BACKGROUND_COLOR)
    ax.set_facecolor(BACKGROUND_COLOR)

    # Plot the Sun
    ax.scatter(
        0,
        0,
        color=SUN_COLOR,
        s=500,
        edgecolors="orange",
        linewidths=2,
        label="Sun",
        zorder=10
    )

    # Plot planetary orbits
    for i, planet in enumerate(planet_names):

        orbital_radius = semi_major_axis[i]

        orbit_x = orbital_radius * np.cos(THETA)
        orbit_y = orbital_radius * np.sin(THETA)

        ax.plot(
            orbit_x,
            orbit_y,
            color=planet_colors[i],
            linewidth=1.2,
            alpha=0.65,
            label=planet
        )

        # Plot planets at their initial positions
        ax.scatter(
            orbital_radius,
            0,
            color=planet_colors[i],
            s=planet_sizes[i],
            edgecolors="white",
            linewidths=0.5,
            zorder=5
        )

        # Planet labels
        ax.text(
            orbital_radius,
            0.25,
            planet,
            fontsize=8,
            color="white",
            ha="center"
        )

    # Graph formatting
    ax.set_aspect("equal", adjustable="box")

    ax.set_xlabel(
        "Distance (AU)",
        fontsize=12,
        color="white"
    )

    ax.set_ylabel(
        "Distance (AU)",
        fontsize=12,
        color="white"
    )

    ax.set_title(
        "SOLAR SYSTEM - 2D ORBITAL VISUALIZATION",
        fontsize=17,
        fontweight="bold",
        color="white",
        pad=20
    )

    ax.set_xlim(-33, 33)
    ax.set_ylim(-33, 33)

    ax.grid(
        True,
        color="gray",
        linestyle="--",
        alpha=0.25
    )

    ax.legend(
        loc="upper right",
        fontsize=9,
        facecolor="#101827",
        edgecolor="white"
    )

    plt.tight_layout()
    plt.show()


# ============================================================
# 4. 3D SOLAR SYSTEM VISUALIZATION
# ============================================================

def visualize_3d():

    fig = plt.figure(figsize=(14, 12))

    fig.patch.set_facecolor(BACKGROUND_COLOR)

    ax = fig.add_subplot(111, projection="3d")

    ax.set_facecolor(BACKGROUND_COLOR)

    # Plot the Sun
    ax.scatter(
        0,
        0,
        0,
        color=SUN_COLOR,
        s=500,
        edgecolors="orange",
        linewidths=2,
        label="Sun"
    )

    # Plot planetary orbits
    for i, planet in enumerate(planet_names):

        orbital_radius = semi_major_axis[i]

        orbit_theta = np.linspace(0, 2 * np.pi, 500)

        x = orbital_radius * np.cos(orbit_theta)

        y = orbital_radius * np.sin(orbit_theta)

        z = np.zeros_like(x)

        # Apply orbital inclination
        angle = np.radians(inclination[i])

        y_inclined = y * np.cos(angle)

        z_inclined = y * np.sin(angle)

        # Draw orbit
        ax.plot(
            x,
            y_inclined,
            z_inclined,
            color=planet_colors[i],
            linewidth=1.2,
            alpha=0.65,
            label=planet
        )

        # Plot planet
        ax.scatter(
            orbital_radius,
            0,
            0,
            color=planet_colors[i],
            s=planet_sizes[i],
            edgecolors="white",
            linewidths=0.5
        )

    # Axis labels
    ax.set_xlabel("X Distance (AU)", fontsize=11)
    ax.set_ylabel("Y Distance (AU)", fontsize=11)
    ax.set_zlabel("Z Distance (AU)", fontsize=11)

    ax.set_title(
        "SOLAR SYSTEM - 3D ORBITAL VISUALIZATION",
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    ax.set_xlim(-33, 33)
    ax.set_ylim(-33, 33)
    ax.set_zlim(-5, 5)

    ax.view_init(elev=25, azim=35)

    ax.legend(
        loc="upper left",
        fontsize=9
    )

    plt.tight_layout()
    plt.show()


# ============================================================
# 5. PLANETARY ORBITAL INFORMATION
# ============================================================

def display_planetary_data():

    print("\n" + "=" * 75)
    print("                  SOLAR SYSTEM PLANETARY DATA")
    print("=" * 75)

    print(
        f"{'Planet':<12}"
        f"{'Distance (AU)':<18}"
        f"{'Period (Years)':<18}"
        f"{'Eccentricity':<16}"
        f"{'Inclination':<12}"
    )

    print("-" * 75)

    for i in range(len(planet_names)):

        print(
            f"{planet_names[i]:<12}"
            f"{semi_major_axis[i]:<18.2f}"
            f"{orbit_period[i]:<18.2f}"
            f"{eccentricity[i]:<16.4f}"
            f"{inclination[i]:<12.3f}"
        )

    print("=" * 75)


# ============================================================
# 6. ANIMATED SOLAR SYSTEM
# ============================================================

def animate_solar_system():

    fig, ax = plt.subplots(figsize=(12, 12))

    fig.patch.set_facecolor(BACKGROUND_COLOR)
    ax.set_facecolor(BACKGROUND_COLOR)

    ax.set_aspect("equal")

    ax.set_xlim(-33, 33)
    ax.set_ylim(-33, 33)

    ax.set_xlabel("Distance (AU)")
    ax.set_ylabel("Distance (AU)")

    ax.set_title(
        "ANIMATED SOLAR SYSTEM ORBITAL MOTION",
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    ax.grid(
        True,
        linestyle="--",
        alpha=0.2
    )

    # Sun
    ax.scatter(
        0,
        0,
        color=SUN_COLOR,
        s=500,
        edgecolors="orange",
        label="Sun",
        zorder=10
    )

    # Draw orbital paths
    for i in range(len(planet_names)):

        radius = semi_major_axis[i]

        x = radius * np.cos(THETA)
        y = radius * np.sin(THETA)

        ax.plot(
            x,
            y,
            color=planet_colors[i],
            alpha=0.45,
            linewidth=1
        )

    # Planet objects
    planets = []

    for i in range(len(planet_names)):

        planet, = ax.plot(
            [],
            [],
            marker="o",
            markersize=max(4, np.sqrt(planet_sizes[i]) / 2),
            color=planet_colors[i],
            linestyle="None",
            label=planet_names[i]
        )

        planets.append(planet)

    # Simulation time
    simulation_time = 0

    time_text = ax.text(
        0.02,
        0.96,
        "",
        transform=ax.transAxes,
        fontsize=11,
        color="white"
    )

    # Animation initialization
    def initialize():

        for planet in planets:

            planet.set_data([], [])

        time_text.set_text("")

        return planets + [time_text]

    # Animation update
    def update(frame):

        nonlocal simulation_time

        simulation_time = frame * 0.01

        for i, planet in enumerate(planets):

            radius = semi_major_axis[i]

            period = orbit_period[i]

            angular_velocity = 2 * np.pi / period

            angle = angular_velocity * simulation_time

            x = radius * np.cos(angle)

            y = radius * np.sin(angle)

            planet.set_data([x], [y])

        time_text.set_text(
            f"Simulation Time: {simulation_time:.2f} Earth Years"
        )

        return planets + [time_text]

    animation = FuncAnimation(
        fig,
        update,
        frames=1000,
        init_func=initialize,
        interval=30,
        blit=True,
        repeat=True
    )

    plt.tight_layout()

    plt.show()

    return animation


# ============================================================
# 7. ORBITAL PERIOD COMPARISON
# ============================================================

def plot_orbital_periods():

    fig, ax = plt.subplots(figsize=(12, 7))

    fig.patch.set_facecolor(BACKGROUND_COLOR)
    ax.set_facecolor(BACKGROUND_COLOR)

    bars = ax.bar(
        planet_names,
        orbit_period,
        color=planet_colors,
        edgecolor="white",
        linewidth=0.7
    )

    # Display numerical values
    for bar in bars:

        height = bar.get_height()

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{height:.2f}",
            ha="center",
            va="bottom",
            fontsize=9
        )

    ax.set_title(
        "PLANETARY ORBITAL PERIOD COMPARISON",
        fontsize=15,
        fontweight="bold",
        pad=20
    )

    ax.set_xlabel("Planets", fontsize=12)

    ax.set_ylabel(
        "Orbital Period (Earth Years)",
        fontsize=12
    )

    ax.set_yscale("log")

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.3
    )

    plt.xticks(rotation=20)

    plt.tight_layout()
    plt.show()


# ============================================================
# 8. ORBITAL DISTANCE COMPARISON
# ============================================================

def plot_orbital_distances():

    fig, ax = plt.subplots(figsize=(12, 7))

    fig.patch.set_facecolor(BACKGROUND_COLOR)
    ax.set_facecolor(BACKGROUND_COLOR)

    bars = ax.barh(
        planet_names,
        semi_major_axis,
        color=planet_colors,
        edgecolor="white"
    )

    for bar in bars:

        width = bar.get_width()

        ax.text(
            width + 0.3,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.2f} AU",
            va="center",
            fontsize=9
        )

    ax.set_title(
        "PLANETARY ORBITAL DISTANCE COMPARISON",
        fontsize=15,
        fontweight="bold",
        pad=20
    )

    ax.set_xlabel("Semi-Major Axis (AU)")

    ax.set_ylabel("Planets")

    ax.grid(
        axis="x",
        linestyle="--",
        alpha=0.3
    )

    plt.tight_layout()
    plt.show()


# ============================================================
# 9. MAIN PROGRAM
# ============================================================

def main():

    while True:

        print("\n")
        print("=" * 55)
        print("          SOLAR SYSTEM VISUALIZATION PROJECT")
        print("=" * 55)

        print("1. Display Planetary Data")
        print("2. 2D Solar System Visualization")
        print("3. 3D Solar System Visualization")
        print("4. Animated Solar System")
        print("5. Orbital Period Comparison")
        print("6. Orbital Distance Comparison")
        print("7. Run All Static Visualizations")
        print("0. Exit")

        print("=" * 55)

        choice = input("Select an option: ").strip()

        if choice == "1":

            display_planetary_data()

        elif choice == "2":

            visualize_2d()

        elif choice == "3":

            visualize_3d()

        elif choice == "4":

            animation = animate_solar_system()

        elif choice == "5":

            plot_orbital_periods()

        elif choice == "6":

            plot_orbital_distances()

        elif choice == "7":

            display_planetary_data()

            visualize_2d()

            visualize_3d()

            plot_orbital_periods()

            plot_orbital_distances()

        elif choice == "0":

            print("\nSolar System Visualization closed.")

            break

        else:

            print("\nInvalid option. Please select again.")


# ============================================================
# 10. EXECUTION
# ============================================================

if __name__ == "__main__":

    main()