from modules.plottings import *
import numpy as np


if(__name__ == "__main__"):


    setup_levitator()
    bottom_transducer = Transducer(np.array([0, 0, 0]), np.array([0, 0, 1]), 0)
    top_transducer = Transducer(np.array([0, 0, params.HEIGHT]), np.array([0, 0, -1]), 0)

    #plot_transducers(bottom_transducer, [])
    #plot_directivity_function(bottom_transducer) #Ausbreitungs richtung
    #plot_pressure_waves(bottom_transducer, left="complex") # Wellen Ausbreitung
    #plot_transducers() # alle Transducer
    plot_interference() # Interferenz alle