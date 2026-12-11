# Current GATE CBCT dose workflow

Current project folder:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_v12_air_dose_10mm_slab

This folder is currently the most useful working folder because it contains:

- the high-statistics v9 sample dose model
- corrected full-detector flat-field dose scaling
- clean 3-label voxel phantom
- corrected rotation axis
- front-of-sample air-dosimeter slab for air kerma validation

## What this model represents

This simulation models the M = 2.5 CBCT scan geometry using GATE.

Main features:

- Ag unfiltered 50 kVp spectrum
- Source at z = -155 mm
- Detector at z = +232 mm
- Sample approximately centred around z = 0 mm
- Source-to-object distance approximately 155 mm
- Object-to-detector distance approximately 232 mm
- Detector size approximately 71.1 × 28.2 mm
- Cone angle maxtheta = 5.7 deg
- 5-minute scan
- 300 projection frames
- rotation speed = 1.2 deg/s
- rotation axis = 0 1 0
- clean 3-label voxel phantom
- corrected full-detector flat-field scaling

## Current segmentation/material model

The clean segmentation is stored as:

    Data/clean_labels_downsample4.mha
    Data/clean_labels_downsample4.raw

Original segmentation labels:

- 1 = air
- 2 = tissue
- 3 = bone

GATE material mapping:

    Data/label_to_material_clean.txt

Current mapping:

- label 1 -> Air
- label 2 -> Water
- label 3 -> SpineBone

The segmentation was downsampled by 4 using nearest-neighbour sampling to avoid label mixing or artificial bone expansion.

Downsampled voxel size:

    0.088 × 0.088 × 0.088 mm

Downsampled image size:

    323 × 323 × 129 in x,y,z order

## Current air dosimeter model

The air dosimeter slab is defined in:

    dosimeter.mac

Current slab:

- size = 10 × 10 × 1 mm
- centre = x 0, y 0, z -6.75 mm
- material = Air

This is intended to approximate a front-of-sample air kerma measurement on the source side.

DoseActor for the air slab is in:

    dose.mac

Current air dose grid:

- size = 10 × 10 × 1 mm
- resolution = 10 × 10 × 1
- voxel size = 1 × 1 × 1 mm

This coarse grid is deliberate. It gives more stable air-dose statistics than over-resolving the air into many tiny voxels.

## Important files

### Main GATE / SLURM files

- `run_ct_dose.slurm`
  - SLURM job script. Contains project path, walltime, memory.
  - Run with `sbatch run_ct_dose.slurm`.

- `benchmarkCT.mac`
  - Main GATE macro.
  - Executes scanner, phantom, dosimeter, dose actor, physics, digitizer, output, source, acquisition.

- `CTScanner.mac`
  - Scanner/detector geometry.

- `source.mac`
  - X-ray source definition.
  - Contains activity, spectrum, cone angle.
  - Current activity for high-statistics run: 33333.3 Bq.
  - Current maxtheta: 5.7 deg.

- `acquisition.mac`
  - Acquisition timing.
  - Current TimeStop = 300 s and TimeSlice = 1 s.

- `phantom.mac`
  - Voxel phantom definition.
  - Uses clean labelled segmentation.

- `dosimeter.mac`
  - Front-of-sample air dosimeter slab.

- `dose.mac`
  - DoseActor definitions.
  - Contains sample dose actor and AirDosimeterDose actor.

- `physics.mac`
  - Physics list/settings.

- `digitizer.mac`
  - Detector digitizer settings.

- `output.mac`
  - ROOT and projection output settings.

- `GateMaterials.db`
  - Material database.

### Main post-processing files

- `compute_dose_stats.py`
  - Reads unscaled sample DoseActor output and prints basic stats.

- `scale_dose_to_flatfield.py`
  - Applies corrected full-detector flat-field scaling.
  - Writes:
    - `output/CTDose-Dose-scaled-flatfield.mhd`
    - `output/CTDose-Dose-scaled-flatfield.raw`
    - `output/CTDose-Dose-scaled-flatfield.metadata.json`

- `compute_dose_percentiles.py`
  - Prints scaled whole-grid dose percentiles.

- `compute_dose_by_material.py`
  - Resamples labels onto the dose grid and prints dose by:
    - sample = tissue + bone
    - tissue
    - bone

- `compute_air_dosimeter_dose.py`
  - Reads `output/AirDosimeterDose-Dose.mhd`.
  - Applies the corrected v9/v12 scale factor.
  - Prints mean/median/percentiles for the front-of-sample air slab.

- `plot_v9_material_dose_overlay_clipped.py`
  - Best current dose visualisation.
  - Shows full dose map with material overlay.
  - Clips colour scale at sample nonzero P99 so air/background hot voxels do not dominate the colourbar.

