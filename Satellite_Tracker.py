
import os
import sys
import csv
import requests
import numpy as np
import matplotlib.pyplot as plt

from datetime import datetime, timedelta, timezone
from skyfield.api import load, EarthSatellite, wgs84


# ==========================================================
# 1. PROJECT CONFIGURATION
# ==========================================================

PROJECT_NAME = "Satellite Tracker"

SATELLITE_NAME = "ISS (ZARYA)"

TLE_URL = (
    "https://celestrak.org/NORAD/elements/gp.php"
    "?CATNR=25544&FORMAT=TLE"
)

# Observer location: Dhaka, Bangladesh
OBSERVER_LATITUDE = 23.8103
OBSERVER_LONGITUDE = 90.4125
OBSERVER_ELEVATION = 10  # meters

# Time zone
TIME_ZONE = "Asia/Dhaka"

# Tracking duration
TRACKING_HOURS = 48

# Time interval between calculations
TIME_STEP_MINUTES = 1

# Minimum elevation for a visible pass
MINIMUM_ELEVATION = 5

# Select which satellite pass to visualize
PASS_TO_OBSERVE = 0

# Output directory
OUTPUT_DIR = "satellite_output"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==========================================================
# 2. INITIALIZE LIBRARIES AND TIME SCALE
# ==========================================================

print("=" * 60)
print("             SATELLITE TRACKER PROJECT")
print("=" * 60)

print("\nInitializing Skyfield...")

ts = load.timescale()

observer = wgs84.latlon(
    latitude_degrees=OBSERVER_LATITUDE,
    longitude_degrees=OBSERVER_LONGITUDE,
    elevation_m=OBSERVER_ELEVATION
)

print("Skyfield initialized successfully.")


# ==========================================================
# 3. DOWNLOAD LIVE TLE DATA FROM CELESTRAK
# ==========================================================

