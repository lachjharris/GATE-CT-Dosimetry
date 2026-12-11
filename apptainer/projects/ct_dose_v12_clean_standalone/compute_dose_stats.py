import numpy as np
from pathlib import Path

mhd = Path("output/CTDose-Dose.mhd")

header = {}
for line in mhd.read_text().splitlines():
    if "=" in line:
        key, value = line.split("=", 1)
        header[key.strip()] = value.strip()

dim_x, dim_y, dim_z = map(int, header["DimSize"].split())
raw = mhd.parent / header["ElementDataFile"]

dose = np.fromfile(raw, dtype=np.float32).reshape((dim_z, dim_y, dim_x))

print("Dose shape z,y,x:", dose.shape)
print("Dose stats:")
print("  min:", dose.min())
print("  max:", dose.max())
print("  mean:", dose.mean())
print("  nonzero:", np.count_nonzero(dose), "/", dose.size)