- `plot_v9_sample_only_dose.py`
  - Diagnostic visualisation.
  - Masks out air/background and shows only dose in labels 2 and 3.

### Main output files

In `output/`:

- `CTDose-Dose.mhd`
- `CTDose-Dose.raw`

Unscaled sample dose actor output.

- `CTDose-Dose-scaled-flatfield.mhd`
- `CTDose-Dose-scaled-flatfield.raw`
- `CTDose-Dose-scaled-flatfield.metadata.json`

Corrected scaled sample dose.

- `AirDosimeterDose-Dose.mhd`
- `AirDosimeterDose-Dose.raw`

Unscaled air dosimeter dose actor output.

- `benchmarkCT_*.dat`

Simulated detector projection outputs.

- `V9_material_dose_overlay_*sampleP99clip.png`

Best current visualisation plots.

- `V9_sample_only_dose_*.png`

Sample-only diagnostic plots.

## Corrected flat-field scaling

Earlier, the flat-field count was accidentally treated as a total detector count. This was wrong.

Correct interpretation:

- flat-field mean = 1153 counts per pixel
- detector size = 1280 × 512 pixels
- detector pixels = 655360
- flat-field exposure time = 0.148 s
- scan time = 300 s

Total detected photon count estimate:

    1153 × 655360 × (300 / 0.148)
    ≈ 1.5317e12 detected counts

For the v9/v12 high-stat run, the corrected scale factor is:

    736392.9434872426

This is written in:

    scale_dose_to_flatfield.py

and also stored in:

    output/CTDose-Dose-scaled-flatfield.metadata.json

Current scaled dose values are in Gy.

## Current best sample dose values

From the v9/v12 high-stat corrected scaling:

Sample = tissue + bone:

- mean over all sample-labelled voxels: approximately 0.928 Gy
- mean over nonzero sample voxels: approximately 1.06 Gy
- nonzero P95: approximately 1.94 Gy
- nonzero P99: approximately 2.66 Gy
- max: high and not preferred as a reporting metric

Tissue:

- mean over all tissue-labelled voxels: approximately 0.912 Gy

Bone:

- mean over all bone-labelled voxels: approximately 1.94 Gy

The bone mean being higher than the tissue mean is physically reasonable.

## Current air-dose validation result

The air dosimeter measurement was not directly measured at M = 2.5 / SOD = 155 mm.

Known measurement:

- M = 3
- SOD = 129 mm
- measured air kerma = 3.465 Gy

The value 2.4 Gy for SOD = 155 mm was calculated by inverse-square scaling:

    3.465 × (129 / 155)^2 ≈ 2.4 Gy

However, previous experiments suggest inverse-square scaling may overestimate dose at larger SOD in this setup. Therefore the true M = 2.5 / SOD = 155 mm air kerma may be lower than 2.4 Gy.

Current v12 simulated air slab result:

- air slab = 10 × 10 × 1 mm at z = -6.75 mm
- scaled mean = approximately 1.41 Gy
- median = approximately 1.39 Gy
- P90 = approximately 2.46 Gy
- P95 = approximately 2.64 Gy

This means the simulation mean is lower than the inverse-square estimated 2.4 Gy, but the upper-percentile simulated air slab dose is close to 2.4 Gy.

Interpretation:

- The simulation is likely in the right broad range.
- The 2.4 Gy value is an estimate, not a direct measurement at this geometry.
- A future direct air kerma measurement at M = 2.5 / SOD = 155 mm would be the cleanest validation.

## Normal run workflow

To rerun the current model:

    sbatch run_ct_dose.slurm

After it finishes:

    python3 compute_dose_stats.py
    python3 scale_dose_to_flatfield.py
    python3 compute_dose_percentiles.py
    python3 compute_dose_by_material.py
    python3 compute_air_dosimeter_dose.py
    python3 plot_v9_material_dose_overlay_clipped.py
    python3 plot_v9_sample_only_dose.py

## Current visualisation recommendation

Use:

    plot_v9_material_dose_overlay_clipped.py

This keeps air/background visible but clips the colourbar at the sample nonzero P99.

This is preferred because:

- global max often occurs outside or near the sample in air/background
- global max dominates the colourbar
- clipping at sample P99 makes tissue/bone dose structure visible
- air/background context is still visible
- actual dose data is not modified, only the display scale is clipped

The sample-only plot is useful for diagnostics but less preferred for presentation because it removes the air/background context.

## Files that are mostly backups/history

These are useful for audit/history but usually do not need editing:

- `*_before_*.mac`
- `*_before_*.py`
- `convert_mask_to_mha*.py`
- `make_downsampled_mask*.py`
- `downsample_mask*.slurm`
- `plot_v5_*.py`
- `plot_v6_*.py`

They show how the project evolved but are not the main current workflow.

## Best next steps

1. Directly measure air kerma at M = 2.5 / SOD = 155 mm if possible.
2. Compare that direct measurement to `compute_air_dosimeter_dose.py`.
3. If needed, test air slab z-position sensitivity.
4. Keep sample-dose reporting based on sample/tissue/bone statistics, not global max.
5. Continue using corrected full-detector flat-field scaling unless a direct dose calibration is deliberately chosen.

## Full version history

### v1: `ct_dose_v1_water_cylinder`

Purpose:

- First stable water-cylinder dose checkpoint.

Main features:

- Simple water-cylinder sample.
- DoseActor attached to the sample.
- ROOT output enabled for diagnostic detector counts.
- High-stat sample and flat-field pair used to establish first flat-field scaling workflow.

Important result:

- Confirmed GATE DoseActor output could be generated and scaled.
- Confirmed ROOT output did not change DoseActor results.
- Established that scaled and unscaled dose maps have the same spatial pattern because scaling multiplies every voxel by a constant.

### v2: `ct_dose_v2_voxel_phantom`

Purpose:

- First voxel phantom test using a rough binary mask.

Main changes from v1:

- Replaced water cylinder with a voxel phantom from `Binary_test.tif`.
- Downsampled the 3D TIFF stack.
- Converted mask to MHA/raw.
- Used binary material mapping:
  - 0 = Air
  - 1 = Water

Important result:

- Proved the pipeline:
  - TIFF mask → downsample → MHA → GATE voxel phantom → DoseActor → scaled dose
- The rough binary mask was visibly poor and touched image boundaries, so it was treated as a pipeline test rather than final dosimetry.

### v3: `ct_dose_v3_voxel_rotating_5min`

Purpose:

- First 5-minute rotating voxel phantom scan.

Main changes from v2:

- Added phantom rotation.
- Modelled 300 s scan with 1 s time slices.
- Used 300 projection frames.
- Source activity adjusted to keep total simulated primaries manageable.
- Initially used rotation axis `0 0 1`.

Important result:

- Produced a full 300-frame rotating scan.
- Rotation around `0 0 1` did not strongly change the dose pattern because this was approximately rotation around the beam direction.

### v4: `ct_dose_v4_voxel_rotating_ds4`

Purpose:

- Higher-resolution downsampled rough binary mask test.

Main changes from v3:

- Used downsample factor 4 instead of downsample factor 8.
- Larger voxel phantom:
  - `Binary_test_downsample4.mha`
  - spacing 0.088 mm
  - dimensions 323 × 323 × 129
- Dose grid increased to 120 × 120 × 56.

Important result:

- Higher spatial detail in phantom and dose plots.
- Still based on rough binary segmentation, so not treated as final.
- Detector event counts were low but comparable between v3 and v4.

### v5: `ct_dose_v5_clean_mask`

Purpose:

- First clean 3-label segmentation model.

Main changes from v4:

- Replaced rough binary mask with clean segmentation exported as individual TIFF slices.
- Labels:
  - 1 = air
  - 2 = tissue
  - 3 = bone
- Stacked 517 TIFF slices into a 3D labelled volume.
- Downsampled by 4 using nearest-neighbour sampling.
- Converted to:
  - `Data/clean_labels_downsample4.mha`
  - `Data/clean_labels_downsample4.raw`
- Material mapping:
  - 1 → Air
  - 2 → Water
  - 3 → SpineBone

Important result:

- First clean 3-material voxel phantom.
- Much better segmentation basis for sample dose.
- Mask-dose overlay check showed geometry/spacing/orientation were reasonable.

### v6: `ct_dose_v6_clean_mask_rotY`

Purpose:

- Corrected sample rotation axis.

Main changes from v5:

- Changed voxel phantom rotation axis from:
  - `0 0 1`
- to:
  - `0 1 0`
- Reason:
  - In the real projections, scrolling through frames showed the object rotating horizontally.
  - This suggests the physical rotation axis is vertical in the detector image.
  - In the current GATE coordinate system, detector vertical was interpreted as `y`.

Important result:

- Dose statistics were very similar to v5, showing stability against the rotation-axis correction.
- Visual overlays looked good.
- v6 became the best clean model at that stage.

### v7: `ct_dose_v7_clean_mask_rotY_5xstats`

Purpose:

- Increased Monte Carlo statistics.

Main changes from v6:

