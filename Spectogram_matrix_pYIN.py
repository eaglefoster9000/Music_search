import numpy as np
import json 
import sys
from numpy.lib.stride_tricks import sliding_window_view

with open ("voltages.json", "r") as file:
    data = json.load(file)

sample_rate = data["Sample Rate"]
Total_Samples = data["Total Samples"]
np.set_printoptions(threshold=sys.maxsize)






'Nyquist frequency ; kaha se leke kaha tk leni h frequency ko in row of spectogram matrix '
'is calculated using Sample rate divided by 2 and plus one becuase range is off by one '

# Correction: +1 applies to frequency bin count, not Nyquist frequency
Nyquist_Frequency = sample_rate / 2



'Hop_size tells me Kitne samples ke baad overlap krna start hoga'
'Formula for it => Hop_size = total frames per second or sample frame frequency X Hop_duration(for now 10 millisecond)/1000(in seconds)'

Hop_size = int(sample_rate *(10/1000))





''' NO. of Samples in a frame = total samples in one second(48000 Hz )      X      Time (20 ms)/1000(in seconds) this is the formula used
for to calculate the frame size; where number of samples is equal to frame size '''
'USed 50 ms in time instead of 20 millisecond'
'Now we have calculate number of frames or you can say frame size  '

Frame_size = int(sample_rate*(50/1000))

Total_Frames =( Total_Samples - int(Frame_size)) // int(Hop_size) +1

'used for zero padding'

fft_length = 2*int(Frame_size) -1




'Definig lags and they are nothing just lag 0 means referecnce set of sample and lag 1 means moved by 1 sample '
'Numbers of lags is equal to time period from which you can calculate freequency of the frame or a wave '

# Time period in seconds = selected lag / sample_rate

f_min =80
f_max = 1000

'Changes here used floor fucniton instead of ciel to calculate minimum lag and vice versa'
min_lag = max(
    1,
    int(np.floor(sample_rate / f_max))
)

max_lag = min(
    int(np.ceil(sample_rate / f_min)),
    Frame_size - 2
)

# One additional lag for local minima detection and interpolation

lags = np.arange(max_lag + 2)


'Now we need frequency spacing to make a spectogram matrix that stores data coming from STFT(Short term fourier series)'

# STFT stands for Short-Time Fourier Transform

Frequency_Spacing = sample_rate / fft_length


'Spectogram matrix is initialized now I need to fill in the values'

'spectogram_matrix =  [[0 for x in range(int(Total_Frames))] for y in range(0, Nyquist_Frequency, int(Frequency_Spacing))]'
'unnecessary |'

'Importing the numpy array'

audio = np.load("audio.npy").astype(np.float64)

if audio.ndim != 1 or len(audio) < Frame_size:
    raise ValueError("Expected mono audio containing at least one full frame.")


'Split the numpy array into the frame sizes '
'Now can Access frames, e.g. frame[0]'

'frames = np.split(audio, Total_Frames) now this is useful to calculate RMS but we are calculating DFT for each frames'
'so we need overalapping frames '
'this is how we create overlapping frames'

v = sliding_window_view(audio,int(Frame_size))[::int(Hop_size)]

Total_Frames = v.shape[0]


'Applying DFT'

'Axis = 0 means calculate DFT from column values and AXis = 1 means calculate it from rows value'


# rfft omits redundant negative frequency bins
# Negative amplitude samples are still included

spectogram_matrix = (np.fft.rfft(v,n = fft_length, axis=1)).T

np.save("spectogram.npy", spectogram_matrix)

magnitude = np.abs(spectogram_matrix)

power = magnitude **2


'Autocorrelation with zero padding'
'Autocorrelation theorem where you multiply real to imaginary you get the magnitude squared of that element '


R = np.fft.irfft(power,n=fft_length, axis = 0)


square_amplitudes = np.square(v, dtype=np.float64)

C = np.cumsum(square_amplitudes, axis =1)

'adding 0 element in starting '

C = np.pad(C, ((0, 0), (1, 0)), mode="constant")

'C[row_start:row_stop:row_step, column_start:column_stop:column_step]'
'Reference signal Energy'

E1 = C[:, Frame_size - lags].T

'Shifted signal Energy'

E2 = (C[:, -1:] - C[:, lags]).T

'Correlation energy'

R_selected = R[lags, :]


'YIN or Difference function'
'Autocorrelation mein hum amplitude samples ko multiply karte hain.'

'YIN Difference Function mein hum amplitude samples ko subtract karte hain, square karte hain, aur add karte hain.'
'Zero ka matlab hai ki compare kiye gaye amplitude samples mein koi difference nahi hai.'

D = E1 + E2 - 2*R_selected

D = np.maximum(D,0)

D[0,:] = 0

print(D[:,0])
print(D.shape)
print(D[:,0].shape)