def download_tle():

    print("\nDownloading satellite TLE data...")

    headers = {
        "User-Agent": "Mozilla/5.0 SatelliteTracker/1.0"
    }

    try:

        response = requests.get(
            TLE_URL,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        lines = [
            line.strip()
            for line in response.text.splitlines()
            if line.strip()
        ]

        if len(lines) < 3:
            raise ValueError("Invalid TLE data received.")

        satellite_name = lines[0]
        line1 = lines[1]
        line2 = lines[2]

        if not line1.startswith("1 ") or not line2.startswith("2 "):
            raise ValueError("Invalid TLE format.")

        satellite = EarthSatellite(
            line1,
            line2,
            satellite_name,
            ts
        )

        print("\nTLE downloaded successfully.")
        print("Satellite:", satellite.name)
        print("NORAD ID:", satellite.model.satnum)

        return satellite

    except requests.RequestException as error:

        print("\nNetwork error:", error)

        raise SystemExit(
            "Unable to download TLE data. Check your internet connection."
        )

    except Exception as error:

        print("\nTLE processing error:", error)

        raise SystemExit(1)


satellite = download_tle()


# ==========================================================
# 4. DEFINE TRACKING TIME RANGE
# ==========================================================

print("\nCreating tracking time range...")

start_datetime = datetime.now(timezone.utc)

number_of_steps = int(
    TRACKING_HOURS * 60 / TIME_STEP_MINUTES
) + 1

time_offsets = np.arange(number_of_steps) * TIME_STEP_MINUTES

tracking_datetimes = [
    start_datetime + timedelta(minutes=float(minutes))
    for minutes in time_offsets
]

time_range = ts.from_datetimes(tracking_datetimes)

print("Tracking starts:", start_datetime.strftime("%Y-%m-%d %H:%M:%S UTC"))

print(
    "Tracking duration:",
    TRACKING_HOURS,
    "hours"
)

print("Total observations:", number_of_steps)


# ==========================================================
# 5. CALCULATE SATELLITE GROUND TRACK
# ==========================================================

print("\nCalculating satellite ground track...")

geocentric = satellite.at(time_range)

subpoint = wgs84.subpoint_of(geocentric)

latitudes = subpoint.latitude.degrees
longitudes = subpoint.longitude.degrees
satellite_altitudes = subpoint.elevation.km

print("Ground track calculated successfully.")


# ==========================================================
# 6. CALCULATE AZIMUTH, ELEVATION AND DISTANCE
# ==========================================================

print("\nCalculating observer-relative satellite position...")

difference = satellite - observer

topocentric = difference.at(time_range)

altitude, azimuth, distance = topocentric.altaz()

altitudes = altitude.degrees
azimuths = azimuth.degrees
distances = distance.km

print("Orbital calculations completed.")

print(
    "\nMaximum satellite altitude:",
    f"{np.max(satellite_altitudes):.2f} km"
)

print(
    "Minimum observer-relative distance:",
    f"{np.min(distances):.2f} km"
)


# ==========================================================
# 7. DETECT VISIBLE SATELLITE PASSES
# ==========================================================

print("\nDetecting visible satellite passes...")

visible = altitudes >= MINIMUM_ELEVATION

# Detect transitions between visible and invisible states
transitions = np.diff(
    np.concatenate(([False], visible, [False])).astype(int)
)

rise_indices = np.where(transitions == 1)[0]
set_indices = np.where(transitions == -1)[0]

passes = list(zip(rise_indices, set_indices))

print("\nTotal visible passes:", len(passes))

if len(passes) == 0:

    print(
        "No visible passes found during the selected tracking period."
    )

else:

    print("\nVISIBLE SATELLITE PASSES")
    print("-" * 60)

    for index, (rise, setting) in enumerate(passes):

        rise_time = tracking_datetimes[rise]
        set_time = tracking_datetimes[min(setting, len(tracking_datetimes) - 1)]

        maximum_elevation = np.max(
            altitudes[rise:setting]
        )

        duration = (
            set_time - rise_time
        ).total_seconds() / 60

        print(f"\nPass {index + 1}")

        print(
            "Rise time (UTC):",
            rise_time.strftime("%Y-%m-%d %H:%M:%S")
        )

        print(
            "Set time (UTC):",
            set_time.strftime("%Y-%m-%d %H:%M:%S")
        )

        print(
            "Maximum elevation:",
            f"{maximum_elevation:.2f} degrees"
        )

        print(
            "Duration:",
            f"{duration:.1f} minutes"
        )


# ==========================================================
# 8. VISUALIZATION 1: 2D SATELLITE GROUND TRACK
# ==========================================================

print("\nGenerating 2D ground track visualization...")

fig, ax = plt.subplots(figsize=(14, 7))

# Draw longitude and latitude grid
ax.set_xlim(-180, 180)
ax.set_ylim(-90, 90)

ax.set_xticks(np.arange(-180, 181, 30))
ax.set_yticks(np.arange(-90, 91, 15))

ax.grid(
    True,
    linestyle="--",
    alpha=0.5
)

# Draw equator
ax.axhline(
    0,
    color="gray",
    linestyle=":",
    linewidth=1
)

# Split track at the international date line
longitude_difference = np.abs(np.diff(longitudes))

break_indices = np.where(longitude_difference > 180)[0] + 1

longitude_segments = np.split(longitudes, break_indices)
latitude_segments = np.split(latitudes, break_indices)

for lon_segment, lat_segment in zip(
    longitude_segments,
    latitude_segments
):

    ax.plot(
        lon_segment,
        lat_segment,
        color="royalblue",
        linewidth=1.5,
        label="ISS Ground Track"
    )

# Satellite starting location
ax.scatter(
    longitudes[0],
    latitudes[0],
    color="green",
    s=90,
    marker="o",
    label="Starting Position",
    zorder=5
)

# Satellite ending location
ax.scatter(
    longitudes[-1],
    latitudes[-1],
    color="red",
    s=90,
    marker="X",
    label="Ending Position",
    zorder=5
)

# Observer location
ax.scatter(
    OBSERVER_LONGITUDE,
    OBSERVER_LATITUDE,
    color="orange",
    edgecolors="black",
    s=110,
    marker="^",
    label="Observer Location",
    zorder=6
)

ax.set_title(
    "ISS Satellite Ground Track",
    fontsize=16,
    fontweight="bold"
)

ax.set_xlabel(
    "Longitude (degrees)",
    fontsize=12
)

ax.set_ylabel(
    "Latitude (degrees)",
    fontsize=12
)

ax.legend(loc="upper right")

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "ground_track.png"),
    dpi=300
)