- Increased source activity from 1666.7 Bq to 8333.3 Bq.
- This gave approximately 5× more simulated primaries:
  - v6 ≈ 0.5M primaries
  - v7 ≈ 2.5M primaries
- Initially scaled using the same flat-field logic, then corrected later once the flat-field count interpretation was clarified.

Important result before full-detector correction:

- Sample mean was stable relative to v6.
- High-dose tail and max became less noisy.
- Confirmed mean sample dose was robust to statistics.

Important correction discovered later:

- The flat-field count was a per-pixel mean, not a total detector count.
- Corrected full-detector scaling moved the results from the µGy range into the Gy range.

### v8: `ct_dose_v8_air_dosimeter_validation`

Purpose:

- First air-dosimeter validation test.

Main changes from v7:

- Added `dosimeter.mac`.
- Added small air scoring volume in front of the sample on the source side.
- Initial air volume:
  - 5 × 5 × 0.5 mm
  - centre z ≈ -6.25 mm
- Added `AirDosimeterDose` actor.

Important result:

- Air dosimeter DoseActor worked.
- But the scoring volume was too small / sparse:
  - only 8 / 100 voxels nonzero
- Not considered a reliable air-dose validation result.

### v9: `ct_dose_v9_clean_mask_rotY_20xstats`

Purpose:

- Current best high-statistics sample-dose model.

Main changes from v7:

- Increased statistics by another 4× relative to v7:
  - activity = 33333.3 Bq
  - scan time = 300 s
  - approximately 10M primaries
- Corrected full-detector flat-field scaling:
  - flat-field mean = 1153 counts/pixel
  - detector size = 1280 × 512
  - exposure time = 0.148 s
  - scan time = 300 s
  - corrected scale factor = 736392.9434872426

Important result:

- Best sample-dose model.
- Sample = tissue + bone:
  - mean over all sample-labelled voxels ≈ 0.928 Gy
  - mean over nonzero sample voxels ≈ 1.06 Gy
  - nonzero P95 ≈ 1.94 Gy
  - nonzero P99 ≈ 2.66 Gy
- Tissue mean ≈ 0.912 Gy.
- Bone mean ≈ 1.94 Gy.
- High-dose tail improved relative to v7.
- P99-clipped material overlay became the preferred visualisation.

### v10: `ct_dose_v10_air_dose_validation`

Purpose:

- Robust air-dose validation slab.

Main changes from v9:

- Added front-of-sample air slab on the source side.
- Air slab:
  - 20 × 20 × 1 mm
  - centre z = -6.75 mm
- Air DoseActor:
  - resolution 80 × 80 × 2

Important result:

- Scaled air slab mean ≈ 1.60 Gy.
- But voxel-level scoring was still sparse:
  - 3308 / 12800 voxels nonzero
- Useful but not the cleanest air-dose result.

### v11: `ct_dose_v11_air_dose_coarse_grid`

Purpose:

- Test whether air-dose result depended on over-resolved air scoring grid.

Main changes from v10:

- Same physical air slab:
  - 20 × 20 × 1 mm
  - centre z = -6.75 mm
- Changed air DoseActor resolution from:
  - 80 × 80 × 2
- to:
  - 20 × 20 × 1
- This gave 1 × 1 × 1 mm air dose voxels.

Important result:

- Air slab mean remained identical:
  - ≈ 1.60 Gy
- Nonzero fraction greatly improved:
  - 398 / 400 voxels nonzero
- Confirmed the air slab mean was not an artefact of the fine grid.

### v12: `ct_dose_v12_air_dose_10mm_slab`

Purpose:

- Current best air-dose validation folder.

Main changes from v11:

- Reduced air slab size from:
  - 20 × 20 × 1 mm
- to:
  - 10 × 10 × 1 mm
- Kept centre at:
  - z = -6.75 mm
- Changed air DoseActor resolution to:
  - 10 × 10 × 1

Reason:

- Keep the slab well inside the cone / central beam.
- Better approximate a centred dosimeter measurement.
- Avoid averaging over beam-edge regions.

Important result:

- Air slab:
  - mean ≈ 1.41 Gy
  - median ≈ 1.39 Gy
  - P90 ≈ 2.46 Gy
  - P95 ≈ 2.64 Gy
- Nonzero:
  - 99 / 100 voxels
- This is the current best front-of-sample air-dose / air-kerma-proxy result.

### Summary of which version to use

- Use v9 for clean sample-dose analysis.
- Use v12 for air-dose / dosimeter validation.
- Use v12 as an all-in-one folder if both sample dose and air-dose validation are needed.
- For future sample physics/material/dose-grid changes, copy from v9.
- For future air-dose validation changes, copy from v12.
