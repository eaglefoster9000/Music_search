import numpy as np
import json 
from numpy.lib.stride_tricks import sliding_window_view
with open ("voltages.json", "r") as file:
    data = json.load(file)
sample_rate = data["Sample Rate"]
Total_Samples = data["Total Samples"]

'Nyquist frequency ; kaha se leke kaha tk leni h frequency ko in row of spectogram matrix '
'is calculated using Sample rate divided by 2 and plus one becuase range is off by one '
Nyquist_Frequency = sample_rate // 2 +1



'Hop_size tells me Kitne samples ke baad overlap krna start hoga'
'Formula for it => Hop_size = total frames per second or sample frame frequency X Hop_duration(for now 10 millisecond)/1000(in seconds)'

Hop_size = sample_rate *(10/1000)





''' NO. of Samples in a frame = total samples in one second(48000 Hz )      X      Time (20 ms)/1000(in seconds) this is the formula used
for to calculate the frame size; where number of samples is equal to frame size '''
'Now we have calculate number of frames or you can say frame size  '

Frame_size = sample_rate*(20/1000)
Total_Frames = Total_Samples - int(Frame_size) // int(Hop_size) +1




'Now we need frequency spacing to make a spectogram matrix that stores data coming from STFT(Short term fourier series)'

Frequency_Spacing = sample_rate / Frame_size


'Spectogram matrix is initialized now I need to fill in the values'

spectogram_matrix =  [[0 for x in range(int(Total_Frames))] for y in range(0, Nyquist_Frequency, int(Frequency_Spacing))]

'Importing the numpy array'
audio = np.load("audio.npy")

'Split the numpy array into the frame sizes '
'Now can Access frames, e.g. frame[0]'

'frames = np.split(audio, Total_Frames) now this is useful to calculate RMS but we are calculating DFT for each frames'
'so we need overalapping frames '
'this is how we create overlapping frames'
v = sliding_window_view(audio,int(Frame_size))[::int(Hop_size)]

'Applying DFT'
'Axis = 0 means calculate DFT from column values and AXis = 1 means calculate it from rows value'
'rfft is used to neglect negative samples'
spectogram_matrix = np.abs(np.fft.rfft(v, axis=1)).T

print(spectogram_matrix)
print(spectogram_matrix.shape)

Pitch_contour = [0 for l in range(int(Total_Frames))]