# Cumulative Mean Normalized Difference Function (CMNDF)
#YE kya krta h using cumsum function ye pehele add krta h values ko till the given lag lets say n uske baad uska mean nikalta h
# then ye formula lgta h; the calculated meanof differnece values/the actual difference value
# and this helps us to find the relationship between mean till lag n and the the calcualted mean from the accumalated sum  

# Step 1 - Cumulative sum of differences
# A low value suggests a possible repeating amplitude pattern; it is not a probability.
cumulative_difference = np.cumsum(
    D[1:, :],
    axis=0
)

# Step 2 - Convert lags into column vector

lag_column = lags[1:, np.newaxis]

# Step 3 - Calculate running average

cumulative_mean = cumulative_difference / lag_column

# Step 4 - Initialize normalized difference matrix

CMNDF = np.ones_like(D, dtype=np.float64)

# Step 5 - Normalize differences

np.divide(
    D[1:, :],
    cumulative_mean,
    out=CMNDF[1:, :],
    where=cumulative_mean > 0
)
 
print("Difference matrix", D.shape)
print("CMNDF matrix", CMNDF.shape)
print(CMNDF)

# Local minima detection

local_minima = np.zeros_like(CMNDF, dtype=bool)

local_minima[1:-1, :] = (
    (CMNDF[1:-1, :] < CMNDF[:-2, :]) &
    (CMNDF[1:-1, :] < CMNDF[2:, :])
)

# Remove candidates below minimum lag

local_minima[:min_lag, :] = False

frame_index = 0

candidate_lags = np.where(
    local_minima[:, frame_index]
)[0]

candidate_frequencies = sample_rate / candidate_lags

candidate_values = CMNDF[candidate_lags, frame_index]

print(candidate_lags)
print(candidate_frequencies)
print(candidate_values)



#.
#                     pYIN STARTS HERE
#.


# Step 1 - Creating logarithmic pitch bins
# One octave contains 12 semitones
# One semitone contains 100 cents
# We are using 10 cents per pitch bin

bins_per_octave = 120

n_bins = 1 + int(
    np.floor(bins_per_octave * np.log2(f_max / f_min))
)

pitch_grid = f_min * 2 ** (
    np.arange(n_bins) / bins_per_octave
)


# Step 2 - Creating multiple thresholds
# Beta distribution with alpha = 2 and beta = 18

n_thresholds = 100

edges = np.linspace(0, 1, n_thresholds + 1)

# Cumulative distribution function of Beta(2,18)

cdf = 1 - (1 - edges)**18 * (1 + 18 * edges)

# Probability associated with each threshold interval

threshold_mass = np.diff(cdf)

thresholds = edges[1:]


# Step 3 - Initialize observation probability matrix
# First half represents voiced states
# Second half represents unvoiced states

observations = np.zeros((2 * n_bins, Total_Frames))


# Step 4 - Process pitch candidates of every frame

for t in range(Total_Frames):

    # Extract all local minima in current frame

    k = np.flatnonzero(local_minima[:, t])

    # Skip frames with no candidates or constant amplitudes

    if k.size == 0 or np.ptp(v[t]) == 0:
        continue


    # Step 5 - Parabolic interpolation
    # Used to estimate fractional lag values

    left = CMNDF[k - 1, t]

    center = CMNDF[k, t]

    right = CMNDF[k + 1, t]

    shift = 0.5 * (left - right) / (
        (left - center) + (right - center)
    )

    interpolated_lags = k + shift


    # Calculate frequency using interpolated lags

    hz = np.clip(
        sample_rate / interpolated_lags,
        f_min,
        f_max
    )


    # Step 6 - Compare each candidate with multiple thresholds

    eligible = center[:, None] < thresholds[None, :]


    # Step 7 - Assign rank to eligible pitch candidates

    rank = np.cumsum(eligible, axis=0) - 1


    # Step 8 - Boltzmann distribution
    # Earlier eligible troughs receive higher probability

    boltzmann_parameter = 2.0

    weights = eligible * np.exp(
        -boltzmann_parameter * rank
    )

    totals = weights.sum(axis=0)


    # Normalize weights

    weights /= np.where(
        totals > 0,
        totals,
        1.0
    )


    # Step 9 - Calculate probability of each pitch candidate

    probabilities = weights @ threshold_mass


    # If no candidate satisfies a threshold
    # Assign small probability to the deepest trough

    no_trough_probability = 0.01

    probabilities[np.argmin(center)] += (
        no_trough_probability *
        threshold_mass[totals == 0].sum()
    )


    # Step 10 - Convert frequencies into pitch bin indices

    bins = np.rint(
        bins_per_octave * np.log2(hz / f_min)
    ).astype(int)


    # Store pitch candidate probabilities
    # Add probabilities if multiple candidates occupy same bin

    np.add.at(
        observations[:, t],
        np.clip(bins, 0, n_bins - 1),
        probabilities
    )



