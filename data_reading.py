import numpy as np
import json

x = 0
f = open("voltages.json", "r")

def load_tester(path):
    with open (path, "r") as file:
        data = json.loads(file.read())
        return np.asarray(data["samples"], dtype=np.float32 )

audio = load_tester("voltages.json")
with open("voltages.json", "r") as file:
    original = json.load(file)

if np.array_equal(np.asarray(original["samples"], dtype=np.float32), audio):
    print("Verification successful")
else:
    print("Mota Bhai Galti hai")

'Saves the file here so we ca import it elsewhere'

np.save("audio.npy", audio)
