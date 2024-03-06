"""Draws the sound field of an acoustic levitator.

Without a view, the overview opens. All views and settings: python main.py --help
"""

import argparse

import matplotlib.pyplot as plt

from levitation import Levitator, plots
from levitation.field import MODELS, still_points

VIEWS = {
    "overview": (plots.overview, "the four most important views in one window"),
    "bowls": (plots.bowls, "how the transducers are arranged"),
    "wave": (plots.wave, "the wave of a single transducer"),
    "directivity": (plots.directivity_curve, "how much sound a transducer sends in which direction"),
    "field": (plots.field, "pressure between the bowls at one moment"),
    "swing": (plots.swing, "how strongly the pressure swings, white places are still"),
    "relief": (plots.relief, "the swing around the centre as a landscape"),
    "slice": (plots.slice_view, "a slice that you can move through the field"),
    "period": (plots.period, "pressure at two points during one period"),
    "animation": (plots.animation, "the field during one period, as a GIF with --save"),
}


def read_arguments():
    parser = argparse.ArgumentParser(
        description="Draws the sound field of an acoustic levitator.",
        epilog="views:\n" + "\n".join(f"  {name:<12} {text}" for name, (_, text) in VIEWS.items()),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("view", nargs="?", default="overview", choices=VIEWS, metavar="view", help="see the list below")
    parser.add_argument("--height", type=float, default=10, metavar="CM", help="distance between the bowls (10)")
    parser.add_argument("--rings", type=int, default=3, metavar="N", help="rings of transducers in each bowl (3)")
    parser.add_argument("--radius", type=float, default=5, metavar="MM", help="radius of a transducer (5)")
    parser.add_argument("--gap", type=float, default=0, metavar="MM", help="space between neighbours in a ring (0)")
    parser.add_argument("--frequency", type=float, default=40, metavar="KHZ", help="frequency of the sound (40)")
    parser.add_argument("--in-phase", action="store_true", help="let both bowls swing together, the centre becomes loud")
    parser.add_argument("--model", choices=MODELS, default="complex", help="complex is closer to reality (complex)")
    parser.add_argument("--compare", action="store_true", help="show both models side by side (wave, field, swing)")
    parser.add_argument("--resolution", type=int, default=400, metavar="N", help="points across the picture (400)")
    parser.add_argument("--save", metavar="FILE", help="save the picture instead of opening a window")
    return parser, parser.parse_args()


def main():
    parser, args = read_arguments()
    settings = {
        "height": args.height / 100,
        "rings": args.rings,
        "radius": args.radius / 1000,
        "gap": args.gap / 1000,
        "frequency": args.frequency * 1000,
    }
    if args.in_phase:
        settings["upper_phase"] = 0.0
    levitator = Levitator(**settings)

    try:
        heights = still_points(levitator) * 100
    except ValueError as problem:
        parser.error(str(problem))
    print(f"{len(levitator.transducers)} transducers, wavelength {levitator.wavelength * 1000:.1f} mm")
    print("Still places on the axis, height in cm:", ", ".join(f"{height:.1f}" for height in heights))

    draw, _ = VIEWS[args.view]
    figure = draw(levitator, args.resolution, MODELS if args.compare else [args.model])
    if not args.save:
        plt.show()
    elif args.view == "animation":
        figure.film.save(args.save, writer="pillow", dpi=100)
    else:
        figure.savefig(args.save, dpi=150)


if __name__ == "__main__":
    main()
