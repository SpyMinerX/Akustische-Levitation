import csv

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.widgets import Button, RadioButtons, Slider

import modules.params
from modules.data_generator import get_pressure_wave, get_interference, get_pressure_change, get_far_field_directivity
from modules.transducer import Transducer, generate_transducers
from modules.plot_data import Plot_Data
from modules.helpers import make_list
from modules.physics import get_pressure_change_by_transducers_in_point

from modules import params

import sys


custom_cmap = LinearSegmentedColormap.from_list("custom", ["red", "white", "blue"])
integral_cmap = LinearSegmentedColormap.from_list("custom", ["black", "black", "red", "yellow", "white"])
expose_cmap = LinearSegmentedColormap.from_list("custom", ["yellow", "red", "red", "red", "black", "red", "red", "red", "yellow"])
gif_cmap = LinearSegmentedColormap.from_list("custom", ["black", "white", "black"])
directivity_cmap = LinearSegmentedColormap.from_list("custom", ["white", "black"])
plane_map = LinearSegmentedColormap.from_list("custom", ["blue", "red"])

x = np.linspace(-0.05, 0.05, params.RES)
z = np.linspace(0, 0.1, params.RES)
x, z = np.meshgrid(x, z)

nx = np.linspace(-.01,.01, params.RES)
nz = np.linspace((params.HEIGHT/2)-.015, (params.HEIGHT/2)+.015, params.RES)
nx,nz = np.meshgrid(nx,nz)

transducers = generate_transducers()
base_transducer = Transducer(np.array([0, 0, 0]), np.array([0, 0, 1]), 0)



def setup_levitator(rings=4, height=modules.params.HEIGHT, transducer_offset=modules.params.TRANSDUCER_OFFSET, frequency=modules.params.BASE_FREQ, transducer_radius=modules.params.TRANSDUCER_RADIUS):
    print(sys.version)

    modules.params.HEIGHT = height
    modules.params.TRANSDUCER_OFFSET = transducer_offset
    modules.params.BASE_FREQ = frequency
    modules.params.TRANSDUCER_RADIUS = transducer_radius

def plot(*plots):

    plt.rcParams["axes.grid"] = False

    if len(plots) == 1:
        fig=plt.figure()

    for index, plot in enumerate(plots):
        x_extent = 4  # Half of the x-axis length
        extent = [-x_extent, x_extent, 0 - 1, (params.HEIGHT * 100) +1]
        plt.subplot(1,len(plots),index+1)
        plt.imshow(plot.data, vmin=plot.vmin, vmax=plot.vmax, cmap=plot.cmap, origin='lower', extent=extent)

        plt.title(plot.desc)
        plt.xlabel(plot.xlabel)
        plt.ylabel(plot.ylabel)
        plt.colorbar(shrink=.43, )


    plt.tight_layout()
    plt.show()


def _render_plot_data_on_axis(ax, plot_data):
    x_extent = 4
    extent = [-x_extent, x_extent, 0 - 1, (params.HEIGHT * 100) + 1]
    im = ax.imshow(
        plot_data.data,
        vmin=plot_data.vmin,
        vmax=plot_data.vmax,
        cmap=plot_data.cmap,
        origin='lower',
        extent=extent
    )
    ax.set_title(plot_data.desc)
    ax.set_xlabel(plot_data.xlabel)
    ax.set_ylabel(plot_data.ylabel)
    return im


def _print_loading_bar(step, total_steps, label=""):
    bar_width = 28
    progress = 0 if total_steps == 0 else step / total_steps
    filled = int(bar_width * progress)
    bar = "#" * filled + "-" * (bar_width - filled)
    end_char = "\n" if step >= total_steps else "\r"
    sys.stdout.write(f"[{bar}] {step}/{total_steps} {label:<28}")
    sys.stdout.write(end_char)
    sys.stdout.flush()


def _flatten_transducers(transducers_input):
    transducers_input = make_list(transducers_input)
    if len(transducers_input) == 0:
        return []

    if isinstance(transducers_input[0], (list, tuple)):
        return list(transducers_input[0]) + list(transducers_input[1])

    return list(transducers_input)


