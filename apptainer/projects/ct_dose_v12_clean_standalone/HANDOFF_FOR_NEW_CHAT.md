# Handoff for new ChatGPT conversation: GATE CBCT dose simulation

This file summarises the current project state, modelling choices, file structure, workflow, and conversation style so a new ChatGPT conversation can continue helping without needing the full previous chat.

## User/context

The user is Lachlan Harris, working on GATE/Geant4 CBCT dosimetry simulations on Monash M3.

General style of working:

- The user runs commands on M3 and pastes terminal output.
- The assistant should give concrete shell commands and small Python scripts.
- Prefer step-by-step checkpoints.
- Avoid huge conceptual leaps.
- Preserve working versions by copying folders rather than editing the current best folder destructively.
- Explain concepts simply but accurately.
- The user appreciates concise explanations but often wants enough detail to understand why a step is done.
- The user does not want AI-generated images unless explicitly requested.
- For plotting, provide Python scripts that generate PNGs from simulation data, not generative images.

## Current project folder

Current working folder:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_v12_air_dose_10mm_slab

This folder descends from earlier versions:

- v1 water cylinder
- v2 rough voxel phantom
- v3 rotating voxel phantom
- v4 ds4 voxel phantom
- v5 clean 3-label mask
- v6 corrected rotation axis
- v7 5× statistics
- v9 20× statistics
- v10/v11/v12 air-dose validation variants

The most useful current folders are:

- `ct_dose_v9_clean_mask_rotY_20xstats`
  - current best high-stat sample dose model
  - no air dosimeter changes

- `ct_dose_v12_air_dose_10mm_slab`
  - v9-style sample model plus a 10 × 10 × 1 mm air dosimeter slab upstream of sample
  - current best air-dose validation folder

## Current GATE model

The model represents an M = 2.5 CBCT scan.

Geometry:

- Source at z = -155 mm
- Detector at z = +232 mm
- Sample approximately centred at z = 0 mm
- Source-to-object distance approximately 155 mm
- Object-to-detector distance approximately 232 mm
- Detector size approximately 71.1 × 28.2 mm
- Cone source maxtheta = 5.7 deg
- Sample rotation axis = 0 1 0
- Rotation speed = 1.2 deg/s
- Scan duration = 300 s
- TimeSlice = 1 s
- 300 projection frames

Source:

- Ag unfiltered 50 kVp spectrum
- Spectrum file: `Ag_unfiltered_50kVp_spectrum.csv`
- Source activity in v9/v12 high-stat runs: 33333.3 Bq
- This gives approximately 10 million simulated primaries over 300 s

Detector/digitizer:

- coarse detector model
- projection output files: `output/benchmarkCT_*.dat`
- ROOT output and digitizer exist but current dose scaling mostly uses historical flat-field Singles count and full-detector measured flat-field count

## Segmentation and materials

Clean segmentation labels:

- 1 = air
- 2 = tissue
- 3 = bone

GATE mapping:

- 1 -> Air
- 2 -> Water
- 3 -> SpineBone

Main segmentation files:

    Data/clean_labels_downsample4.mha
    Data/clean_labels_downsample4.raw
    Data/label_to_material_clean.txt

The segmentation was downsampled by 4 using nearest-neighbour sampling.

Downsampled voxel size:

    0.088 mm

Downsampled volume:

    323 × 323 × 129 in x,y,z order

## Air dosimeter slab

In v12, an air scoring slab was added upstream/source-side of the sample.

File:

    dosimeter.mac

Current slab:

- material = Air
- size = 10 × 10 × 1 mm
- centre = x 0, y 0, z -6.75 mm
- intended to approximate an air kerma measurement just in front of the sample on the source side

DoseActor in:

    dose.mac

Current air DoseActor:

- attached to `airDosimeter`
- size = 10 × 10 × 1 mm
- resolution = 10 × 10 × 1
- output = `output/AirDosimeterDose.mhd`

## Important files and meanings

### GATE and SLURM files

- `run_ct_dose.slurm`
  - SLURM job file. Contains path, walltime, memory.

- `benchmarkCT.mac`
  - Main macro, executes all other macros.
  - Should include `dosimeter.mac` after `phantom.mac` in v12.

- `CTScanner.mac`
  - Scanner/detector geometry.

- `source.mac`
  - Source spectrum, activity, cone angle.
  - Current high-stat activity: 33333.3 Bq.
  - Current maxtheta: 5.7 deg.

- `acquisition.mac`
  - Scan timing.
  - Current TimeStop = 300 s.

- `phantom.mac`
  - Voxel phantom, material mapping, image.

