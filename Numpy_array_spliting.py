import numpy as np
import json 

with open ("voltages.json", "r") as file:
    data = json.load(file)
sample_rate = data["Sample Rate"]
''' NO. of Samples = total samples in one second(48000 Hz )      X      Time (20 ms)/1000(in seconds) this is the formula used
for to calculate the frame size; where number of samples is equal to frame size '''
'Now we have calculate number of frames or you can say frame size  '

Frame_size = sample_rate*(20/1000)
'Now we need frequency spacing to make a spectogram matrix that stores data coming from STFT(Short term fourier series)'

Frequency_Spacing = sample_rate / Frame_size


'Spectogram matrix is initialized now I need to fill in the values'
'Nyquist frequency ; kaha se leke kaha tk leni h frequency ko '
'is calculated using Sample rate //2 +1 '
spectogram_matrix =  [[0 for x in range(int(Frame_size))] for y in range(0, sample_rate // 2 +1, int(Frequency_Spacing))]

'Importing the numpy array'
audio = np.load("audio.nyp")

np.split(audio,Frame_size)