plt.show()


# ==========================================================
# 9. VISUALIZATION 2: SATELLITE AZIMUTH AND ELEVATION
# ==========================================================

print("\nGenerating azimuth and elevation visualization...")

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(
    azimuths,
    altitudes,
    color="royalblue",
    linewidth=1.5,
    label="Satellite Path"
)

ax.axhline(
    MINIMUM_ELEVATION,
    color="red",
    linestyle="--",
    label="Minimum Visibility Elevation"
)

ax.set_title(
    "Satellite Path - ISS",
    fontsize=16,
    fontweight="bold"
)

ax.set_xlabel("Azimuth (degrees)")
ax.set_ylabel("Elevation (degrees)")

ax.set_xlim(0, 360)
ax.set_ylim(-90, 90)

ax.set_xticks(np.arange(0, 361, 45))

ax.grid(True, alpha=0.4)

ax.legend()

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "azimuth_elevation.png"),
    dpi=300
)

plt.show()


# ==========================================================
# 10. VISUALIZATION 3: SATELLITE POLAR PLOT
# ==========================================================

print("\nGenerating polar satellite visualization...")

if len(passes) == 0:

    print("Polar plot skipped because no visible passes were detected.")

else:

    if PASS_TO_OBSERVE >= len(passes) or PASS_TO_OBSERVE < 0:

        print(
            "Selected pass does not exist. "
            "Displaying the first available pass."
        )

        PASS_TO_OBSERVE = 0

    rise, setting = passes[PASS_TO_OBSERVE]

    # Convert azimuth to radians
    theta = np.radians(azimuths)

    # Polar radius: zenith is at the center
    radius = 90 - altitudes

    fig, ax = plt.subplots(
        figsize=(9, 9),
        subplot_kw={"projection": "polar"}
    )

    ax.set_theta_zero_location("N")

    ax.set_theta_direction(-1)

    ax.set_rlim(0, 90)

    ax.set_rticks([0, 15, 30, 45, 60, 75, 90])

    ax.set_yticklabels([
        "90°",
        "75°",
        "60°",
        "45°",
        "30°",
        "15°",
        "0°"
    ])

    ax.set_title(
        f"ISS Polar Pass - Pass {PASS_TO_OBSERVE + 1}",
        fontsize=15,
        fontweight="bold",
        pad=25
    )

    # Plot selected satellite pass
    pass_theta = theta[rise:setting]
    pass_radius = radius[rise:setting]

    ax.plot(
        pass_theta,
        pass_radius,
        color="royalblue",
        linewidth=2,
        marker="o",
        markersize=3,
        label="Satellite Trajectory"
    )

    # Mark satellite rise position
    ax.scatter(
        theta[rise],
        radius[rise],
        color="green",
        s=100,
        label="Rise",
        zorder=5
    )

    # Mark satellite set position
    last_index = min(setting, len(theta) - 1)

    ax.scatter(
        theta[last_index],
        radius[last_index],
        color="red",
        s=100,
        label="Set",
        zorder=5
    )

    # Mark maximum elevation position
    maximum_index = rise + np.argmax(
        altitudes[rise:setting]
    )

    ax.scatter(
        theta[maximum_index],
        radius[maximum_index],
        color="orange",
        s=110,
        label="Maximum Elevation",
        zorder=6
    )

    ax.legend(
        loc="upper right",
        bbox_to_anchor=(1.3, 1.1)
    )

    plt.tight_layout()

    plt.savefig(
        os.path.join(OUTPUT_DIR, "polar_plot.png"),
        dpi=300
    )

    plt.show()


