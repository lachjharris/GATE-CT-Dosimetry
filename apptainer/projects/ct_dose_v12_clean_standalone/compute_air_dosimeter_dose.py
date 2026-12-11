import json
import numpy as np
from pathlib import Path

# Same corrected full-detector scale factor as v9.
scale_factor = 736392.9434872426

mhd = Path("output/AirDosimeterDose-Dose.mhd")

header = {}
for line in mhd.read_text().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        header[k.strip()] = v.strip()

dim_x, dim_y, dim_z = map(int, header["DimSize"].split())
raw = mhd.parent / header["ElementDataFile"]

dose = np.fromfile(raw, dtype=np.float32).reshape((dim_z, dim_y, dim_x))
scaled = dose * scale_factor

print("Air dosimeter slab:")
print("  size: 20 x 20 x 1 mm")
print("  centre z: -6.75 mm")
print("  resolution:", dim_x, dim_y, dim_z)
print()

print("Unscaled air dose:")
print("  min:", dose.min())
print("  max:", dose.max())
print("  mean:", dose.mean())
print("  nonzero:", np.count_nonzero(dose), "/", dose.size)

print()
print("Scale factor:", scale_factor)

print()
print("Scaled air dose [Gy]:")
print("  min:", scaled.min())
print("  max:", scaled.max())
print("  mean:", scaled.mean())
print("  nonzero:", np.count_nonzero(scaled), "/", scaled.size)
print("  p50:", np.percentile(scaled, 50))
print("  p90:", np.percentile(scaled, 90))
print("  p95:", np.percentile(scaled, 95))
print("  p99:", np.percentile(scaled, 99))

nonzero = scaled[scaled > 0]
print()
print("Scaled air dose, nonzero only [Gy]:")
if nonzero.size:
    print("  mean:", nonzero.mean())
    print("  p50:", np.percentile(nonzero, 50))
    print("  p90:", np.percentile(nonzero, 90))
    print("  p95:", np.percentile(nonzero, 95))
    print("  p99:", np.percentile(nonzero, 99))
else:
    print("  no nonzero voxels")

print()
print("Comparison:")
print("  measured air dose [Gy]: 2.4")
print("  simulated air slab mean [Gy]:", scaled.mean())
print("  simulated / measured:", scaled.mean() / 2.4)
