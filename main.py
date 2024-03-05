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
    #plot_interference() # Interferenz alle
    #plot_pressure_waves()
    #plot_pressure_change()
    #print((1j * 1j).real)
    #plot_plane()
    #plot
    #plot_directivity_function()
    #plot_pressure_over_time(bottom_transducer, point=np.array([0,0,0]), type="complex")
    #plot_everything_same_window(bottom_transducer, point=np.array([0,0,0]), type="complex")
    plot_3d_model(type="complex", volume_resolution=72, slice_resolution=240)