# ==========================================================
# 11. EXPORT SATELLITE DATA TO CSV
# ==========================================================

print("\nExporting satellite tracking data...")

csv_filename = os.path.join(
    OUTPUT_DIR,
    "satellite_tracking_data.csv"
)

with open(
    csv_filename,
    mode="w",
    newline="",
    encoding="utf-8"
) as csvfile:

    writer = csv.writer(csvfile)

    writer.writerow([
        "Date and Time (UTC)",
        "Latitude (degrees)",
        "Longitude (degrees)",
        "Satellite Altitude (km)",
        "Azimuth (degrees)",
        "Elevation (degrees)",
        "Distance (km)",
        "Visible"
    ])

    for i in range(number_of_steps):

        writer.writerow([
            tracking_datetimes[i].strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            round(float(latitudes[i]), 6),

            round(float(longitudes[i]), 6),

            round(float(satellite_altitudes[i]), 3),

            round(float(azimuths[i]), 3),

            round(float(altitudes[i]), 3),

            round(float(distances[i]), 3),

            bool(visible[i])
        ])

print("CSV exported successfully.")


# ==========================================================
# 12. EXPORT VISIBLE PASS INFORMATION
# ==========================================================

passes_filename = os.path.join(
    OUTPUT_DIR,
    "satellite_passes.csv"
)

with open(
    passes_filename,
    mode="w",
    newline="",
    encoding="utf-8"
) as csvfile:

    writer = csv.writer(csvfile)

    writer.writerow([
        "Pass Number",
        "Rise Time (UTC)",
        "Set Time (UTC)",
        "Maximum Elevation (degrees)",
        "Duration (minutes)"
    ])

    for index, (rise, setting) in enumerate(passes):

        rise_time = tracking_datetimes[rise]

        set_time = tracking_datetimes[
            min(setting, len(tracking_datetimes) - 1)
        ]

        maximum_elevation = float(
            np.max(altitudes[rise:setting])
        )

        duration = (
            set_time - rise_time
        ).total_seconds() / 60

        writer.writerow([
            index + 1,
            rise_time.isoformat(),
            set_time.isoformat(),
            round(maximum_elevation, 3),
            round(duration, 2)
        ])

print("Satellite pass information exported successfully.")


# ==========================================================
# 13. FINAL PROJECT SUMMARY
# ==========================================================

print("\n")
print("=" * 60)
print("             SATELLITE TRACKER SUMMARY")
print("=" * 60)

print("\nSatellite:", satellite.name)

print(
    "NORAD Catalog Number:",
    satellite.model.satnum
)

print(
    "Observer Latitude:",
    OBSERVER_LATITUDE
)

print(
    "Observer Longitude:",
    OBSERVER_LONGITUDE
)

print(
    "Tracking Duration:",
    TRACKING_HOURS,
    "hours"
)

print(
    "Total Observations:",
    number_of_steps
)

print(
    "Total Visible Passes:",
    len(passes)
)

print(
    "Maximum Satellite Altitude:",
    f"{np.max(satellite_altitudes):.2f} km"
)

print(
    "Maximum Observer-Relative Elevation:",
    f"{np.max(altitudes):.2f} degrees"
)

print("\nGenerated Project Files:")

for filename in os.listdir(OUTPUT_DIR):

    print("  -", filename)

print("\nAll calculations completed successfully!")

print("=" * 60)

print("             PROJECT COMPLETED")
print("=" * 60)
