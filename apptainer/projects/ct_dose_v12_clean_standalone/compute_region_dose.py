"""Mean absorbed dose per region from the Edep image:
    D_region = sum(Edep in region) / mass(region)

The CTDose grid matches the phantom image 1:1 (323 x 323 x 129, 0.088 mm),
so every dose voxel holds exactly one label/material.

Absolute scale: calibrated to the measured air kerma (3.465 Gy at 129 mm
from the source), using the air-slab dose from the SAME run, so the
calibration always matches the physics/geometry that produced the Edep.

Usage: python3 compute_region_dose.py [output_dir]   (default: output)
"""
import re
import sys
import numpy as np
from pathlib import Path

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output")

measured_air_kerma_Gy = 3.465               # dose rate x 300 s, 129 mm from source
flatfield_scale_factor = 736392.9434872426  # cross-check only (1 mm Si detector model)

MEV_TO_J = 1.602176634e-13

regions = {
    "sample (tissue + bone)": [2, 3],
    "tissue (as Water)": [2],
    "bone (as SpineBone)": [3],
}


def read_mhd(path, dtype):
    header = {}
    for line in Path(path).read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            header[k.strip()] = v.strip()
    nx, ny, nz = map(int, header["DimSize"].split())
    spacing = tuple(map(float, header["ElementSpacing"].split()))
    offset = tuple(map(float, header["Offset"].split()))
    raw = Path(path).parent / header["ElementDataFile"]
    arr = np.fromfile(raw, dtype=dtype).reshape((nz, ny, nx))
    return arr, spacing, offset


def material_densities_g_cm3(db_path):
    dens = {}
    for line in Path(db_path).read_text().splitlines():
        m = re.match(r"^(\w+):\s*d=\s*([\d.eE+-]+)\s*(mg|g)/cm3", line)
        if m:
            d = float(m.group(2))
            dens[m.group(1)] = d / 1000.0 if m.group(3) == "mg" else d
    return dens


labels, l_sp, l_off = read_mhd("Data/clean_labels_downsample4.mha", np.uint8)
edep, e_sp, e_off = read_mhd(out / "CTDose-Edep.mhd", np.float32)
dose, _, _ = read_mhd(out / "CTDose-Dose.mhd", np.float32)

# Dosimeter calibration from this run's air slab
air, _, _ = read_mhd(out / "AirDosimeterDose-Dose.mhd", np.float32)
air_mean_sim = air.astype(np.float64).mean()
dosimeter_scale_factor = measured_air_kerma_Gy / air_mean_sim
print(f"Output: {out}")
print(f"Air slab (sim, unscaled): {air_mean_sim:.6e} Gy -> dosimeter scale factor "
      f"{dosimeter_scale_factor:.6e} (flat-field: {flatfield_scale_factor:.6e})")

# Grid check: shapes, spacing and offsets must match.
assert labels.shape == edep.shape, f"shape mismatch {labels.shape} vs {edep.shape}"
assert np.allclose(l_sp, e_sp, atol=1e-6), f"spacing mismatch {l_sp} vs {e_sp}"
assert np.allclose(l_off, e_off, atol=1e-4), f"offset mismatch {l_off} vs {e_off}"
print("Grid check OK: labels and Edep are aligned voxel-for-voxel", labels.shape)

# Label -> material -> density
dens = material_densities_g_cm3("GateMaterials.db")
label_material = {}
for line in Path("Data/label_to_material_clean.txt").read_text().splitlines():
    parts = line.split()
    if len(parts) == 3:
        lo, hi, mat = float(parts[0]), float(parts[1]), parts[2]
        for lab in range(int(np.ceil(lo)), int(np.floor(hi)) + 1):
            if lo <= lab < hi:
                label_material[lab] = mat

voxel_volume_cm3 = np.prod(l_sp) * 1e-3  # mm^3 -> cm^3
print("Label materials:", {k: (v, dens[v]) for k, v in label_material.items()})
print()

hdr = (f"{'region':24s} {'voxels':>10s} {'mass [mg]':>10s} {'E_imp [mJ]':>11s} "
       f"{'D_sim [Gy]':>12s} {'D [Gy] dosim.':>14s} {'D [Gy] flatf.':>14s} {'check':>7s}")
print(hdr)
print("-" * len(hdr))
for name, labs in regions.items():
    mask = np.isin(labels, labs)
    mass_kg = sum(np.count_nonzero(labels == lab) * voxel_volume_cm3 * dens[label_material[lab]]
                  for lab in labs) * 1e-3
    edep_J = edep[mask].astype(np.float64).sum() * MEV_TO_J
    d_sim = edep_J / mass_kg
    # Cross-check against GATE's own dose image (mass-weighted mean over the region)
    vox_mass = np.zeros(labels.shape)
    for lab in labs:
        vox_mass[labels == lab] = voxel_volume_cm3 * dens[label_material[lab]] * 1e-3
    d_check = (dose[mask] * vox_mass[mask]).sum() / vox_mass[mask].sum()
    print(f"{name:24s} {mask.sum():10d} {mass_kg*1e6:10.2f} "
          f"{edep_J*dosimeter_scale_factor*1e3:11.4f} {d_sim:12.4e} "
          f"{d_sim*dosimeter_scale_factor:14.3f} {d_sim*flatfield_scale_factor:14.3f} "
          f"{d_check/d_sim:7.4f}")

print()
print("E_imp = energy imparted during the real scan (dosimeter calibration).")
print("check = GATE dose-image mean / Edep-based dose; should be 1.0000.")