def _get_transducer_arrays(transducers_input):
    flat_transducers = _flatten_transducers(transducers_input)

    if len(flat_transducers) == 0:
        return np.zeros((0, 3)), np.zeros((0, 3))

    positions = np.array([transducer.pos for transducer in flat_transducers], dtype=float)
    norms = np.array([transducer.norm for transducer in flat_transducers], dtype=float)
    return positions, norms


def _build_axis_slice_points(axis_name, axis_value, slice_resolution):
    xy_extent = 0.02
    z_min = 0.0
    z_max = params.HEIGHT

    if axis_name == "x":
        y_values = np.linspace(-xy_extent, xy_extent, slice_resolution)
        z_values = np.linspace(z_min, z_max, slice_resolution)
        y_plane, z_plane = np.meshgrid(y_values, z_values)
        x_plane = np.full_like(y_plane, axis_value)
        points = np.stack((x_plane, y_plane, z_plane), axis=0)
        extent = [y_values.min() * 100, y_values.max() * 100, z_values.min() * 100, z_values.max() * 100]
        xlabel = "y (cm)"
        ylabel = "z (cm)"
        plane_axes = (y_plane, z_plane)
    elif axis_name == "y":
        x_values = np.linspace(-xy_extent, xy_extent, slice_resolution)
        z_values = np.linspace(z_min, z_max, slice_resolution)
        x_plane, z_plane = np.meshgrid(x_values, z_values)
        y_plane = np.full_like(x_plane, axis_value)
        points = np.stack((x_plane, y_plane, z_plane), axis=0)
        extent = [x_values.min() * 100, x_values.max() * 100, z_values.min() * 100, z_values.max() * 100]
        xlabel = "x (cm)"
        ylabel = "z (cm)"
        plane_axes = (x_plane, z_plane)
    else:
        x_values = np.linspace(-xy_extent, xy_extent, slice_resolution)
        y_values = np.linspace(-xy_extent, xy_extent, slice_resolution)
        x_plane, y_plane = np.meshgrid(x_values, y_values)
        z_plane = np.full_like(x_plane, axis_value)
        points = np.stack((x_plane, y_plane, z_plane), axis=0)
        extent = [x_values.min() * 100, x_values.max() * 100, y_values.min() * 100, y_values.max() * 100]
        xlabel = "x (cm)"
        ylabel = "y (cm)"
        plane_axes = (x_plane, y_plane)

    return points, extent, xlabel, ylabel, plane_axes


