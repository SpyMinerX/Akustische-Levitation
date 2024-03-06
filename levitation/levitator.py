"""The levitator: two bowls of ultrasonic transducers that face each other.

All lengths are in metres. The deepest point of the lower bowl is the origin, z points upwards.
"""

from dataclasses import dataclass
from functools import cached_property

import numpy as np


@dataclass(frozen=True, eq=False)
class Transducer:
    position: np.ndarray  # centre of the front face
    direction: np.ndarray  # unit vector, where the sound goes
    phase: float = 0.0  # rad


@dataclass(frozen=True)
class Levitator:
    height: float = 0.10  # distance between the deepest points of the two bowls
    rings: int = 3  # rings of 6, 12, 18, ... transducers in each bowl
    radius: float = 0.005  # radius of one transducer
    gap: float = 0.0  # extra space between neighbours in a ring
    frequency: float = 40_000.0  # Hz
    speed_of_sound: float = 343.0  # m/s, air at 20 °C
    upper_phase: float = np.pi  # the upper bowl swings against the lower one

    @property
    def wavelength(self):
        return self.speed_of_sound / self.frequency

    @property
    def wavenumber(self):
        return 2 * np.pi / self.wavelength

    @property
    def center(self):
        return np.array([0.0, 0.0, self.height / 2])

    @cached_property
    def lower(self):
        """The transducers of the lower bowl, all at the same distance from the centre and pointing at it."""
        bowl = self.height / 2
        found = []
        for ring in range(1, self.rings + 1):
            count = 6 * ring
            ring_radius = count * (2 * self.radius + self.gap) / (2 * np.pi)
            if ring_radius >= bowl:
                raise ValueError(
                    f"Ring {ring} has a radius of {ring_radius * 100:.1f} cm and does not fit into a bowl with a "
                    f"radius of {bowl * 100:.1f} cm. Use fewer rings or a larger height."
                )
            depth = bowl - np.sqrt(bowl**2 - ring_radius**2)
            for angle in np.arange(count) * 2 * np.pi / count:
                position = np.array([ring_radius * np.cos(angle), ring_radius * np.sin(angle), depth])
                found.append(Transducer(position, (self.center - position) / bowl))
        return found

    @cached_property
    def upper(self):
        """The mirror image of the lower bowl."""
        mirror = np.array([1.0, 1.0, -1.0])
        top = np.array([0.0, 0.0, self.height])
        return [Transducer(t.position * mirror + top, t.direction * mirror, self.upper_phase) for t in self.lower]

    @property
    def transducers(self):
        return self.lower + self.upper
