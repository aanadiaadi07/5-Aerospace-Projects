import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import math
import numpy as np
import matplotlib

matplotlib.use("TkAgg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from sgp4.api import Satrec

try:
    import sv_ttk
except ImportError:
    sv_ttk = None


# ============================================================
# 1. CONSTANTS AND ISS TLE DATA
# ============================================================

MU = 398600.4418
EARTH_RADIUS = 6378.137

TLE_LINE_1 = (
    "1 25544U 98067A   21257.91276829  .00000825  "
    "00000-0  24323-4 0  9990"
)

TLE_LINE_2 = (
    "2 25544  51.6461  89.6503 0003031 "
    "120.4862 259.0942 15.48881082307117"
)


# ============================================================
# 2. SATELLITE TRAJECTORY ANALYSIS APPLICATION
# ============================================================

class SatelliteAnalysisApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Satellite Trajectory Analysis")
        self.root.geometry("1250x850")
        self.root.minsize(1050, 700)

        if sv_ttk:
            sv_ttk.set_theme("dark")

        self.root.configure(bg="#202020")

        self.sliders = {}

        self.create_interface()
        self.update_altitude_graph()
        self.retrace_orbit()

    # ========================================================
    # 3. CREATE GUI
    # ========================================================

    def create_interface(self):

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill="both", expand=True)

        self.graph_frame = ttk.Frame(main_frame)
        self.graph_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10
        )

        self.control_frame = ttk.Frame(
            main_frame,
            width=390
        )

        self.control_frame.pack(
            side="right",
            fill="y",
            padx=10
        )

        self.control_frame.pack_propagate(False)

        ttk.Label(
            self.control_frame,
            text="SATELLITE ORBIT CONTROLS",
            font=("Arial", 15, "bold")
        ).pack(pady=15)

        self.create_sliders()
        self.create_buttons()
        self.create_graphs()

    # ========================================================
    # 4. CREATE SIX KEPLERIAN ELEMENT SLIDERS
    # ========================================================

    def create_sliders(self):

        slider_data = [
            ("Semi-Major Axis (km)", 6500, 50000, 100, 10000),
            ("Eccentricity", 0, 0.8, 0.01, 0.1),
            ("Inclination (degrees)", 0, 180, 1, 90),
            ("RAAN (degrees)", 0, 360, 1, 40),
            ("Argument of Periapsis (degrees)", 0, 360, 1, 1),
            ("Mean Anomaly (degrees)", 0, 360, 1, 1)
        ]

        for name, minimum, maximum, resolution, default in slider_data:

            ttk.Label(
                self.control_frame,
                text=name
            ).pack(anchor="w", pady=(10, 0))

            slider = tk.Scale(
                self.control_frame,
                from_=minimum,
                to=maximum,
                resolution=resolution,
                orient="horizontal",
                length=350,
                highlightthickness=0
            )

            slider.set(default)
            slider.pack(fill="x")

            self.sliders[name] = slider

    # ========================================================
    # 5. CREATE BUTTONS
    # ========================================================

    def create_buttons(self):

        ttk.Button(
            self.control_frame,
            text="Retrace Orbit",
            command=self.retrace_orbit
        ).pack(fill="x", pady=(25, 8))

        ttk.Button(
            self.control_frame,
            text="Download CSV",
            command=self.download_csv
        ).pack(fill="x", pady=8)

        ttk.Button(
            self.control_frame,
            text="Reset Parameters",
            command=self.reset_parameters
        ).pack(fill="x", pady=8)

        self.status_label = ttk.Label(
            self.control_frame,
            text="Ready",
            wraplength=340
        )
        self.status_label.pack(pady=15)

    # ========================================================
    # 6. CREATE MATPLOTLIB GRAPHS
    # ========================================================

    def create_graphs(self):

        matplotlib.rcParams.update({
            "axes.facecolor": "#252525",
            "figure.facecolor": "#202020",
            "text.color": "white",
            "axes.labelcolor": "white",
            "xtick.color": "white",
            "ytick.color": "white",
            "grid.color": "gray"
        })

        self.figure1 = Figure(figsize=(7, 3.5), dpi=100)
        self.ax_altitude = self.figure1.add_subplot(111)

        self.canvas1 = FigureCanvasTkAgg(
            self.figure1,
            master=self.graph_frame
        )

        self.canvas1.get_tk_widget().pack(
            fill="both",
            expand=True,
            pady=5
        )

        self.figure2 = Figure(figsize=(7, 4), dpi=100)
        self.ax_orbit = self.figure2.add_subplot(
            111,
            projection="3d"
        )

        self.canvas2 = FigureCanvasTkAgg(
            self.figure2,
            master=self.graph_frame
        )

        self.canvas2.get_tk_widget().pack(
            fill="both",
            expand=True,
            pady=5
        )

    # ========================================================
    # 7. GET ORBITAL PARAMETERS
    # ========================================================

    def get_parameters(self):

        return {
            name: slider.get()
            for name, slider in self.sliders.items()
        }

    # ========================================================
    # 8. ALTITUDE VS TIME USING SGP4
    # ========================================================

    def update_altitude_graph(self):

        try:

            satellite = Satrec.twoline2rv(
                TLE_LINE_1,
                TLE_LINE_2
            )

            minutes = np.arange(0, 1441, 1)

            altitudes = []

            jd = satellite.jdsatepoch
            fr = satellite.jdsatepochF

            for minute in minutes:

                error, position, velocity = satellite.sgp4(
                    jd,
                    fr + minute / 1440.0
                )

                if error != 0:
                    altitudes.append(np.nan)
                    continue

                x, y, z = position

                distance = math.sqrt(
                    x**2 + y**2 + z**2
                )

                altitudes.append(
                    distance - EARTH_RADIUS
                )

            self.ax_altitude.clear()

            self.ax_altitude.plot(
                minutes / 60,
                altitudes,
                color="cyan",
                linewidth=1.8,
                label="ISS Altitude"
            )

            self.ax_altitude.set_title(
                "Satellite Altitude vs Time"
            )

            self.ax_altitude.set_xlabel("Time (hours)")
            self.ax_altitude.set_ylabel("Altitude (km)")

            self.ax_altitude.grid(True, alpha=0.25)
            self.ax_altitude.legend()

            self.figure1.tight_layout()
            self.canvas1.draw()

        except Exception as error:

            messagebox.showerror(
                "Altitude Graph Error",
                str(error)
            )

    # ========================================================
    # 9. SOLVE KEPLER'S EQUATION
    # ========================================================

    def solve_kepler(self, M, e):

        E = M.copy()

        for _ in range(100):

            correction = (
                E - e * np.sin(E) - M
            ) / (
                1 - e * np.cos(E)
            )

            E -= correction

            if np.max(np.abs(correction)) < 1e-12:
                break

        return E

    # ========================================================
    # 10. CALCULATE SATELLITE ORBIT
    # ========================================================

    def calculate_orbit(self):

        p = self.get_parameters()

        a = p["Semi-Major Axis (km)"]
        e = p["Eccentricity"]

        inc = np.radians(p["Inclination (degrees)"])
        raan = np.radians(p["RAAN (degrees)"])

        argp = np.radians(
            p["Argument of Periapsis (degrees)"]
        )

        M0 = np.radians(
            p["Mean Anomaly (degrees)"]
        )

        if not 0 <= e < 1:
            raise ValueError(
                "Eccentricity must be between 0 and 1."
            )

        if a * (1 - e) <= EARTH_RADIUS:
            raise ValueError(
                "Orbit intersects Earth. Increase "
                "semi-major axis or reduce eccentricity."
            )

        period = 2 * np.pi * np.sqrt(a**3 / MU)

        time = np.linspace(0, period, 500)

        mean_motion = np.sqrt(MU / a**3)

        M = M0 + mean_motion * time

        E = self.solve_kepler(M, e)

        x_orbit = a * (np.cos(E) - e)

        y_orbit = (
            a * np.sqrt(1 - e**2) * np.sin(E)
        )

        z_orbit = np.zeros_like(x_orbit)

        R3_raan = np.array([
            [np.cos(raan), -np.sin(raan), 0],
            [np.sin(raan), np.cos(raan), 0],
            [0, 0, 1]
        ])

        R1_inc = np.array([
            [1, 0, 0],
            [0, np.cos(inc), -np.sin(inc)],
            [0, np.sin(inc), np.cos(inc)]
        ])

        R3_argp = np.array([
            [np.cos(argp), -np.sin(argp), 0],
            [np.sin(argp), np.cos(argp), 0],
            [0, 0, 1]
        ])

        rotation = R3_raan @ R1_inc @ R3_argp

        coordinates = rotation @ np.vstack([
            x_orbit,
            y_orbit,
            z_orbit
        ])

        return (
            coordinates[0],
            coordinates[1],
            coordinates[2],
            period
        )

    # ========================================================
    # 11. VISUALIZE 3D EARTH AND SATELLITE ORBIT
    # ========================================================

    def retrace_orbit(self):

        try:

            x, y, z, period = self.calculate_orbit()

            self.ax_orbit.clear()

            u = np.linspace(0, 2 * np.pi, 50)
            v = np.linspace(0, np.pi, 30)

            earth_x = EARTH_RADIUS * np.outer(
                np.cos(u), np.sin(v)
            )

            earth_y = EARTH_RADIUS * np.outer(
                np.sin(u), np.sin(v)
            )

            earth_z = EARTH_RADIUS * np.outer(
                np.ones_like(u), np.cos(v)
            )

            self.ax_orbit.plot_surface(
                earth_x,
                earth_y,
                earth_z,
                color="royalblue",
                alpha=0.6,
                linewidth=0
            )

            self.ax_orbit.plot(
                x, y, z,
                color="yellow",
                linewidth=2,
                label="Satellite Orbit"
            )

            self.ax_orbit.scatter(
                x[0], y[0], z[0],
                color="lime",
                s=60,
                label="Satellite"
            )

            p = self.get_parameters()

            a = p["Semi-Major Axis (km)"]
            e = p["Eccentricity"]

            inc = np.radians(
                p["Inclination (degrees)"]
            )

            raan = np.radians(
                p["RAAN (degrees)"]
            )

            argp = np.radians(
                p["Argument of Periapsis (degrees)"]
            )

            r_peri = a * (1 - e)

            peri_position = np.array([
                r_peri * np.cos(argp),
                r_peri * np.sin(argp),
                0
            ])

            R3 = np.array([
                [np.cos(raan), -np.sin(raan), 0],
                [np.sin(raan), np.cos(raan), 0],
                [0, 0, 1]
            ])

            R1 = np.array([
                [1, 0, 0],
                [0, np.cos(inc), -np.sin(inc)],
                [0, np.sin(inc), np.cos(inc)]
            ])

            peri_position = R3 @ R1 @ peri_position

            self.ax_orbit.scatter(
                peri_position[0],
                peri_position[1],
                peri_position[2],
                color="red",
                marker="*",
                s=100,
                label="Periapsis"
            )

            limit = a * (1 + e) * 1.15

            self.ax_orbit.set_xlim(-limit, limit)
            self.ax_orbit.set_ylim(-limit, limit)
            self.ax_orbit.set_zlim(-limit, limit)

            self.ax_orbit.set_box_aspect((1, 1, 1))

            self.ax_orbit.set_title(
                "3D Satellite Orbital Trajectory"
            )

            self.ax_orbit.set_xlabel("X (km)")
            self.ax_orbit.set_ylabel("Y (km)")
            self.ax_orbit.set_zlabel("Z (km)")

            self.ax_orbit.legend(loc="upper left")

            self.figure2.tight_layout()
            self.canvas2.draw()

            self.status_label.config(
                text=f"Orbit updated | Period: {period / 60:.2f} minutes"
            )

        except Exception as error:

            messagebox.showerror(
                "Orbit Calculation Error",
                str(error)
            )

    # ========================================================
    # 12. RESET PARAMETERS
    # ========================================================

    def reset_parameters(self):

        defaults = {
            "Semi-Major Axis (km)": 10000,
            "Eccentricity": 0.1,
            "Inclination (degrees)": 90,
            "RAAN (degrees)": 40,
            "Argument of Periapsis (degrees)": 1,
            "Mean Anomaly (degrees)": 1
        }

        for name, value in defaults.items():
            self.sliders[name].set(value)

        self.retrace_orbit()

    # ========================================================
    # 13. EXPORT ORBIT DATA TO CSV
    # ========================================================

    def download_csv(self):

        try:

            x, y, z, period = self.calculate_orbit()

            parameters = self.get_parameters()

            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                initialfile="satellite_orbit.csv",
                filetypes=[("CSV files", "*.csv")]
            )

            if not filename:
                return

            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Time (seconds)",
                    "X (km)",
                    "Y (km)",
                    "Z (km)"
                ])

                for index in range(len(x)):

                    writer.writerow([
                        index * period / (len(x) - 1),
                        x[index],
                        y[index],
                        z[index]
                    ])

                writer.writerow([])
                writer.writerow(["ORBITAL PARAMETERS"])
                writer.writerow(["Parameter", "Value"])

                for key, value in parameters.items():
                    writer.writerow([key, value])

                writer.writerow([
                    "Orbital Period (seconds)",
                    period
                ])

            messagebox.showinfo(
                "Success",
                "Satellite data exported successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "CSV Export Error",
                str(error)
            )


# ============================================================
# 14. RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = SatelliteAnalysisApp(root)

    root.mainloop()
