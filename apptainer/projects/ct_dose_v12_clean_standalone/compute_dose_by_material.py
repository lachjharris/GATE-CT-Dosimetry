import numpy as np
from pathlib import Path

mask_mhd = Path("Data/clean_labels_downsample4.mha")
dose_mhd = Path("output/CTDose-Dose-scaled-flatfield.mhd")

regions = {
    "sample_tissue_plus_bone": [2, 3],
    "tissue_as_water": [2],
    "bone_as_spinebone": [3],
}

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

    x_centres = ox + (np.arange(dim_x) + 0.5) * sx
    y_centres = oy + (np.arange(dim_y) + 0.5) * sy
    z_centres = oz + (np.arange(dim_z) + 0.5) * sz

    return arr, (x_centres, y_centres, z_centres)

def nearest_indices(source_coords, query_coords):
    idx = np.searchsorted(source_coords, query_coords)
    idx = np.clip(idx, 1, len(source_coords) - 1)

    left = source_coords[idx - 1]
    right = source_coords[idx]

    choose_left = np.abs(query_coords - left) <= np.abs(query_coords - right)
    out = np.where(choose_left, idx - 1, idx)

    return np.clip(out, 0, len(source_coords) - 1)

mask, (mx, my, mz) = read_mhd(mask_mhd, np.uint8)
dose, (dx, dy, dz) = read_mhd(dose_mhd, np.float32)

ix = nearest_indices(mx, dx)
iy = nearest_indices(my, dy)
iz = nearest_indices(mz, dz)

labels_on_dose_grid = mask[np.ix_(iz, iy, ix)]

print("Mask shape z,y,x:", mask.shape)
print("Dose shape z,y,x:", dose.shape)
print("Dose min/max/mean:", dose.min(), dose.max(), dose.mean())
print()

print("Labels on dose grid:")
vals, counts = np.unique(labels_on_dose_grid, return_counts=True)
for v, c in zip(vals, counts):
    print(f"  label {v}: {c}")
print()

print("Dose by sample/material region [scaled dose]")
print("region,n_voxels,n_nonzero,mean_all_Gy,mean_nonzero_Gy,p50_nonzero_Gy,p90_nonzero_Gy,p95_nonzero_Gy,p99_nonzero_Gy,max_Gy")

for region_name, labels in regions.items():
    region = np.isin(labels_on_dose_grid, labels)
    d = dose[region]
    d_nonzero = d[d > 0]

    if d_nonzero.size > 0:
        mean_nonzero = d_nonzero.mean()
        p50 = np.percentile(d_nonzero, 50)
        p90 = np.percentile(d_nonzero, 90)
        p95 = np.percentile(d_nonzero, 95)
        p99 = np.percentile(d_nonzero, 99)
        max_v = d_nonzero.max()
    else:
        mean_nonzero = p50 = p90 = p95 = p99 = max_v = 0.0

    print(
        f"{region_name},"
        f"{d.size},"
        f"{d_nonzero.size},"
        f"{d.mean():.8e},"
        f"{mean_nonzero:.8e},"
        f"{p50:.8e},"
        f"{p90:.8e},"
        f"{p95:.8e},"
        f"{p99:.8e},"
        f"{max_v:.8e}"
    )

print()
print("Same summary in microgray [µGy]")
print("region,mean_all_uGy,mean_nonzero_uGy,p50_nonzero_uGy,p90_nonzero_uGy,p95_nonzero_uGy,p99_nonzero_uGy,max_uGy")

for region_name, labels in regions.items():
    region = np.isin(labels_on_dose_grid, labels)
    d = dose[region]
    d_nonzero = d[d > 0]

    if d_nonzero.size > 0:
        mean_nonzero = d_nonzero.mean()
        p50 = np.percentile(d_nonzero, 50)
        p90 = np.percentile(d_nonzero, 90)
        p95 = np.percentile(d_nonzero, 95)
        p99 = np.percentile(d_nonzero, 99)
        max_v = d_nonzero.max()
    else:
        mean_nonzero = p50 = p90 = p95 = p99 = max_v = 0.0

    print(
        f"{region_name},"
        f"{d.mean()*1e6:.3f},"
        f"{mean_nonzero*1e6:.3f},"
        f"{p50*1e6:.3f},"
        f"{p90*1e6:.3f},"
        f"{p95*1e6:.3f},"
        f"{p99*1e6:.3f},"
        f"{max_v*1e6:.3f}"
    )