def plot_3d_model(transducers=transducers, type="complex", volume_resolution=72, slice_resolution=240, threshold_ratio=0.72):
    positions, norms = _get_transducer_arrays(transducers)

    if len(positions) == 0:
        raise ValueError("No transducers available for 3D model plot")

    x_axis = np.linspace(-0.02, 0.02, volume_resolution)
    y_axis = np.linspace(-0.02, 0.02, volume_resolution)
    z_axis = np.linspace(0.0, params.HEIGHT, volume_resolution)
    x_grid, y_grid, z_grid = np.meshgrid(x_axis, y_axis, z_axis, indexing='ij')
    points = np.stack((x_grid, y_grid, z_grid), axis=0)

    pressure_data = get_pressure_change_by_transducers_in_point(points, positions, norms, type)
    threshold = np.max(pressure_data) * threshold_ratio
    mask = pressure_data >= threshold

    axis_ranges = {
        "x": (-0.02, 0.02),
        "y": (-0.02, 0.02),
        "z": (0.0, params.HEIGHT)
    }
    current_axis = {"name": "z"}

    def get_axis_value(position_ratio):
        axis_min, axis_max = axis_ranges[current_axis["name"]]
        return axis_min + position_ratio * (axis_max - axis_min)

    def get_slice_data(position_ratio):
        axis_value = get_axis_value(position_ratio)
        slice_points, extent, xlabel, ylabel, _plane_axes = _build_axis_slice_points(
            current_axis["name"],
            axis_value,
            slice_resolution
        )
        slice_pressure = get_pressure_change_by_transducers_in_point(slice_points, positions, norms, type)
        return slice_points, slice_pressure, extent, xlabel, ylabel, axis_value

    slice_points, slice_pressure, slice_extent, slice_xlabel, slice_ylabel, axis_value = get_slice_data(0.5)

    fig = plt.figure(figsize=(14, 8))
    fig.subplots_adjust(bottom=0.24, wspace=0.25)
    ax = fig.add_subplot(1, 2, 1, projection='3d')
    slice_ax = fig.add_subplot(1, 2, 2)

    scatter = ax.scatter(
        x_grid[mask],
        y_grid[mask],
        z_grid[mask],
        c=pressure_data[mask],
        cmap=integral_cmap,
        s=8,
        alpha=0.35
    )

    slice_norm = plt.Normalize(vmin=np.min(slice_pressure), vmax=np.max(slice_pressure))
    slice_surface = ax.plot_surface(
        slice_points[0],
        slice_points[1],
        slice_points[2],
        facecolors=integral_cmap(slice_norm(slice_pressure)),
        rstride=1,
        cstride=1,
        linewidth=0,
        antialiased=False,
        shade=False,
        alpha=0.55
    )

    ax.scatter(
        positions[:, 0],
        positions[:, 1],
        positions[:, 2],
        color='black',
        s=30,
        label='Transducers'
    )

    ax.set_title(f"3D {type} Pressure Model")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.legend(loc='upper right')

    slice_image = slice_ax.imshow(
        slice_pressure,
        cmap=integral_cmap,
        origin='lower',
        extent=slice_extent
    )
    slice_ax.set_title(f"{current_axis['name'].upper()} Slice ({axis_value * 100:.2f} cm)")
    slice_ax.set_xlabel(slice_xlabel)
    slice_ax.set_ylabel(slice_ylabel)

    fig.colorbar(scatter, ax=ax, shrink=.7, label='Pressure Change')
    fig.colorbar(slice_image, ax=slice_ax, shrink=.7, label='Slice Pressure')

    slider_ax = fig.add_axes([0.22, 0.11, 0.46, 0.03])
    position_slider = Slider(slider_ax, "Slice position", 0.0, 1.0, valinit=0.5)

    axis_ax = fig.add_axes([0.04, 0.04, 0.12, 0.14])
    axis_buttons = RadioButtons(axis_ax, ("x", "y", "z"), active=2)

    button_ax = fig.add_axes([0.74, 0.09, 0.12, 0.05])
    animate_button = Button(button_ax, "Play")

    animation_state = {"running": False}
    sweep_step = 0.01
    sweep_direction = {"value": 1}

    def update_slice(position_ratio):
        nonlocal slice_surface
        new_slice_points, new_slice_pressure, new_extent, new_xlabel, new_ylabel, new_axis_value = get_slice_data(position_ratio)

        slice_surface.remove()
        new_norm = plt.Normalize(vmin=np.min(new_slice_pressure), vmax=np.max(new_slice_pressure))
        slice_surface = ax.plot_surface(
            new_slice_points[0],
            new_slice_points[1],
            new_slice_points[2],
            facecolors=integral_cmap(new_norm(new_slice_pressure)),
            rstride=1,
            cstride=1,
            linewidth=0,
            antialiased=False,
            shade=False,
            alpha=0.55
        )

        slice_image.set_data(new_slice_pressure)
        slice_image.set_extent(new_extent)
        slice_image.set_clim(float(np.min(new_slice_pressure)), float(np.max(new_slice_pressure)))
        slice_ax.set_title(f"{current_axis['name'].upper()} Slice ({new_axis_value * 100:.2f} cm)")
        slice_ax.set_xlabel(new_xlabel)
        slice_ax.set_ylabel(new_ylabel)
        fig.canvas.draw_idle()

    def on_slider_change(value):
        update_slice(value)

    position_slider.on_changed(on_slider_change)

    def on_axis_change(label):
        current_axis["name"] = label
        update_slice(position_slider.val)

    axis_buttons.on_clicked(on_axis_change)

    def animate(_frame_index):
        next_value = position_slider.val + sweep_direction["value"] * sweep_step
        if next_value >= 1.0:
            next_value = 1.0
            sweep_direction["value"] = -1
        elif next_value <= 0.0:
            next_value = 0.0
            sweep_direction["value"] = 1
        position_slider.set_val(float(next_value))

    animation = FuncAnimation(fig, animate, interval=120, cache_frame_data=False)
    animation.event_source.stop()

    def toggle_animation(_event):
        animation_state["running"] = not animation_state["running"]
        if animation_state["running"]:
            animate_button.label.set_text("Pause")
            animation.event_source.start()
        else:
            animate_button.label.set_text("Play")
            animation.event_source.stop()
        fig.canvas.draw_idle()

    animate_button.on_clicked(toggle_animation)
    plt.show()


