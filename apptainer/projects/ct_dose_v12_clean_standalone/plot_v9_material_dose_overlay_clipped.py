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
    scale_factor_text = f"scale={meta['scale_factor']:.4g}, FF={meta['flatfield_mean_counts_per_pixel']:.0f} counts/pixel"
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

# Map segmentation labels onto the dose grid so colour limits can be based on sample voxels only.
ix = nearest_indices(mcx, dcx)
iy = nearest_indices(mcy, dcy)
iz = nearest_indices(mcz, dcz)
labels_on_dose_grid = mask[np.ix_(iz, iy, ix)]
sample_on_dose_grid = labels_on_dose_grid >= 2

sample_dose_nonzero = dose[sample_on_dose_grid & (dose > 0)]

if sample_dose_nonzero.size == 0:
    display_vmax = np.percentile(dose[dose > 0], 99)
else:
    display_vmax = np.percentile(sample_dose_nonzero, 99)

display_vmin = 0.0

print("Dose global min/max/mean [Gy]:", dose.min(), dose.max(), dose.mean())
print("Sample nonzero P99 used for colour vmax [Gy]:", display_vmax)
print("Dose values above display vmax are clipped in the PNG only.")

# central dose indices near physical 0
dx0 = int(np.argmin(np.abs(dcx)))
dy0 = int(np.argmin(np.abs(dcy)))
dz0 = int(np.argmin(np.abs(dcz)))

# central mask indices near physical 0
mx0 = int(np.argmin(np.abs(mcx)))
my0 = int(np.argmin(np.abs(mcy)))
mz0 = int(np.argmin(np.abs(mcz)))

def draw_overlay(filename, dose_img, dose_x_edges, dose_y_edges,
                 mask_img, mask_x_centres, mask_y_centres,
                 xlabel, ylabel, title):

    fig, ax = plt.subplots(figsize=(7, 6))

    mesh = ax.pcolormesh(
        dose_x_edges,
        dose_y_edges,
        dose_img,
        shading="auto",
        vmin=display_vmin,
        vmax=display_vmax,
    )
    fig.colorbar(mesh, ax=ax, label=f"Scaled dose [Gy], clipped at sample P99 = {display_vmax:.3g} Gy")

    X, Y = np.meshgrid(mask_x_centres, mask_y_centres)

    tissue = (mask_img >= 2).astype(np.uint8)
    bone = (mask_img >= 3).astype(np.uint8)

    tissue_fill = np.ma.masked_where(tissue == 0, tissue)
    bone_fill = np.ma.masked_where(bone == 0, bone)

    if tissue.max() > 0:
        ax.imshow(
            tissue_fill,
            origin="lower",
            extent=[mask_x_centres[0], mask_x_centres[-1], mask_y_centres[0], mask_y_centres[-1]],
            interpolation="nearest",
            alpha=0.12,
            cmap="Blues",
            aspect="equal",
        )
        ax.contour(X, Y, tissue, levels=[0.5], colors="cyan", linewidths=0.7, alpha=0.9)

    if bone.max() > 0:
        ax.imshow(
            bone_fill,
            origin="lower",
            extent=[mask_x_centres[0], mask_x_centres[-1], mask_y_centres[0], mask_y_centres[-1]],
            interpolation="nearest",
            alpha=0.30,
            cmap="autumn",
            aspect="equal",
        )
        ax.contour(X, Y, bone, levels=[0.5], colors="yellow", linewidths=1.0, alpha=0.95)

    ax.set_aspect("equal")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out / filename, dpi=200)
    plt.close(fig)

title_suffix = f"{scale_label}; {scale_factor_text}\ncolour clipped to sample nonzero P99 = {display_vmax:.3g} Gy"

draw_overlay(
    "V9_material_dose_overlay_axial_xy_sampleP99clip.png",
    dose[dz0, :, :],
    dx, dy,
    mask[mz0, :, :],
    mcx, mcy,
    "x [mm]",
    "y [mm]",
    f"V9 material contours over scaled dose, axial x-y at z≈{dcz[dz0]:.2f} mm\n{title_suffix}",
)

draw_overlay(
    "V9_material_dose_overlay_coronal_xz_sampleP99clip.png",
    dose[:, dy0, :],
    dx, dz,
    mask[:, my0, :],
    mcx, mcz,
    "x [mm]",
    "z [mm]",
    f"V9 material contours over scaled dose, coronal x-z at y≈{dcy[dy0]:.2f} mm\n{title_suffix}",
)

draw_overlay(
    "V9_material_dose_overlay_sagittal_yz_sampleP99clip.png",
    dose[:, :, dx0],
    dy, dz,
    mask[:, :, mx0],
    mcy, mcz,
    "y [mm]",
    "z [mm]",
    f"V9 material contours over scaled dose, sagittal y-z at x≈{dcx[dx0]:.2f} mm\n{title_suffix}",
)

print("Saved clipped V9 material-dose overlays to:", out)
