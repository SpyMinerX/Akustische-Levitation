import csv

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

import modules.params
from modules.data_generator import get_pressure_wave, get_interference, get_pressure_change, get_far_field_directivity
from modules.transducer import Transducer, generate_transducers
from modules.plot_data import Plot_Data
from modules.helpers import make_list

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


def plot_pressure_over_time(transducer, point, type="simple"):

    x = []
    y = []

    for t in range(0,100):
        t = t/100*2*np.pi
        x.append(t)
        y.append(modules.physics.get_pressure_by_transducer_in_point(point, transducer, t, "complex"))

    fig=plt.figure(figsize=(5,2.8))
    plt.scatter(x,y)
    plt.show()


if (__name__ == "__main__"):
    plot_pressure_waves(left="simple", right="complex")