def plot_directivity_function(transducer=base_transducer):
    d = get_far_field_directivity(x,z,transducer)
    data = Plot_Data(d, directivity_cmap, desc="Direktivitätsfunktion")

    plot(data)


def plot_transducers(bottom_transducers=transducers[0], top_transducers=transducers[1]):
    bottom_transducers, top_transducers = make_list(bottom_transducers),make_list(top_transducers)

    ax = plt.figure().add_subplot(projection='3d')

    for transducer in top_transducers:
        transducer.plot(ax)

    for transducer in bottom_transducers:
        transducer.plot(ax)

    plt.show()


def plot_pressure_waves(transducers=transducers[0], phase=0, left="complex", right=None):

    transducers = make_list(transducers)

    d1 = get_pressure_wave(x, z, transducers, phase=phase, type=left)

    if(left == "simple"): r = len(transducers)
    elif(left == "complex"): r = 650*(len(transducers)/32)
    else: r = d1.max

    data1 = Plot_Data(d1, gif_cmap, vmin=-r, vmax=r, desc=f"{left} Waves")

    if right is not None:

        if(right == "simple"): r = len(transducers)
        elif(right == "complex"): r = 650*(len(transducers)/32)

        else: r = d1.max
        d2 = get_pressure_wave(x,z, transducers, phase, right)
        data2 = Plot_Data(d2, gif_cmap, vmin=-r, vmax=r, desc=f"{right} Waves")
        plot(data1, data2)
    else:
        plot(data1)


def get_pressure_waves_plot_data(transducers=transducers[0], phase=0, type="complex"):
    transducers = make_list(transducers)
    d = get_pressure_wave(x, z, transducers, phase=phase, type=type)

    if type == "simple":
        r = len(transducers)
    elif type == "complex":
        r = 650 * (len(transducers) / 32)
    else:
        r = d.max

    return Plot_Data(d, gif_cmap, vmin=-r, vmax=r, desc=f"{type} Waves")


def plot_interference(transducers=transducers, phase=0, phase_shift=0, left="complex", right=None):

    d1 = get_interference(x, z, transducers, phase, phase_shift, left)

    if(left == "simple"):r = 50*(len(transducers[0]) / params.COUNT_PER_ARRAY)
    elif(left == "complex"): r = 960*(len(transducers[0]) / params.COUNT_PER_ARRAY)
    else: r = 0

    data1 = Plot_Data(d1, custom_cmap, vmin=-r, vmax=r, desc=f"{left} Interference")


    if(right is not None):

        d2 = get_interference(x,z, transducers, phase, phase_shift, right)

        if(right == "simple"):r = 50*(len(transducers[0]) / params.COUNT_PER_ARRAY)
        elif(right == "complex"): r = 960*(len(transducers[0]) / params.COUNT_PER_ARRAY)
        else: r = 0

        data2 = Plot_Data(d2, custom_cmap, vmin=-r, vmax=r, desc=f"{right} Interference")

        plot(data1, data2)
    else:
        #print(np.amax(data1.data))
        #print(np.amin(data1.data))
        plot(data1)


def get_interference_plot_data(transducers=transducers, phase=0, phase_shift=0, type="complex"):
    d = get_interference(x, z, transducers, phase, phase_shift, type)

    if type == "simple":
        r = 50 * (len(transducers[0]) / params.COUNT_PER_ARRAY)
    elif type == "complex":
        r = 960 * (len(transducers[0]) / params.COUNT_PER_ARRAY)
    else:
        r = 0

    return Plot_Data(d, custom_cmap, vmin=-r, vmax=r, desc=f"{type} Interference")


def plot_plane(x=nx, z=nz):

    data = get_pressure_change(x, z, transducers, type="simple")

    fig = plt.figure(num=1, clear=True)
    ax = fig.add_subplot(1, 1, 1, projection='3d')

    ax.plot_surface(x, z, data, cmap=plane_map, vmin=160, vmax=220)
    ax.set(xlabel='x', ylabel='y', zlabel='Pressure Change',
           title='Absolute Pressure Change (by avg)')

    fig.tight_layout()
    plt.show()


