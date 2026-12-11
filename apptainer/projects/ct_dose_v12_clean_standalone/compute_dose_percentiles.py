import numpy as np
from pathlib import Path

mhd = Path("output/CTDose-Dose-scaled-flatfield.mhd")

header = {}
for line in mhd.read_text().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        header[k.strip()] = v.strip()

dim_x, dim_y, dim_z = map(int, header["DimSize"].split())
raw = mhd.parent / header["ElementDataFile"]

dose = np.fromfile(raw, dtype=np.float32).reshape((dim_z, dim_y, dim_x))

nonzero = dose[dose > 0]

print("All voxels:")
print("  mean:", dose.mean())
print("  max:", dose.max())
print("  p50:", np.percentile(dose, 50))
print("  p90:", np.percentile(dose, 90))
print("  p95:", np.percentile(dose, 95))
print("  p99:", np.percentile(dose, 99))
print("  p99.9:", np.percentile(dose, 99.9))

print()
print("Nonzero voxels only:")
print("  count:", nonzero.size)
print("  mean:", nonzero.mean())
print("  max:", nonzero.max())
print("  p50:", np.percentile(nonzero, 50))
print("  p90:", np.percentile(nonzero, 90))
print("  p95:", np.percentile(nonzero, 95))
print("  p99:", np.percentile(nonzero, 99))
print("  p99.9:", np.percentile(nonzero, 99.9))
