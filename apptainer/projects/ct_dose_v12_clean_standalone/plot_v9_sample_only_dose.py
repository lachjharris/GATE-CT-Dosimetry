import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

out = Path("output")
mask_mhd = Path("Data/clean_labels_downsample4.mha")
dose_mhd = Path("output/CTDose-Dose-scaled-flatfield.mhd")
meta_path = Path("output/CTDose-Dose-scaled-flatfield.metadata.json")

scale_label = "corrected full-detector flat-field scaling"
if meta_path.exists():
    meta = json.loads(meta_path.read_text())
    scale_factor_text = (
        f"scale={meta['scale_factor']:.4g}, "
        f"FF={meta['flatfield_mean_counts_per_pixel']:.0f} counts/pixel"
    )
else:
    scale_factor_text = "scale metadata missing"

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

    x_edges = ox + np.arange(dim_x + 1) * sx
    y_edges = oy + np.arange(dim_y + 1) * sy
    z_edges = oz + np.arange(dim_z + 1) * sz

    x_centres = ox + (np.arange(dim_x) + 0.5) * sx
    y_centres = oy + (np.arange(dim_y) + 0.5) * sy
    z_centres = oz + (np.arange(dim_z) + 0.5) * sz

    return arr, (x_edges, y_edges, z_edges), (x_centres, y_centres, z_centres)

def nearest_indices(source_coords, query_coords):
    idx = np.searchsorted(source_coords, query_coords)
    idx = np.clip(idx, 1, len(source_coords) - 1)

    left = source_coords[idx - 1]
    right = source_coords[idx]

    choose_left = np.abs(query_coords - left) <= np.abs(query_coords - right)
    out = np.where(choose_left, idx - 1, idx)

    return np.clip(out, 0, len(source_coords) - 1)

mask, mask_edges, mask_centres = read_mhd(mask_mhd, np.uint8)
dose, dose_edges, dose_centres = read_mhd(dose_mhd, np.float32)

dx, dy, dz = dose_edges
dcx, dcy, dcz = dose_centres

mx, my, mz = mask_edges
mcx, mcy, mcz = mask_centres

# Resample mask labels onto the dose grid.
ix = nearest_indices(mcx, dcx)
iy = nearest_indices(mcy, dcy)
iz = nearest_indices(mcz, dcz)
labels_on_dose_grid = mask[np.ix_(iz, iy, ix)]

sample_on_dose_grid = labels_on_dose_grid >= 2
tissue_on_dose_grid = labels_on_dose_grid == 2
bone_on_dose_grid = labels_on_dose_grid == 3

sample_dose = np.where(sample_on_dose_grid, dose, np.nan)
sample_nonzero = dose[sample_on_dose_grid & (dose > 0)]

if sample_nonzero.size == 0:
    display_vmax = np.nanmax(sample_dose)
else:
    display_vmax = np.percentile(sample_nonzero, 99)

display_vmin = 0.0

print("Global dose min/max/mean [Gy]:", dose.min(), dose.max(), dose.mean())
print("Sample-only nonzero count:", sample_nonzero.size)
print("Sample-only mean all [Gy]:", np.nanmean(sample_dose))
print("Sample-only P95 nonzero [Gy]:", np.percentile(sample_nonzero, 95))
print("Sample-only P99 nonzero [Gy]:", np.percentile(sample_nonzero, 99))
print("Display vmax clipped to sample P99 [Gy]:", display_vmax)

# central dose indices near physical 0
x0 = int(np.argmin(np.abs(dcx)))
y0 = int(np.argmin(np.abs(dcy)))
z0 = int(np.argmin(np.abs(dcz)))

def draw_sample_only(filename, img, label_img, x_edges, y_edges, xlabel, ylabel, title):
    fig, ax = plt.subplots(figsize=(7, 6))

    mesh = ax.pcolormesh(
        x_edges,
        y_edges,
        img,
        shading="auto",
        vmin=display_vmin,
        vmax=display_vmax,
    )
    fig.colorbar(mesh, ax=ax, label=f"Sample-only scaled dose [Gy], clipped at sample P99 = {display_vmax:.3g} Gy")

    # Dose-grid-aligned contours of tissue+bone and bone only.
    sample_region = label_img >= 2
    bone_region = label_img == 3

    # Contours use cell centres from the plotted dose grid.
    x_centres = 0.5 * (x_edges[:-1] + x_edges[1:])
    y_centres = 0.5 * (y_edges[:-1] + y_edges[1:])
    X, Y = np.meshgrid(x_centres, y_centres)

    if sample_region.max():
        ax.contour(X, Y, sample_region.astype(np.uint8), levels=[0.5], colors="cyan", linewidths=0.8)

    if bone_region.max():
        ax.contour(X, Y, bone_region.astype(np.uint8), levels=[0.5], colors="yellow", linewidths=1.1)

    ax.set_aspect("equal")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out / filename, dpi=200)
    plt.close(fig)

title_suffix = (
    f"{scale_label}; {scale_factor_text}\n"
    f"outside labels 2+3 masked; colour clipped to sample P99 = {display_vmax:.3g} Gy"
)

# Axial x-y
draw_sample_only(
    "V9_sample_only_dose_axial_xy.png",
    sample_dose[z0, :, :],
    labels_on_dose_grid[z0, :, :],
    dx,
    dy,
    "x [mm]",
    "y [mm]",
    f"V9 sample-only scaled dose, axial x-y at z≈{dcz[z0]:.2f} mm\n{title_suffix}",
)

# Coronal x-z
draw_sample_only(
    "V9_sample_only_dose_coronal_xz.png",
    sample_dose[:, y0, :],
    labels_on_dose_grid[:, y0, :],
    dx,
    dz,
    "x [mm]",
    "z [mm]",
    f"V9 sample-only scaled dose, coronal x-z at y≈{dcy[y0]:.2f} mm\n{title_suffix}",
)

# Sagittal y-z
draw_sample_only(
    "V9_sample_only_dose_sagittal_yz.png",
    sample_dose[:, :, x0],
    labels_on_dose_grid[:, :, x0],
    dy,
    dz,
    "y [mm]",
    "z [mm]",
    f"V9 sample-only scaled dose, sagittal y-z at x≈{dcx[x0]:.2f} mm\n{title_suffix}",
)

print("Saved sample-only dose plots to:", out)
