import numpy as np
import json

with open ("voltages.json", "r") as file:
    data = json.load(file)

sample_rate = data["Sample Rate"]


spectogram_matirx = np.load("spectogram.npy")

Frame_size = int(sample_rate*(50/1000))

fft_length = 2*int(Frame_size) -1

'magnitude of individual values '
magnitude = np.abs(spectogram_matirx)

'Squared values of magnitude '
power = magnitude **2

'by autocorrelation Theorem similarity between one frame and shifted frame by lag'
R = np.fft.irfft(power,n= fft_length, axis =1 )

np.save("Autocorrelation.npy",R)