#.
#              VOICED AND UNVOICED PROBABILITIES



# Step 11 - Calculate voiced probability of each frame

voiced_probability = np.clip(
    observations[:n_bins].sum(axis=0),
    0,
    1
)


# Calculate unvoiced probability

unvoiced_probability = 1 - voiced_probability


# Distribute unvoiced probability across unvoiced states

observations[n_bins:] = unvoiced_probability / n_bins

# Reject pitch candidates with insufficient
# voicing confidence

confidence_threshold = 0.20

low_confidence = (
    voiced_probability < confidence_threshold
)

observations[:n_bins, low_confidence] = 0.0

observations[n_bins:, low_confidence] = (
    1.0 / n_bins
)

#.
#                   HIDDEN MARKOV MODEL
#.


# Step 12 - Define maximum pitch transition rate
# Measured in octaves per second

max_transition_rate = 35.92


# Calculate maximum allowed pitch movement between frames

radius = min(
    n_bins - 1,
    max(
        1,
        round(
            max_transition_rate *
            bins_per_octave *
            Hop_size /
            sample_rate
        )
    )
)


# Creating neighbouring pitch bin offsets

offsets = np.arange(-radius, radius + 1)


# Creating possible previous pitch indices

indices = np.arange(n_bins)[:, None] + offsets


# Checking valid pitch indices

inside = (indices >= 0) & (indices < n_bins)

indices = np.clip(indices, 0, n_bins - 1)


# Step 13 - Triangular transition probability distribution
# Nearby pitches receive higher transition probability

triangle = (
    radius + 1 - np.abs(offsets)
) * inside


# Normalize transition probabilities

transition = triangle / triangle.sum(axis=1)[indices]


# Probability of switching between voiced and unvoiced states

switch_probability = 0.01


# Convert probabilities into logarithmic probabilities
# Prevents numerical underflow

with np.errstate(divide="ignore"):

    log_transition = np.log(transition)

    log_obs = np.log(observations)



#.
# VITERBI ALGORITHM
#.


# Step 14 - Initialize backtracking matrix

back = np.zeros(
    (Total_Frames, 2 * n_bins),
    dtype=np.int32
)


# Initialize first frame with uniform prior probabilities

score = log_obs[:, 0] - np.log(2 * n_bins)

rows = np.arange(n_bins)


# Step 15 - Find most probable sequence of pitch states

for t in range(1, Total_Frames):

    next_score = np.empty_like(score)

    # State 0 represents voiced
    # State 1 represents unvoiced

    for state in (0, 1):

        start = state * n_bins

        dest = slice(start, start + n_bins)


        # Probability of remaining in same voicing state

        stay = (
            score[dest] +
            np.log1p(-switch_probability)
        )


        # Probability of changing voicing state

        switch = (
            score[(1 - state) * n_bins + rows] +
            np.log(switch_probability)
        )


        # Select best previous voicing state

        source = np.where(
            stay >= switch,
            start + rows,
            (1 - state) * n_bins + rows
        )


        # Calculate possible transition paths

        paths = (
            np.maximum(stay, switch)[indices] +
            log_transition
        )


        # Select most probable previous pitch

        best = np.argmax(paths, axis=1)


        # Store previous state for backtracking

        back[t, dest] = source[
            indices[rows, best]
        ]


        # Calculate current state probability

        next_score[dest] = (
            paths[rows, best] +
            log_obs[dest, t]
        )

    score = next_score




#BACKTRACKING


# Step 16 - Initialize optimal pitch path

path = np.empty(Total_Frames, dtype=int)


# Select most probable final state

path[-1] = np.argmax(score)


# Trace backwards to obtain optimal sequence

for t in range(Total_Frames - 1, 0, -1):

    path[t - 1] = back[t, path[t]]




#FINAL PITCH CONTOUR



# Step 17 - Identify voiced frames

voiced_flag = path < n_bins


# Initialize pitch contour
# NaN represents an unvoiced frame

Pitch_contour = np.full(Total_Frames, np.nan)


# Convert selected pitch bins into fundamental frequencies

Pitch_contour[voiced_flag] = pitch_grid[
    path[voiced_flag]
]


# Step 18 - Calculate corresponding time of each frame

time_seconds = (
    np.arange(Total_Frames) * Hop_size +
    Frame_size / 2
) / sample_rate


# Final results

print("Pitch contour in Hz")
print(Pitch_contour)

print("Pitch contour shape")
print(Pitch_contour.shape)

print("Voiced probability")
print(voiced_probability)

print("Voiced flags")
print(voiced_flag)

print("Time in seconds")
print(time_seconds)  

np.save("Pitch_contour.npy", Pitch_contour)