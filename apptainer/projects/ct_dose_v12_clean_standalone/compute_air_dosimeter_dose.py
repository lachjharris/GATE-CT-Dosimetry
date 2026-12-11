"""Air dosimeter slab dose: mean, statistical uncertainty, and comparison
with the measured air kerma at the same source distance.

Slab: 10 x 10 x 1 mm air, centred at z = -26 mm (129 mm from the source),
outside the rotating phantom's sweep (see dosimeter.mac).
"""
import glob
import numpy as np
from pathlib import Path

# Current flat-field scale factor (assumes the simulated 1 mm Si detector;
# see the detector-efficiency discussion before trusting it).
flatfield_scale_factor = 736392.9434872426

# Direct measurement at the same source-to-dosimeter distance (129 mm).
measured_air_kerma_Gy = 3.465


def read_mhd(path):
    header = {}
    for line in Path(path).read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            header[k.strip()] = v.strip()
    nx, ny, nz = map(int, header["DimSize"].split())
    raw = Path(path).parent / header["ElementDataFile"]
    return np.fromfile(raw, dtype=np.float32).reshape((nz, ny, nx)).astype(np.float64)


dose = read_mhd("output/AirDosimeterDose-Dose.mhd")
unc_files = glob.glob("output/AirDosimeterDose-Dose-Uncertainty.mhd")
n = dose.size
mean = dose.mean()

print("Air dosimeter slab (10 x 10 x 1 mm, z = -26 mm, 129 mm from source)")
print(f"  voxels nonzero: {np.count_nonzero(dose)} / {n}")
print(f"  unscaled mean dose: {mean:.6e} Gy")

if unc_files:
    rel = read_mhd(unc_files[0])          # relative uncertainty per voxel
    sigma_voxel = rel * dose              # absolute 1-sigma per voxel
    sigma_mean = np.sqrt(np.sum(sigma_voxel**2)) / n
    print(f"  per-voxel relative uncertainty: median {np.median(rel[dose > 0]):.1%}, "
          f"max {rel[dose > 0].max():.1%}")
    print(f"  uncertainty of slab mean (1 sigma): {sigma_mean / mean:.1%}")
else:
    sigma_mean = float("nan")
    print("  (no uncertainty file found)")

scaled_mean = mean * flatfield_scale_factor
print()
print(f"Flat-field-scaled mean: {scaled_mean:.3f} Gy  "
      f"(+/- {sigma_mean * flatfield_scale_factor:.3f})")
print(f"Measured air kerma at 129 mm: {measured_air_kerma_Gy} Gy")
print(f"Simulated / measured: {scaled_mean / measured_air_kerma_Gy:.3f}")
print()
dosimeter_scale_factor = measured_air_kerma_Gy / mean
print(f"Scale factor implied by the dosimeter: {dosimeter_scale_factor:.6e}")
print(f"Dosimeter factor / flat-field factor: {dosimeter_scale_factor / flatfield_scale_factor:.3f}")