- `dosimeter.mac`
  - Front-of-sample air dosimeter slab.

- `dose.mac`
  - DoseActor definitions for sample and air dosimeter.

- `physics.mac`, `digitizer.mac`, `output.mac`, `verbose.mac`
  - Supporting GATE macros.

- `GateMaterials.db`
  - Material database.

### Current important Python scripts

- `compute_dose_stats.py`
  - Reads unscaled sample dose from `output/CTDose-Dose.mhd`.

- `scale_dose_to_flatfield.py`
  - Applies corrected full-detector flat-field scaling to sample dose.
  - Writes scaled sample dose and metadata.

- `compute_dose_percentiles.py`
  - Whole-grid dose percentiles.

- `compute_dose_by_material.py`
  - Resamples segmentation labels onto the dose grid.
  - Reports sample/tissue/bone dose summaries.

- `compute_air_dosimeter_dose.py`
  - Reads `output/AirDosimeterDose-Dose.mhd`.
  - Applies corrected scale factor.
  - Reports air slab mean/percentiles.

- `plot_v9_material_dose_overlay_clipped.py`
  - Best current visualisation.
  - Full dose map + material overlays.
  - Colour scale clipped to sample nonzero P99.

- `plot_v9_sample_only_dose.py`
  - Sample-only diagnostic plot.

### Mostly backup/history files

These are not normally edited:

- `*_before_*.mac`
- `*_before_*.py`
- `plot_v5_*.py`
- `plot_v6_*.py`
- `convert_mask_to_mha*.py`
- `downsample_mask*.slurm`
- older mask inspection scripts

They can be retained for audit/history.

## Corrected flat-field scaling

Critical correction:

Earlier, the flat-field count was accidentally treated as a total detector count. That was incorrect.

Correct interpretation:

- Flat-field mean = 1153 counts per pixel
- Detector size = 1280 × 512
- Detector pixels = 655360
- Flat-field exposure time = 0.148 s
- Scan time = 300 s

Total detected count estimate:

    1153 × 655360 × (300 / 0.148)
    ≈ 1.5317e12

For v9/v12 high-stat runs, corrected scale factor:

    736392.9434872426

This value appears in:

    scale_dose_to_flatfield.py
    compute_air_dosimeter_dose.py

The scale factor is smaller than v7 because v9/v12 simulate 4× more photons than v7.

Important conceptual point:

- The imaging detector does not physically determine the air kerma.
- It is used as an absolute fluence/source-output normalisation.
- The same scale factor is then applied to sample dose and air dosimeter dose.

## Detector thresholds discussion

The real photon-counting detector had thresholds:

- THL0 = 5.9 keV
- THL1 = 10.1 keV

We checked the simulated high-stat flat-field ROOT file:

- Singles total = 103999
- Singles >= 5.9 keV = 103999
- Singles >= 10.1 keV = 103426
- Fraction >= 10.1 keV = 0.99449

Therefore, applying these thresholds to simulated Singles changes the scale factor by only about 0.55%. Thresholding does not explain a factor 1.5 air-dose difference.

Reason: the simulation/digitizer already effectively has a low-energy minimum around 10 keV.

## Current dose results

From v9 high-stat corrected scaling:

Sample = tissue + bone:

- mean over all sample-labelled voxels ≈ 0.928 Gy
- mean over nonzero sample voxels ≈ 1.06 Gy
- nonzero P95 ≈ 1.94 Gy
- nonzero P99 ≈ 2.66 Gy

Tissue:

- mean over all tissue-labelled voxels ≈ 0.912 Gy

Bone:

- mean over all bone-labelled voxels ≈ 1.94 Gy

Global max should not be used as a primary reporting metric because it is influenced by air/background hot voxels and Monte Carlo statistics.

## Current air-dose validation state

The measured/estimated air dose situation is subtle.

Directly measured:

- M = 3
- SOD = 129 mm
- measured air kerma = 3.465 Gy

For M = 2.5 / SOD = 155 mm, the user did not directly measure dose. They calculated it using inverse square:

    3.465 × (129 / 155)^2 ≈ 2.4 Gy

Important: in another experiment, inverse-square predictions overestimated dose at larger SODs. They had to move the SOD closer than inverse-square predicted to reach a target dose. Therefore the 2.4 Gy estimate at SOD 155 mm may be an overestimate. The true value may be lower.

v12 simulated air slab:

- 10 × 10 × 1 mm slab
- z = -6.75 mm
- scaled mean ≈ 1.41 Gy
- median ≈ 1.39 Gy
- P90 ≈ 2.46 Gy
- P95 ≈ 2.64 Gy

Interpretation:

- Simulation mean is lower than inverse-square estimated 2.4 Gy.
- But 2.4 Gy is not a direct measurement for this setup.
- The upper percentiles of the simulated slab agree well with 2.4 Gy.
- The simulation is plausibly in the right range.
- Best future validation is to directly measure air kerma at M = 2.5 / SOD = 155 mm.

## Key concepts already discussed

### Percentiles

P95 means 95% of voxels are below that dose and 5% are above it. P99 means 99% are below and 1% are above.

Percentiles are preferred over max because the max is dominated by rare hot voxels.

### Dose to air vs air kerma

The mammography dosimeter reports air kerma at its plane.

The GATE AirDosimeterDose actor scores absorbed dose to air in a finite air slab. For diagnostic x-ray energies, this is a reasonable practical proxy but not exactly identical.

### Air slab volume

If the beam is uniform, the physical active area of the dosimeter and the simulated slab area should not strongly change the mean dose/kerma. Larger area mainly improves Monte Carlo statistics.

But if the slab extends into beam gradients/penumbra or outside the cone, area matters.

### Air slab position

Position is important because dose approximately follows inverse-square with source distance. A few cm difference can significantly change air kerma.

The current v12 slab is centred at z = -6.75 mm, just upstream of the sample.

### Beam cone

Current maxtheta = 5.7 deg, which was chosen to cover the detector.

At z = -6.75 mm, a centred 10 × 10 mm slab is well inside the cone. A 20 × 20 mm slab was probably near the edge but still approximately plausible for the circular cone.

## Normal command workflow

To rerun current simulation:

    cd /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_v12_air_dose_10mm_slab
    sbatch run_ct_dose.slurm

