"""Checks the simulation against facts that can be worked out by hand. Run with: python -m pytest"""

import numpy as np
import pytest

from levitation import Levitator, Transducer
from levitation.field import at_time, directivity, pressure, still_points


@pytest.fixture
def levitator():
    return Levitator()


def swing_on_axis(levitator, z):
    return np.abs(pressure(0.0, 0.0, z, levitator))


def test_every_transducer_is_aimed_at_the_centre_from_the_same_distance(levitator):
    assert len(levitator.lower) == len(levitator.upper) == 6 + 12 + 18
    for transducer in levitator.transducers:
        way = levitator.center - transducer.position
        assert np.linalg.norm(way) == pytest.approx(levitator.height / 2)
        assert transducer.direction == pytest.approx(way / np.linalg.norm(way))


def test_rings_that_do_not_fit_are_refused():
    with pytest.raises(ValueError, match="does not fit"):
        Levitator(height=0.04, rings=4).lower


def test_directivity_of_a_piston():
    assert directivity(0.0, 3.66) == 1
    assert directivity(0.001, 3.66) == pytest.approx(1, abs=1e-4)  # no jump next to straight ahead
    assert directivity(1.0, 3.8317) == pytest.approx(0, abs=1e-4)  # first zero of the Bessel function J1
    assert directivity(0.5, 3.66) == directivity(-0.5, 3.66)


def test_one_transducer_straight_ahead(levitator):
    single = [Transducer(np.zeros(3), np.array([0.0, 0.0, 1.0]))]
    z = np.linspace(0.01, 0.1, 50)
    expected = np.sin(levitator.wavenumber * z) / z
    assert at_time(pressure(0.0, 0.0, z, levitator, single), 0) == pytest.approx(expected)


def test_the_centre_is_still_when_the_bowls_swing_against_each_other(levitator):
    loudest = swing_on_axis(levitator, np.linspace(0.02, 0.08, 2001)).max()
    assert swing_on_axis(levitator, 0.05) < 1e-9 * loudest


def test_the_centre_is_loud_when_the_bowls_swing_together():
    together = Levitator(upper_phase=0.0)
    z = np.linspace(0.02, 0.08, 2001)
    assert z[swing_on_axis(together, z).argmax()] == pytest.approx(0.05, abs=1e-4)


def test_the_upper_half_mirrors_the_lower_half(levitator):
    x, z = np.meshgrid(np.linspace(-0.03, 0.03, 31), np.linspace(0.015, 0.05, 21))
    below = pressure(x, 0.0, z, levitator)
    above = pressure(x, 0.0, levitator.height - z, levitator)
    assert np.allclose(below, -above)


def test_still_places_are_a_little_more_than_half_a_wavelength_apart(levitator):
    """Many waves cross the axis at an angle. Along the axis they are therefore longer than their wavelength."""
    z = still_points(levitator)
    middle = z[np.abs(z - 0.05) < 0.018]
    gaps = np.diff(middle) / (levitator.wavelength / 2)
    assert 0.05 in z.round(4)
    assert np.all((gaps > 1.05) & (gaps < 1.25))


def test_unknown_model_is_refused(levitator):
    with pytest.raises(ValueError, match="Unknown model"):
        pressure(0.0, 0.0, 0.05, levitator, model="exact")