def plot_pressure_change(transducers=transducers, phase_shift=0, left="complex", right=None, x=x, z=z):

    if left == "simple":basemin=150;basemax=250
    elif left == "complex": basemin=2500;basemax=5000

    d1 = get_pressure_change(x, z, transducers, type=left)
    data1 = Plot_Data(d1, integral_cmap, vmin=basemin*(len(transducers[0])/params.COUNT_PER_ARRAY), vmax=basemax*(len(transducers[0])/params.COUNT_PER_ARRAY), desc=f"{left} Pressure Change")

    if(right is not None):

        if right == "simple":base_min=150;basemax=250
        elif right == "complex": basemin=2500;basemax=5000

        d2 = get_pressure_change(x, z, transducers, type=right)
        data2 = Plot_Data(d2, integral_cmap, vmin=basemin*(len(transducers[0])/params.COUNT_PER_ARRAY), vmax=basemax*(len(transducers[0])/params.COUNT_PER_ARRAY), desc=f"{right} Pressure Change")

        plot(data1, data2)
    else:
        plot(data1)


def get_pressure_change_plot_data(transducers=transducers, type="complex", x=x, z=z):
    if type == "simple":
        basemin = 150
        basemax = 250
    elif type == "complex":
        basemin = 2500
        basemax = 5000
    else:
        basemin = 0
        basemax = 0

    d = get_pressure_change(x, z, transducers, type=type)
    return Plot_Data(
        d,
        integral_cmap,
        vmin=basemin * (len(transducers[0]) / params.COUNT_PER_ARRAY),
        vmax=basemax * (len(transducers[0]) / params.COUNT_PER_ARRAY),
        desc=f"{type} Pressure Change"
    )


def plot_pressure_over_time(transducer, point, type="simple"):

    x = []
    y = []

    for t in range(0,100):
        t = t/100*2*np.pi
        x.append(t)
        y.append(modules.physics.get_pressure_by_transducer_in_point(point, transducer, t, type))

    fig=plt.figure(figsize=(5,2.8))
    plt.scatter(x,y)
    plt.show()


def plot_everything_same_window(transducer=base_transducer, point=np.array([0, 0, 0]), type="complex", show_loading_bar=True):
    plt.rcParams["axes.grid"] = False

    total_steps = 6
    if show_loading_bar:
        _print_loading_bar(0, total_steps, "Starting")

    interference_data = get_interference_plot_data(type=type)
    if show_loading_bar:
        _print_loading_bar(1, total_steps, "Interference ready")

    waves_data = get_pressure_waves_plot_data(type=type)
    if show_loading_bar:
        _print_loading_bar(2, total_steps, "Waves ready")

    pressure_change_data = get_pressure_change_plot_data(type=type)
    if show_loading_bar:
        _print_loading_bar(3, total_steps, "Pressure change ready")

    t_values = np.linspace(0, 2 * np.pi, 100)
    pressure_values = np.array([
        modules.physics.get_pressure_by_transducer_in_point(point, transducer, t, type)
        for t in t_values
    ], dtype=float)
    if show_loading_bar:
        _print_loading_bar(4, total_steps, "Time series ready")

    finite_mask = np.isfinite(pressure_values)

    fig = plt.figure(figsize=(16, 8))
    gs = fig.add_gridspec(2, 3)

    ax1 = fig.add_subplot(gs[0, 0])
    im1 = _render_plot_data_on_axis(ax1, interference_data)
    fig.colorbar(im1, ax=ax1, shrink=.7)

    ax2 = fig.add_subplot(gs[0, 1])
    im2 = _render_plot_data_on_axis(ax2, waves_data)
    fig.colorbar(im2, ax=ax2, shrink=.7)

    ax3 = fig.add_subplot(gs[0, 2])
    im3 = _render_plot_data_on_axis(ax3, pressure_change_data)
    fig.colorbar(im3, ax=ax3, shrink=.7)

    ax4 = fig.add_subplot(gs[1, :])
    ax4.scatter(t_values[finite_mask], pressure_values[finite_mask])
    ax4.set_title(f"{type} Pressure over Time")
    ax4.set_xlabel("t")
    ax4.set_ylabel("Pressure")

    fig.tight_layout()
    if show_loading_bar:
        _print_loading_bar(5, total_steps, "Rendering")

    plt.show()
    if show_loading_bar:
        _print_loading_bar(6, total_steps, "Done")


if (__name__ == "__main__"):
    plot_pressure_waves(left="simple", right="complex")