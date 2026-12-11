import numpy as np
from pathlib import Path

mask_mhd = Path("Data/clean_labels_downsample4.mha")
dose_mhd = Path("output/CTDose-Dose-scaled-flatfield.mhd")

def read_mhd(path, dtype):
    header = {}
    for line in path.read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            header[k.strip()] = v.strip()

    dim_x, dim_y, dim_z = map(int, header["DimSize"].split())
    sx, sy, sz = map(float, header["ElementSpacing"].split())
    ox, oy, oz = map(float, header["Offset"].split())
    raw = path.parent / header["ElementDataFile"]

    arr = np.fromfile(raw, dtype=dtype).reshape((dim_z, dim_y, dim_x))

    x = ox + (np.arange(dim_x) + 0.5) * sx
    y = oy + (np.arange(dim_y) + 0.5) * sy
    z = oz + (np.arange(dim_z) + 0.5) * sz

    return arr, (x, y, z)

def nearest_indices(source_coords, query_coords):
    idx = np.searchsorted(source_coords, query_coords)
    idx = np.clip(idx, 1, len(source_coords) - 1)
    left = source_coords[idx - 1]
    right = source_coords[idx]
    choose_left = np.abs(query_coords - left) <= np.abs(query_coords - right)
    return np.where(choose_left, idx - 1, idx)

mask, (mx, my, mz) = read_mhd(mask_mhd, np.uint8)
dose, (dx, dy, dz) = read_mhd(dose_mhd, np.float32)

ix = nearest_indices(mx, dx)
iy = nearest_indices(my, dy)
iz = nearest_indices(mz, dz)

labels = mask[np.ix_(iz, iy, ix)]
sample = labels >= 2

# z axis: source is at negative z, detector at positive z.
# Entrance side is the negative-z side of the dose grid.
Z = dz[:, None, None]
entrance_half = Z < 0
exit_half = Z >= 0

def summarise(name, region):
    d = dose[region]
    d_nonzero = d[d > 0]
    print()
    print(name)
    print("  voxels:", d.size)
    print("  nonzero:", d_nonzero.size)
    print("  mean all [Gy]:", d.mean() if d.size else 0)
    if d_nonzero.size:
        print("  mean nonzero [Gy]:", d_nonzero.mean())
        print("  p50 nonzero [Gy]:", np.percentile(d_nonzero, 50))
        print("  p90 nonzero [Gy]:", np.percentile(d_nonzero, 90))
        print("  p95 nonzero [Gy]:", np.percentile(d_nonzero, 95))
        print("  p99 nonzero [Gy]:", np.percentile(d_nonzero, 99))
        print("  max [Gy]:", d_nonzero.max())

sample_dose = dose[sample]
sample_max = sample_dose.max()
threshold_1pct = 0.01 * sample_max
threshold_5pct = 0.05 * sample_max

print("Sample max [Gy]:", sample_max)
print("1% sample max threshold [Gy]:", threshold_1pct)
print("5% sample max threshold [Gy]:", threshold_5pct)

summarise("Sample labels 2+3, all", sample)
summarise("Sample labels 2+3, dose > 0", sample & (dose > 0))
summarise("Sample labels 2+3, dose > 1% sample max", sample & (dose > threshold_1pct))
summarise("Sample labels 2+3, dose > 5% sample max", sample & (dose > threshold_5pct))

summarise("Entrance half of sample, z < 0", sample & entrance_half)
summarise("Exit half of sample, z >= 0", sample & exit_half)

# Thin entrance slab: most negative-z 20% of sample-labelled z positions on dose grid.
sample_z_indices = np.where(sample.any(axis=(1, 2)))[0]
z_cut_index = sample_z_indices[:max(1, int(0.2 * len(sample_z_indices)))]
entrance_slab = np.zeros_like(sample, dtype=bool)
entrance_slab[z_cut_index, :, :] = True

summarise("Entrance-side 20% z-slab of sample", sample & entrance_slab)
