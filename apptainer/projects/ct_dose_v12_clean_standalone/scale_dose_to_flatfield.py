import json
import numpy as np
from pathlib import Path

# Corrected full-detector photon-counting flat-field scaling.
#
# Flat-field mean is PER PIXEL, not total detector counts.
#
# Measured:
#   flat-field mean = 1153 counts / pixel / 0.148 s
#   detector size   = 1280 x 512 pixels
#   scan time       = 300 s
#
# Simulated v7:
#   activity = 8333.3 Bq
#   scan time = 300 s
#   approximate primaries = 2.5M
#
# Previous high-stat flat-field calibration:
#   old v7 scale factor = 4.389335344440683
#   This was based on treating 1126 as total counts, which was wrong.
#
# Corrected scale:
#   correction = (1153 / 1126) * (1280 * 512)
#   scale_factor = 4.389335344440683 * correction

flatfield_mean_counts_per_pixel = 1153.0
previous_flatfield_counts_value = 1126.0
detector_pixels_x = 1280
detector_pixels_y = 512
detector_pixels = detector_pixels_x * detector_pixels_y

old_v7_scale_factor = 1.0973338361101708
correction_factor = (flatfield_mean_counts_per_pixel / previous_flatfield_counts_value) * detector_pixels
scale_factor = old_v7_scale_factor * correction_factor

out = Path("output")
mhd_in = out / "CTDose-Dose.mhd"
raw_in = out / "CTDose-Dose.raw"

mhd_out = out / "CTDose-Dose-scaled-flatfield.mhd"
raw_out = out / "CTDose-Dose-scaled-flatfield.raw"
meta_out = out / "CTDose-Dose-scaled-flatfield.metadata.json"

header = {}
lines = mhd_in.read_text().splitlines()
for line in lines:
    if "=" in line:
        key, value = line.split("=", 1)
        header[key.strip()] = value.strip()

dim_x, dim_y, dim_z = map(int, header["DimSize"].split())

dose = np.fromfile(raw_in, dtype=np.float32).reshape((dim_z, dim_y, dim_x))
scaled = dose * scale_factor
scaled.astype(np.float32).tofile(raw_out)

new_lines = []
for line in lines:
    if line.startswith("ElementDataFile"):
        new_lines.append(f"ElementDataFile = {raw_out.name}")
    else:
        new_lines.append(line)

mhd_out.write_text("\n".join(new_lines) + "\n")

metadata = {
    "scale_name": "corrected_full_detector_flatfield",
    "scale_factor": scale_factor,
    "flatfield_mean_counts_per_pixel": flatfield_mean_counts_per_pixel,
    "flatfield_exposure_time_s": 0.148,
    "scan_time_s": 300.0,
    "detector_pixels_x": detector_pixels_x,
    "detector_pixels_y": detector_pixels_y,
    "detector_pixels_total": detector_pixels,
    "total_detected_photons_estimate": flatfield_mean_counts_per_pixel * detector_pixels * (300.0 / 0.148),
    "previous_wrong_assumption": "Earlier scaling treated the flat-field count as a total detector count. Corrected scaling treats it as a per-pixel mean over the full detector.",
    "old_v7_scale_factor": old_v7_scale_factor,
    "correction_factor": correction_factor,
    "input_mhd": str(mhd_in),
    "output_mhd": str(mhd_out),
    "output_raw": str(raw_out),
}

meta_out.write_text(json.dumps(metadata, indent=2) + "\n")

print("Input dose:")
print("  min:", dose.min())
print("  max:", dose.max())
print("  mean:", dose.mean())
print("  nonzero:", np.count_nonzero(dose), "/", dose.size)
print()
print("Corrected full-detector scaling:")
print("  flatfield mean counts/pixel:", flatfield_mean_counts_per_pixel)
print("  detector pixels:", detector_pixels)
print("  correction factor:", correction_factor)
print("  scale factor:", scale_factor)
print("  total detected photons estimate:", metadata["total_detected_photons_estimate"])
print()
print("Scaled dose:")
print("  min:", scaled.min())
print("  max:", scaled.max())
print("  mean:", scaled.mean())
print("  nonzero:", np.count_nonzero(scaled), "/", scaled.size)
print()
print("Wrote:")
print(" ", mhd_out)
print(" ", raw_out)
print(" ", meta_out)
