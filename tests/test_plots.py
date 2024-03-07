"""Draws every view once, without a window."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest

from levitation import Levitator, plots
from levitation.field import MODELS
from main import VIEWS


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("model", MODELS)
def test_every_view_can_be_drawn(view, model):
    draw, _ = VIEWS[view]
    draw(Levitator(), 60, [model]).canvas.draw()
    plt.close("all")


def test_the_slice_follows_its_controls():
    figure = plots.slice_view(Levitator(), 40, ["complex"])
    slider, choice, play, _ = figure.controls
    flat = figure.axes[1]
    assert flat.get_title(loc="left") == "Slice at y = 0.0 cm"
    slider.set_val(1.0)
    assert flat.get_title(loc="left") == "Slice at y = 3.0 cm"
    choice.set_active(2)
    assert flat.get_title(loc="left") == "Slice at z = 8.8 cm"
    slider.set_val(0.5)
    assert np.asarray(flat.images[0].get_array()).max() < 1e-6  # the middle between the bowls is still
    play._observers.process("clicked", None)
    assert play.label.get_text() == "Pause"
    play._observers.process("clicked", None)
    assert play.label.get_text() == "Play"
    plt.close("all")
