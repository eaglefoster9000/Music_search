import numpy as np

Pitch_contour = np.load("Pitch_contour.npy")
size = np.size(Pitch_contour)
print(size)
# print()
'counting number of non zeroes in the the array given by isnan funciton that returns true and false values'
nan_values = np.count_nonzero(np.isnan(Pitch_contour))
print(nan_values)
'agar saari values NaN hain, toh np.nanmin() aur np.nanmax() valid frequencies nahi de payenge.'
min_valid_freq = np.nanmin(Pitch_contour)
max_valid_freq = np.nanmax(Pitch_contour)
print(min_valid_freq)
print(max_valid_freq)

pos_nanvalues = np.argwhere(np.isnan(Pitch_contour))
print(pos_nanvalues)
'It gives true value to nan values and gives false when there is real value '
'and also gives array of bool values (isnan) '
pos_truevalues = np.argwhere(~np.isnan(Pitch_contour))
if np.size(pos_truevalues) == 0:
    raise ValueError("There are no true values")
min_valid_freq = np.nanmin(Pitch_contour)
max_valid_freq = np.nanmax(Pitch_contour)

first_index_truevalue = pos_truevalues[0,0]
last_index_truevalue = pos_truevalues[-1,0]
Pitch_contour = np.delete(Pitch_contour,slice(last_index_truevalue+1 , np.size(Pitch_contour)))
Pitch_contour = np.delete(Pitch_contour,slice(0,first_index_truevalue))
# np.delete(Pitch_contour,slice(last_index_truevalue+1,np.size(Pitch_contour)))
print(Pitch_contour)

'Problem how to get groups of NAN values and there indices'

indices = np.argwhere(np.isnan(Pitch_contour)).flatten() ; 'flatten function being used my ass would not use flatnonzero so to get the '
'values in horizontal way '
'if the difference is 1 they are in continuation else they are'
if indices.size >0:
    groups = np.split(indices, np.where(np.diff(indices) > 1)[0] + 1);'initialization of gap duration and groups array'
else:
    groups = []

gap_duration = np.zeros(len(groups))

for i in range(len(groups)):
    gap_duration[i] = len(groups[i])*10 ;'hopduration is 10 ms '
    'and formula usde is gap duration = len of array where the pyin wasnt able to predict the pitch or somone actually stopped or paused '
    'mid humming multiply by hop size(given in spectogram_matrix file )'