To check progress:

    squeue -u $USER
    tail -40 $(ls -t logs/*.out | head -1)
    tail -40 $(ls -t logs/*.err | head -1)

Post-processing after run:

    python3 compute_dose_stats.py
    python3 scale_dose_to_flatfield.py
    python3 compute_dose_percentiles.py
    python3 compute_dose_by_material.py
    python3 compute_air_dosimeter_dose.py
    python3 plot_v9_material_dose_overlay_clipped.py
    python3 plot_v9_sample_only_dose.py

## How to continue

Best next steps:

1. Directly measure air kerma at M = 2.5 / SOD = 155 mm if possible.
2. Compare direct measurement against v12 air slab mean/median/percentiles.
3. Optionally test air slab z-position sensitivity if physical dosimeter active plane is uncertain.
4. Keep v9/v12 sample-dose statistics as current best model.
5. Use sample/tissue/bone means and percentiles, not global max.
6. Preserve current folders by copying to new version folders before modifications.

## Assistant behaviour requested

The user prefers:

- concrete shell commands
- small Python files written via `cat > script.py`
- clear explanations of why each step is needed
- checkpointing before moving on
- preserving old folders/versions
- direct answers without overexplaining unless asked
- no generative image creation unless explicitly requested

Important: do not use image generation just because user discusses plots/images. They want Python plotting scripts and data visualisations from simulation data.

## Full version history

### v1: `ct_dose_v1_water_cylinder`

First stable water-cylinder DoseActor checkpoint.

Main features:

- Simple water-cylinder sample.
- Sample DoseActor.
- ROOT output enabled for diagnostic detector counts.
- High-stat sample and flat-field pair used to establish first flat-field scaling workflow.

Key outcome:

- Confirmed GATE dose output and flat-field scaling pipeline worked.

### v2: `ct_dose_v2_voxel_phantom`

First voxel phantom test.

Main changes:

- Replaced water cylinder with rough binary mask from `Binary_test.tif`.
- Downsampled 3D TIFF.
- Converted mask to MHA/raw.
- Used binary material map:
  - 0 = Air
  - 1 = Water

Key outcome:

- Proved TIFF → MHA → voxel phantom → DoseActor → scaled dose pipeline.
- Mask was rough, so v2 was a pipeline test rather than final dosimetry.

### v3: `ct_dose_v3_voxel_rotating_5min`

First 5-minute rotating voxel phantom scan.

Main changes:

- Added rotation.
- 300 s scan.
- 1 s time slices.
- 300 projection frames.
- Initial rotation axis `0 0 1`.

Key outcome:

- Full rotating 300-frame run worked.
- Rotation axis later suspected to be wrong because it was approximately around the beam direction.

### v4: `ct_dose_v4_voxel_rotating_ds4`

Higher-resolution rough binary voxel phantom.

Main changes:

- Used downsample factor 4 instead of 8.
- Phantom spacing 0.088 mm.
- Phantom dimensions 323 × 323 × 129.
- Dose grid 120 × 120 × 56.

Key outcome:

- Better spatial detail.
- Still rough binary segmentation, not final sample model.

### v5: `ct_dose_v5_clean_mask`

First clean 3-label segmentation model.

Main changes:

- Replaced rough binary mask with clean TIFF-slice segmentation.
- Labels:
  - 1 = air
  - 2 = tissue
  - 3 = bone
- Downsampled by 4 using nearest-neighbour.
- Material mapping:
  - 1 → Air
  - 2 → Water
  - 3 → SpineBone

Key outcome:

- First clean 3-material voxel phantom.
- Mask-dose overlays looked reasonable.

### v6: `ct_dose_v6_clean_mask_rotY`

Corrected rotation axis.

Main changes:

- Changed rotation axis from `0 0 1` to `0 1 0`.
- Reason: real projections show horizontal object rotation, implying vertical detector-axis rotation.

Key outcome:

- v6 visually looked good.
- Dose statistics similar to v5, showing robustness.
- Became best clean model at that stage.

### v7: `ct_dose_v7_clean_mask_rotY_5xstats`

5× statistics model.

Main changes:

- Activity increased to 8333.3 Bq.
- Approximately 2.5M primaries.
- Same geometry/materials as v6.

Key outcome:

- Sample mean stable.
- High-dose tail less noisy.
- Later corrected scaling moved dose values from µGy to Gy after flat-field count interpretation was fixed.

### v8: `ct_dose_v8_air_dosimeter_validation`

First air-dosimeter test.

Main changes:

- Added air dosimeter slab in front of the sample.
- Initial slab:
  - 5 × 5 × 0.5 mm
  - centre around z = -6.25 mm
- Added `AirDosimeterDose` actor.

Key outcome:

- Air DoseActor worked.
- But the slab was too small/sparse: only 8 / 100 nonzero voxels.
- Not trusted as final air-dose validation.

### v9: `ct_dose_v9_clean_mask_rotY_20xstats`

Current best high-statistics sample-dose model.

Main changes:

- Activity increased to 33333.3 Bq.
- Approximately 10M primaries.
- Corrected full-detector flat-field scaling:
  - 1153 counts/pixel
  - 1280 × 512 detector
  - 0.148 s flat-field exposure
  - 300 s scan
  - scale factor = 736392.9434872426

Key outcome:

- Best sample-dose model.
- Sample = tissue + bone:
  - mean all ≈ 0.928 Gy
  - nonzero mean ≈ 1.06 Gy
  - nonzero P95 ≈ 1.94 Gy
  - nonzero P99 ≈ 2.66 Gy
- Tissue mean ≈ 0.912 Gy.
- Bone mean ≈ 1.94 Gy.
- P99-clipped material overlay became preferred visualisation.

### v10: `ct_dose_v10_air_dose_validation`

Robust air-dose validation slab.

Main changes:

- Added larger air slab to v9:
  - 20 × 20 × 1 mm
  - centre z = -6.75 mm
- Air DoseActor:
  - 80 × 80 × 2

Key outcome:

- Scaled air slab mean ≈ 1.60 Gy.
- Still sparse at voxel level:
  - 3308 / 12800 nonzero voxels.

### v11: `ct_dose_v11_air_dose_coarse_grid`

Coarse-grid air-dose validation.

Main changes:

- Same physical 20 × 20 × 1 mm air slab.
- Changed air dose resolution from 80 × 80 × 2 to 20 × 20 × 1.

Key outcome:

- Mean remained ≈ 1.60 Gy.
- Nonzero fraction improved to 398 / 400.
- Confirmed air slab mean was not a fine-grid artefact.

### v12: `ct_dose_v12_air_dose_10mm_slab`

Current best air-dose validation folder.

Main changes:

- Reduced air slab to 10 × 10 × 1 mm.
- Centre z = -6.75 mm.
- Air DoseActor resolution = 10 × 10 × 1.

Reason:

- Keep air slab well inside central beam/cone.
- Better approximate centred dosimeter air kerma.

Key outcome:

- Air slab mean ≈ 1.41 Gy.
- Median ≈ 1.39 Gy.
- P90 ≈ 2.46 Gy.
- P95 ≈ 2.64 Gy.
- 99 / 100 voxels nonzero.

### Version-use summary

- v9 is the clean reference for sample absorbed dose.
- v12 is the current air-dose / dosimeter-validation branch.
- v12 can be used as an all-in-one folder if both sample and air dose are needed.
- Future sample-model changes should usually start from v9.
- Future dosimeter/air-kerma validation changes should usually start from v12.
