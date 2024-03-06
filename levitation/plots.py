"""All drawings. Every function returns a matplotlib figure, main.py shows or saves it."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.widgets import Button, RadioButtons, Slider
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from levitation.field import at_time, directivity, pressure, still_points
from levitation.levitator import Transducer

INK, QUIET, LINE, HOUSING = "#191919", "#666666", "#c2c2c2", "#474747"
LOW, HIGH, SWING = "#257de0", "#ec4647", "#6a4ce2"

# Pressure: blue is below, red above the normal air pressure, light grey is normal.
FIELD_COLORS = LinearSegmentedColormap.from_list(
    "field", ["#0e3d7e", LOW, "#9dc8f7", "#efefef", "#f8b0b0", HIGH, "#8a1b1c"]
)
# Strength of the swing: white is still.
SWING_COLORS = LinearSegmentedColormap.from_list(
    "swing", ["#ffffff", "#dcd5fb", "#b3a4f3", "#8d76eb", SWING, "#4a2fb4", "#2c1a75"]
)

HOUSING_DEPTH = 0.007  # m, only for the drawing
HALF_WIDTH = 0.04  # m, how far the drawings reach to the left and right
MARGIN = 0.01  # m, space behind the bowls

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Arial", "Segoe UI", "DejaVu Sans"],
        "text.color": INK,
        "axes.edgecolor": LINE,
        "axes.labelcolor": QUIET,
        "axes.titlelocation": "left",
        "axes.titlesize": 12,
        "axes.titlepad": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": LINE,
        "ytick.color": LINE,
        "xtick.labelcolor": QUIET,
        "ytick.labelcolor": QUIET,
    }
)


# The cross-section through the middle of the levitator


def section_grid(levitator, resolution):
    """Points of the plane y = 0 in metres."""
    x = np.linspace(-HALF_WIDTH, HALF_WIDTH, resolution)
    rows = round(resolution * (levitator.height + 2 * MARGIN) / (2 * HALF_WIDTH))
    z = np.linspace(-MARGIN, levitator.height + MARGIN, rows)
    return np.meshgrid(x, z)


def behind_the_bowls(x, z, levitator):
    """True for points that lie behind the transducers, where the formula says nothing useful."""
    bowl = levitator.height / 2
    rim = max(np.hypot(t.position[0], t.position[1]) for t in levitator.lower) + levitator.radius
    depth = bowl - np.sqrt(bowl**2 - np.minimum(np.abs(x), min(rim, bowl)) ** 2)
    return (z < depth) | (z > levitator.height - depth)


def section(levitator, resolution, model, transducers=None):
    x, z = section_grid(levitator, resolution)
    values = pressure(x, 0.0, z, levitator, transducers, model)
    if transducers is None:
        return np.ma.masked_where(behind_the_bowls(x, z, levitator), values)
    return np.ma.masked_where(z < transducers[0].position[2], values)


def loudest(values):
    """Strongest swing, without the few points right in front of a transducer."""
    return np.percentile(np.abs(values).compressed(), 99.7)


def strongest_moment(values):
    """The phase at which the loudest point has its highest pressure."""
    return np.angle(values.flat[np.argmax(np.where(values.mask, 0, np.abs(values)))])


def draw_section(ax, values, levitator, colors, limits, title, scale=None, transducers=None):
    """Draw the values of a cross-section, the transducers that the section cuts, and the axes in centimetres."""
    extent = [-HALF_WIDTH * 100, HALF_WIDTH * 100, -MARGIN * 100, (levitator.height + MARGIN) * 100]
    image = ax.imshow(
        values, cmap=colors, vmin=limits[0], vmax=limits[1], origin="lower", extent=extent, interpolation="bilinear"
    )
    for transducer in levitator.transducers if transducers is None else transducers:
        if abs(transducer.position[1]) < 1e-9:
            across = np.array([-transducer.direction[2], transducer.direction[0]]) * levitator.radius * 0.94
            front = transducer.position[[0, 2]]
            back = front - transducer.direction[[0, 2]] * HOUSING_DEPTH
            ax.add_patch(
                plt.Polygon(np.array([front + across, front - across, back - across, back + across]) * 100, fc=HOUSING)
            )
    ax.set(xlim=extent[:2], ylim=extent[2:], xlabel="cm", ylabel="cm", title=title, aspect="equal")
    if scale:
        ticks, labels = scale
        bar = ax.figure.colorbar(image, ax=ax, shrink=0.45, aspect=16, pad=0.04, ticks=ticks)
        bar.ax.set_yticklabels(labels)
        bar.outline.set_visible(False)
        bar.ax.tick_params(length=0)
    return image


def mark_still_places(ax, levitator):
    heights = still_points(levitator) * 100
    ax.plot(np.zeros_like(heights), heights, "o", ms=5, mfc="white", mec=INK, mew=1)


def draw_field(ax, levitator, resolution, model, title, transducers=None):
    values = section(levitator, resolution, model, transducers)
    top = loudest(values)
    scale = ([-top, 0, top], ["low", "normal", "high"])
    values = at_time(values, strongest_moment(values))
    draw_section(ax, values, levitator, FIELD_COLORS, (-top, top), title, scale, transducers)


def draw_swing(ax, levitator, resolution, model, title):
    values = np.abs(section(levitator, resolution, model))
    top = loudest(values)
    draw_section(ax, values, levitator, SWING_COLORS, (0, top), title, ([0, top], ["still", "strong"]))
    if model == "complex":
        mark_still_places(ax, levitator)


def side_by_side(draw, models, title):
    fig, axes = plt.subplots(1, len(models), figsize=(5.4 * len(models), 6.6), layout="constrained", squeeze=False)
    for ax, model in zip(axes[0], models):
        draw(ax, model, f"{title}, model “{model}”" if len(models) > 1 else title)
    return fig


def field(levitator, resolution, models):
    return side_by_side(
        lambda ax, model, title: draw_field(ax, levitator, resolution, model, title), models, "Pressure at one moment"
    )


def swing(levitator, resolution, models):
    return side_by_side(
        lambda ax, model, title: draw_swing(ax, levitator, resolution, model, title), models, "Strength of the swing"
    )


# A single transducer


def single():
    return [Transducer(np.zeros(3), np.array([0.0, 0.0, 1.0]))]


def draw_wave(ax, levitator, resolution, model, title):
    values = section(levitator, resolution, model, single())
    top = np.percentile(np.abs(values).compressed(), 97)
    scale = ([-top, 0, top], ["low", "normal", "high"])
    draw_section(ax, at_time(values, 0), levitator, FIELD_COLORS, (-top, top), title, scale, single())


def wave(levitator, resolution, models):
    return side_by_side(
        lambda ax, model, title: draw_wave(ax, levitator, resolution, model, title), models, "Wave of one transducer"
    )


def directivity_curve(levitator, resolution, models):
    angle = np.linspace(-90, 90, 721)
    strength = np.abs(directivity(np.sin(np.radians(angle)), levitator.wavenumber * levitator.radius))
    fig, ax = plt.subplots(figsize=(6.6, 4.2), layout="constrained")
    ax.plot(angle, strength * 100, color=SWING, lw=2)
    ax.set(xlim=(-90, 90), ylim=(0, 105), title="Where one transducer sends its sound")
    ax.set_xticks([-90, -45, 0, 45, 90], ["90° left", "45°", "straight ahead", "45°", "90° right"])
    ax.set_yticks([0, 50, 100], ["0 %", "50 %", "100 %"])
    ax.grid(axis="y", color="#e7e7e7", lw=0.8)
    ax.set_axisbelow(True)
    return fig


# Views in space


def calm_axes(ax):
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_visible(False)
        axis._axinfo["grid"].update(color="#e7e7e7", linewidth=0.6)
    ax.locator_params(axis="x", nbins=4)
    ax.locator_params(axis="y", nbins=4)


def draw_bowls(ax, levitator, rays=True):
    """Draw every transducer as a disc and a thin line to the point at which it is aimed."""
    turn = np.linspace(0, 2 * np.pi, 25)
    discs = []
    for transducer in levitator.transducers:
        side = np.cross(transducer.direction, [0.0, 1.0, 0.0])
        side /= np.linalg.norm(side)
        other = np.cross(transducer.direction, side)
        circle = np.outer(np.cos(turn), side) + np.outer(np.sin(turn), other)
        discs.append((transducer.position + circle * levitator.radius * 0.94) * 100)
        if rays:
            ax.plot(*np.array([transducer.position, levitator.center]).T * 100, color=LINE, lw=0.5)
    ax.add_collection3d(Poly3DCollection(discs, fc=HOUSING, ec="white", lw=0.5, alpha=0.92))
    width = HALF_WIDTH * 100
    ax.set(xlim=(-width, width), ylim=(-width, width), zlim=(0, levitator.height * 100))
    ax.set_box_aspect((2 * width, 2 * width, levitator.height * 100))
    ax.set(xlabel="x in cm", ylabel="y in cm", zlabel="z in cm")
    calm_axes(ax)


def bowls(levitator, resolution, models):
    fig = plt.figure(figsize=(6.6, 6.6), layout="constrained")
    ax = fig.add_subplot(projection="3d")
    draw_bowls(ax, levitator)
    ax.set_title(f"{len(levitator.transducers)} transducers, all aimed at the centre")
    return fig


def relief(levitator, resolution, models):
    """The strength of the swing around the centre as a landscape. The valleys are the still places."""
    steps = min(resolution, 160)
    x, z = np.meshgrid(np.linspace(-0.01, 0.01, steps), levitator.height / 2 + np.linspace(-0.012, 0.012, steps))
    height = np.abs(pressure(x, 0.0, z, levitator, model=models[0]))
    fig = plt.figure(figsize=(7.2, 6.2), layout="constrained")
    ax = fig.add_subplot(projection="3d")
    ax.plot_surface(x * 100, z * 100, height / height.max(), cmap=SWING_COLORS, rcount=steps, ccount=steps, lw=0)
    ax.set(xlabel="x in cm", ylabel="z in cm", zticks=[0, 1], title="Strength of the swing around the centre")
    ax.set_zticklabels(["still", "strong"])
    calm_axes(ax)
    ax.view_init(elev=42, azim=-62)
    return fig


def slice_view(levitator, resolution, models):
    """Move a slice through the field. The slider sets the position, the buttons turn the slice or play it."""
    steps = min(resolution, 220)
    reach = {"x": (-0.03, 0.03), "y": (-0.03, 0.03), "z": (0.012, levitator.height - 0.012)}
    names = "xyz"

    def cut(axis, share):
        across, up = (name for name in names if name != axis)
        first, second = np.meshgrid(np.linspace(*reach[across], steps), np.linspace(*reach[up], steps))
        place = reach[axis][0] + share * (reach[axis][1] - reach[axis][0])
        points = {across: first, up: second, axis: np.full_like(first, place)}
        swings = np.abs(pressure(*(points[name] for name in names), levitator, model=models[0]))
        return points, swings, across, up, place

    top = np.abs(pressure(0.0, 0.0, np.linspace(*reach["z"], 2000), levitator, model=models[0])).max()
    fig = plt.figure(figsize=(11, 6.8))
    space = fig.add_axes([0.0, 0.16, 0.52, 0.78], projection="3d")
    flat = fig.add_axes([0.59, 0.24, 0.36, 0.64])
    draw_bowls(space, levitator, rays=False)
    state = {"axis": "y", "surface": None, "step": 0.02}

    def draw(share):
        points, swings, across, up, place = cut(state["axis"], share)
        if state["surface"]:
            state["surface"].remove()
        state["surface"] = space.plot_surface(
            *(points[name] * 100 for name in names),
            facecolors=SWING_COLORS(np.clip(swings / top, 0, 1)),
            rcount=70,
            ccount=70,
            shade=False,
            lw=0,
            antialiased=False,
        )
        flat.clear()
        extent = [edge * 100 for name in (across, up) for edge in reach[name]]
        flat.imshow(swings, cmap=SWING_COLORS, vmin=0, vmax=top, origin="lower", extent=extent)
        flat.set(xlabel=f"{across} in cm", ylabel=f"{up} in cm", title=f"Slice at {state['axis']} = {place * 100:.1f} cm")
        fig.canvas.draw_idle()

    slider = Slider(fig.add_axes([0.22, 0.07, 0.5, 0.03]), "Position", 0, 1, valinit=0.5, color=SWING)
    slider.valtext.set_visible(False)
    slider.vline.set_visible(False)
    slider.on_changed(draw)
    choice = RadioButtons(fig.add_axes([0.03, 0.02, 0.1, 0.13], frameon=False), names, active=1, activecolor=SWING)
    play = Button(fig.add_axes([0.8, 0.055, 0.12, 0.06]), "Play")

    def turn(axis):
        state["axis"] = axis
        draw(slider.val)

    def move():
        if not 0 <= slider.val + state["step"] <= 1:
            state["step"] *= -1
        slider.set_val(slider.val + state["step"])

    timer = fig.canvas.new_timer(interval=120)
    timer.add_callback(move)
    running = {"now": False}

    def toggle(_):
        running["now"] = not running["now"]
        play.label.set_text("Pause" if running["now"] else "Play")
        (timer.start if running["now"] else timer.stop)()
        fig.canvas.draw_idle()

    choice.on_clicked(turn)
    play.on_clicked(toggle)
    draw(0.5)
    fig.controls = (slider, choice, play, timer)  # keeps them alive as long as the window is open
    return fig


# Over time


def period(levitator, resolution, models):
    """Pressure at two points on the axis during one period: in the centre and a quarter of a wavelength above it."""
    phase = np.linspace(0, 2 * np.pi, 200)
    above = levitator.height / 2 + levitator.wavelength / 4
    curves = {
        "centre": (QUIET, pressure(0.0, 0.0, levitator.height / 2, levitator, model=models[0])),
        f"{levitator.wavelength * 250:.1f} mm higher": (SWING, pressure(0.0, 0.0, above, levitator, model=models[0])),
    }
    top = max(abs(value) for _, value in curves.values())
    fig, ax = plt.subplots(figsize=(7.2, 4.2), layout="constrained")
    for name, (color, value) in curves.items():
        line = at_time(value, phase) / top
        ax.plot(phase / levitator.frequency / (2 * np.pi) * 1e6, line, color=color, lw=2)
        ax.annotate(name, (1, line[-1]), xycoords=("axes fraction", "data"), xytext=(8, 0), textcoords="offset points", va="center")
    ax.set(xlim=(0, 1e6 / levitator.frequency), xlabel="microseconds", title="Pressure during one period")
    ax.set_yticks([-1, 0, 1], ["low", "normal", "high"])
    ax.grid(axis="y", color="#e7e7e7", lw=0.8)
    ax.set_axisbelow(True)
    return fig


def animation(levitator, resolution, models, frames=24):
    """The pressure during one period. The marked places on the axis stay still."""
    values = section(levitator, resolution, models[0])
    top = loudest(values)
    fig, ax = plt.subplots(figsize=(4.4, 6.2), layout="constrained")
    image = draw_section(ax, at_time(values, 0), levitator, FIELD_COLORS, (-top, top), "Pressure during one period")
    mark_still_places(ax, levitator)

    def draw(frame):
        image.set_data(at_time(values, 2 * np.pi * frame / frames))
        return (image,)

    fig.film = FuncAnimation(fig, draw, frames=frames, interval=70, blit=False)
    return fig


def overview(levitator, resolution, models):
    """The four most important views in one window."""
    fig = plt.figure(figsize=(17, 6.4), layout="constrained")
    grid = fig.add_gridspec(1, 4, width_ratios=(1.3, 1, 1, 1))
    space = fig.add_subplot(grid[0], projection="3d")
    draw_bowls(space, levitator)
    space.set(title=f"{len(levitator.transducers)} transducers, all aimed at the centre", zlabel="")
    draw_wave(fig.add_subplot(grid[1]), levitator, resolution, models[0], "Wave of one transducer")
    draw_field(fig.add_subplot(grid[2]), levitator, resolution, models[0], "All together, at one moment")
    draw_swing(fig.add_subplot(grid[3]), levitator, resolution, models[0], "Strength of the swing")
    return fig
