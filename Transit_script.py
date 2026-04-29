import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Reference values
EARTH_RADIUS_KM = 6371
SUN_RADIUS_KM = 696340

# Some example planets
PLANET_OPTIONS = {
    "Mercury": 2440,
    "Mars": 3389,
    "Earth": 6371,
    "Venus": 6052,
    "Neptune": 24622,
    "Saturn": 58232,
    "Jupiter": 69911,
}

STAR_OPTIONS = {
    "Sun": 696340,
    "Small star (0.5 Sun)": 0.5 * SUN_RADIUS_KM,
    "Large star (2 Sun)": 2.0 * SUN_RADIUS_KM,
}

class TransitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Transit Method Demo")

        self.build_controls()
        self.build_plot()
        self.update_plot()

    def build_controls(self):
        control_frame = ttk.Frame(self.root, padding=10)
        control_frame.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(control_frame, text="Star").pack(anchor="w")
        self.star_choice = tk.StringVar(value="Sun")
        star_menu = ttk.Combobox(
            control_frame,
            textvariable=self.star_choice,
            values=list(STAR_OPTIONS.keys()),
            state="readonly",
            width=22
        )
        star_menu.pack(fill="x", pady=(0, 10))
        star_menu.bind("<<ComboboxSelected>>", lambda e: self.load_star())

        ttk.Label(control_frame, text="Planet").pack(anchor="w")
        self.planet_choice = tk.StringVar(value="Earth")
        planet_menu = ttk.Combobox(
            control_frame,
            textvariable=self.planet_choice,
            values=list(PLANET_OPTIONS.keys()),
            state="readonly",
            width=22
        )
        planet_menu.pack(fill="x", pady=(0, 10))
        planet_menu.bind("<<ComboboxSelected>>", lambda e: self.load_planet())

        ttk.Label(control_frame, text="Planet radius (km)").pack(anchor="w")
        self.planet_radius_var = tk.DoubleVar(value=EARTH_RADIUS_KM)
        self.planet_radius_entry = ttk.Entry(control_frame, textvariable=self.planet_radius_var)
        self.planet_radius_entry.pack(fill="x", pady=(0, 10))

        ttk.Label(control_frame, text="Star radius (km)").pack(anchor="w")
        self.star_radius_var = tk.DoubleVar(value=SUN_RADIUS_KM)
        self.star_radius_entry = ttk.Entry(control_frame, textvariable=self.star_radius_var)
        self.star_radius_entry.pack(fill="x", pady=(0, 10))

        ttk.Label(control_frame, text="Transit speed").pack(anchor="w")
        self.speed_var = tk.DoubleVar(value=1.0)
        speed_scale = ttk.Scale(
            control_frame,
            from_=0.5,
            to=3.0,
            variable=self.speed_var,
            orient="horizontal",
            command=lambda e: self.update_plot()
        )
        speed_scale.pack(fill="x", pady=(0, 10))

        ttk.Button(control_frame, text="Earth vs Sun", command=self.set_earth_sun).pack(fill="x", pady=(0, 6))
        ttk.Button(control_frame, text="Update plot", command=self.update_plot).pack(fill="x", pady=(0, 10))

        self.info_label = ttk.Label(control_frame, text="", justify="left")
        self.info_label.pack(anchor="w", pady=(10, 0))

    def build_plot(self):
        plot_frame = ttk.Frame(self.root, padding=10)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig, (self.ax_curve, self.ax_disk) = plt.subplots(
            2, 1, figsize=(8, 7), gridspec_kw={"height_ratios": [2, 1]}
        )
        self.fig.tight_layout(pad=3)

        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def load_star(self):
        star_name = self.star_choice.get()
        self.star_radius_var.set(STAR_OPTIONS[star_name])
        self.update_plot()

    def load_planet(self):
        planet_name = self.planet_choice.get()
        self.planet_radius_var.set(PLANET_OPTIONS[planet_name])
        self.update_plot()

    def set_earth_sun(self):
        self.star_choice.set("Sun")
        self.planet_choice.set("Earth")
        self.star_radius_var.set(SUN_RADIUS_KM)
        self.planet_radius_var.set(EARTH_RADIUS_KM)
        self.speed_var.set(1.0)
        self.update_plot()

    def update_plot(self):
        try:
            planet_radius = float(self.planet_radius_var.get())
            star_radius = float(self.star_radius_var.get())
            speed = float(self.speed_var.get())

            if planet_radius <= 0 or star_radius <= 0:
                raise ValueError("Radii must be positive.")

            # Transit depth approximation
            depth = (planet_radius / star_radius) ** 2
            depth = min(depth, 1.0)

            # Time axis
            t = np.linspace(-1.5, 1.5, 800)

            # Simple boxy-but-smooth transit shape
            transit_half_width = 0.35 / speed
            edge_softness = 0.03 / speed

            def smooth_step(x, x0, k):
                return 1 / (1 + np.exp(-(x - x0) / k))

            in_transit = smooth_step(t, -transit_half_width, edge_softness) - smooth_step(
                t, transit_half_width, edge_softness
            )
            flux = 1.0 - depth * in_transit

            # Clear axes
            self.ax_curve.clear()
            self.ax_disk.clear()

            # Plot light curve
            self.ax_curve.plot(t, flux, linewidth=2)
            self.ax_curve.set_title("Transit Light Curve")
            self.ax_curve.set_xlabel("Time")
            self.ax_curve.set_ylabel("Relative brightness")
            planet_name = self.planet_choice.get()

            if planet_name in ["Jupiter", "Saturn"]:
                # Allow rescaling for very deep transits
                lower = max(0, 1 - depth * 1.3)
            else:
                # Fixed scale for smaller planets so differences are visible
                lower = 0.998

            self.ax_curve.set_ylim(lower, 1.0)
            self.ax_curve.grid(True, alpha=0.3)

            # Disk view
            self.ax_disk.set_title("Size comparison")
            self.ax_disk.set_aspect("equal")
            self.ax_disk.axis("off")

            # Normalize for display
            star_display_radius = 1.0
            planet_display_radius = planet_radius / star_radius

            star = plt.Circle((0, 0), star_display_radius, fill=False, linewidth=2)
            self.ax_disk.add_patch(star)

            # Keep planet visible even if tiny
            visible_planet_radius = max(planet_display_radius, 0.02)
            planet = plt.Circle((0, 0), visible_planet_radius, alpha=0.6)
            self.ax_disk.add_patch(planet)

            lim = 1.2
            self.ax_disk.set_xlim(-lim, lim)
            self.ax_disk.set_ylim(-lim, lim)

            depth_percent = depth * 100
            earth_sun_depth = (EARTH_RADIUS_KM / SUN_RADIUS_KM) ** 2 * 100

            self.info_label.config(
                text=(
                    f"Planet / star radius ratio: {planet_radius / star_radius:.5f}\n"
                    f"Transit depth: {depth_percent:.5f}%\n"
                    f"Earth crossing Sun: {earth_sun_depth:.5f}%"
                )
            )

            self.canvas.draw()

        except Exception as exc:
            self.info_label.config(text=f"Error: {exc}")

def main():
    root = tk.Tk()
    app = TransitApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
