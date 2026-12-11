# GATE CT + DoseActor sandbox on M3

This is a patched copy of GateContrib/imaging/CT/classic adapted for Apptainer on M3.

## Container

Run through:

    gate.sif
    /runGate.sh

Project folder on M3:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/tutorials

Same folder inside Apptainer:

    /usershared

## Geometry

Source:
- Defined in source.mac
- Photon source named xraygun
- Energy spectrum: 10–40 keV arbitrary histogram
- Source plane centre: z = -15 cm
- Cone half-angle: 6.8 deg

Phantom:
- Defined in phantom.mac
- Main volume: waterCylinder
- Radius: 8 mm
- Height: 20 mm
- Material: Water
- Contains aluminium, PVC, glass, and spine bone balls

Detector:
- Defined in CTScanner.mac
- Flat detector at z = +150.5 mm
- Size: 50 mm × 50 mm × 1 mm
- Material: Silicon
- Pixel grid: 100 × 100
- Pixel size: 0.5 mm × 0.5 mm

Dose:
- Defined in dose.mac
- DoseActor name: CTDose
- Attached to waterCylinder
- Dose grid: 40 × 40 × 50
- Voxel size: 0.5 mm × 0.5 mm × 0.5 mm
- Output: output/CTDose-Dose.mhd and output/CTDose-Dose.raw

Current small-run settings:
- Activity: 100000 Bq
- Acquisition time: 0.5 s
- Expected primaries: ~50000

## Source spectrum note

The Ag 50 kVp spectrum in source.mac is based on measured spectrometer counts from Ag_unfiltered_50kVp_spectrum.csv.

The counts are used only as relative spectral weights, not absolute photon counts. The spectrometer may have dead-time losses, so the absolute counts are unreliable.

Absolute source strength / dose scaling should later be calibrated separately using flat-field detector counts or another exposure/dose measurement.

## Current scanner-like test settings

Validated as of latest small GATE run:

- Spectrum: Ag unfiltered 50 kVp, truncated to 5–50 keV, rebinned to 100 points.
- Focal spot: circular disk approximation, radius 0.00635 mm.
- Source position: z = -155 mm.
- Detector position: z = +232 mm.
- Source-to-detector distance: 387 mm.
- Detector physical size: 71.1 mm × 28.2 mm.
- Detector model: coarse 0.5 mm pixels, 142 × 56.
- Source cone half-angle: 5.7 deg.
- DoseActor: CTDose attached to waterCylinder.

Latest small-run dose stats:
- max: 1.13932515e-07
- mean: 2.7700178e-09
- nonzero voxels: 10381 / 80000

## Cone angle approximation

The real source may emit over a larger physical cone angle than the value used here.

Current model:
- Source cone half-angle: 5.7 deg
- This was chosen to approximately cover the detector field of view for:
  - source-to-detector distance = 387 mm
  - detector size = 71.1 mm × 28.2 mm

Interpretation:
- This is an idealised/collimated beam matched to the detector field of view.
- It is not necessarily the full raw emission cone of the physical source.
- This is acceptable for the current preclinical CBCT sandbox because the ideal goal is for the useful beam to be fitted to the detector area.

## Current validated scanner-like sandbox settings

This project is a simplified GATE CBCT dosimetry sandbox. It is not yet a fully realistic scanner model, but the current setup runs successfully through Apptainer + SLURM on M3 and produces CT projection output plus a 3D dose map.

### Container / execution

Project directory on M3:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_sandbox

Inside Apptainer this project is mounted as:

    /usershared

GATE image:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/images/gate.sif

Run script:

    run_ct_dose.slurm

GATE command used by SLURM:

    /runGate.sh /usershared/benchmarkCT.mac

### Source model

Defined in:

    source.mac

Current source settings:

- Source type: GPS photon source named `xraygun`
- Particle: gamma
- Spectrum: Ag unfiltered 50 kVp spectrum
- Spectrum file used originally: `Ag_unfiltered_50kVp_spectrum.csv`
- Spectrum energy range used: 5–50 keV
- Spectrum treatment:
  - energies in CSV are keV
  - GATE `histpoint` energies are MeV
  - spectrum was truncated to 5–50 keV
  - spectrum was rebinned/downsampled to 100 points for stability
  - counts are used as relative spectral weights, not absolute photon counts
- Source strength in the sandbox:
  - `/gate/source/xraygun/setActivity 100000. becquerel`
  - this is a convenient test value, not yet calibrated to the real scan
- Focal spot:
  - measured FWHM = 12.7 µm
  - measured sigma ≈ 5.4 µm
  - modelled as a simple circular disk
  - disk radius = 0.00635 mm
- Source position:
  - z = -155 mm
  - source-to-sample distance = 155 mm
- Angular distribution:
  - `angtype iso`
  - `maxtheta 5.7 deg`
  - this is an idealised detector-FOV/collimated cone, not necessarily the full physical source emission cone

### Geometry

The sample/phantom is centred near the origin.

Current distances:

- Source-to-sample distance: 155 mm
- Sample-to-detector distance: 232 mm
- Source-to-detector distance: 387 mm

### Detector model

Defined in:

    CTScanner.mac

Current detector settings:

- Detector position:
  - z = +232 mm
- Detector physical size:
  - 71.1 mm × 28.2 mm
- Physical detector dimensions are based on the real detector, not the magnified/effective sample pixel size.
- Real detector pixel size:
  - 55 µm square
- Effective sample/reconstruction pixel size:
  - approximately 22 µm
- Current GATE detector pixel model:
  - coarse 0.5 mm × 0.5 mm pixels
  - 142 × 56 pixels
  - active area ≈ 71.0 mm × 28.0 mm
- This coarse detector is intentional, to keep the sandbox simulation lightweight.

### Phantom model

Defined in:

    phantom.mac

Current phantom:

- Simple water cylinder
- Diameter: 22 mm
- Radius: 11 mm
- Temporary height: 25 mm
- Material: Water

This is only a first approximation to the sample. The actual sample height still needs to be confirmed.

### DoseActor

Defined in:

    dose.mac

Current DoseActor:

- Actor name: `CTDose`
- Attached to: `waterCylinder`
- Dose grid size:
  - 26 mm × 26 mm × 30 mm
- Dose grid resolution:
  - 52 × 52 × 60
- Dose voxel size:
  - 0.5 mm × 0.5 mm × 0.5 mm
- Output:
  - `output/CTDose-Dose.mhd`
  - `output/CTDose-Dose.raw`

### Output and plotting

Current output files after a successful run:

    output/benchmarkCT_000.dat
    output/CTDose-Dose.mhd
    output/CTDose-Dose.raw

Dose statistics can be computed with:

    python3 compute_dose_stats.py

Orthogonal dose visualisations can be generated with:

    python3 plot_dose_orthogonal.py

The plotting script reads the dose grid shape from the `.mhd` header, so it should continue working if the dose grid dimensions change.

Current plots include:

- axial x-y dose slice
- coronal x-z dose slice
- sagittal y-z dose slice
- log-scaled versions of each

The axial plot uses a circular phantom outline with radius 11 mm. The coronal and sagittal plots use a simple 22 mm × 25 mm side-view guide box.

### Important modelling notes

The spectrum counts are not treated as absolute photon numbers. The spectrometer may have dead-time losses, so the absolute counts are unreliable. The spectrum is used for relative energy sampling only.

Absolute source strength and dose scaling should later be calibrated separately, likely using flat-field detector counts or another exposure/dose reference.

The current source cone angle is an idealised useful/collimated cone matched approximately to the detector field of view. The real source may emit over a larger cone angle, but for this sandbox we are modelling the useful beam rather than all raw emitted photons.

The detector pixel model is deliberately coarse. The real detector has 55 µm pixels, but modelling every detector pixel would be much heavier. This can be refined later if detector response becomes important.

The phantom is currently a simple water cylinder. A more realistic phantom or voxelised sample geometry can be added later.

## First flat-field dose scaling

A separate flat-field simulation was created in:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_flatfield_test

This run removed the sample phantom and DoseActor, then enabled ROOT output to count detector events.

For the small simulation:

- Source activity: 100000 Bq
- Acquisition time: 0.5 s
- Total simulated primaries: 50015
- Simulated detector Hits: 12474
- Simulated detector Singles: 10391

Measured photon-counting detector flat-field data:

- Counts per frame: 1126
- Frame time: 0.148 s
- Scan time: 300 s
- Measured detected counts over scan:

      (1126 / 0.148) * 300 = 2.282e6 counts

Flat-field scale factor:

      measured detected counts / simulated Singles
      = 2.282e6 / 10391
      = 219.65

This factor was used to scale the sample dose volume:

    output/CTDose-Dose-scaled-flatfield.mhd
    output/CTDose-Dose-scaled-flatfield.raw

Scaled dose stats:

- Shape: 60 × 52 × 52
- Max: 3.066e-05
- Mean: 6.108e-07
- Nonzero voxels: 21088 / 162240

Assuming DoseActor output is in Gy, this is approximately:

- Max: 30.7 µGy
- Mean: 0.611 µGy

Caution:

This is a first calibration estimate. It assumes the simplified simulated detector Singles are comparable to the measured photon-counting detector flat-field counts.

## Sample ROOT diagnostic

ROOT output was also enabled for the sample + DoseActor run to compare detector event counts with the flat-field run.

Sample run results:

- Total primaries: 50179
- Hits: 4792
- Singles: 4064

Flat-field run results:

- Total primaries: 50015
- Hits: 12474
- Singles: 10391

Approximate transmission based on Singles:

    4064 / 10391 = 0.391

So the current water-cylinder sample transmits about 39% of the flat-field detector Singles in this simplified model.

Enabling ROOT output did not change the DoseActor result; it only added detector-event diagnostics.

## High-stat flat-field scaling checkpoint

A higher-statistics sample and flat-field pair was run using:

- Activity: 1000000 Bq
- Acquisition time: 0.5 s

Sample run:

- Primaries: 500640
- Hits: 48659
- Singles: 41166
- Unscaled max dose: 4.777e-07
- Unscaled mean dose: 2.787e-08

Flat-field run:

- Primaries: 498488
- Hits: 125098
- Singles: 103999

Measured photon-counting flat-field estimate:

- 1126 counts in 0.148 s
- 5 min scan = 300 s
- Total measured detected counts = 2.282e6

Scale factor:

    2.282e6 / 103999 = 21.9466767

Scaled sample dose:

- Max: 1.048e-05 Gy = 10.5 µGy
- Mean: 6.117e-07 Gy = 0.612 µGy
- Nonzero voxels: 68609 / 162240

The scaled and unscaled dose images have the same spatial pattern because scaling multiplies every voxel by the same constant. The scaled images are useful because their colourbar is in the estimated real-scan dose scale.

## Current best result to quote

The README contains both the earlier low-stat scaling result and the later high-stat scaling result.

Going forward, the high-stat checkpoint should be treated as the better current estimate because it used approximately 10× more simulated photons and gives smoother dose maps.

Current best scaled estimate:

- Mean dose: 6.117e-07 Gy = 0.612 µGy
- Max dose: 1.048e-05 Gy = 10.5 µGy

Relevant folders:

- `ct_dose_sandbox`: sample + DoseActor + scaled dose
- `ct_flatfield_test`: no-sample flat-field calibration

The next major physics improvement would be replacing the simple water cylinder with a more realistic sample model or voxelised phantom.

## V2 voxel phantom checkpoint

This folder is the first working voxel phantom version of the CBCT dose model.

Project folder:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_v2_voxel_phantom

It was created by copying the known-good v1 water-cylinder model:

    ct_dose_v1_water_cylinder

and replacing the simple cylinder phantom with a binary voxel mask.

### Input binary mask

Original mask:

    Data/Binary_test.tif

Original mask properties:

- Shape: 517 × 1294 × 1294
- Data type: uint8
- Values: 0 and 255
- File size: about 826 MB
- Interpretation:
  - 0 = background / air
  - 255 = sample

This full-resolution mask is large, so it was not used directly for the first GATE test.

### Downsampled test mask

A downsampled mask was created with:

    make_downsampled_mask.py

Output:

    Data/Binary_test_downsample8.tif

Downsampling method:

- Converted 0/255 to 0/1
- Cropped to dimensions divisible by 8
- Downsampled by factor 8 using max pooling
- If any voxel in an 8×8×8 block belonged to the sample, the output voxel was set to 1

Downsampled mask properties:

- Shape: 64 × 161 × 161 in z,y,x order
- Values: 0 and 1
- File size: about 1.6 MB

### MHA conversion

The downsampled TIFF stack was converted to MetaImage format with:

    convert_mask_to_mha.py

Outputs:

    Data/Binary_test_downsample8.mha
    Data/Binary_test_downsample8.raw

MHA properties:

- DimSize: 161 × 161 × 64 in x,y,z order
- ElementType: MET_UCHAR
- ElementSpacing: 0.176 × 0.176 × 0.176 mm
- Physical size: about 28.3 × 28.3 × 11.3 mm
- Offset: centred approximately around the origin

The 0.176 mm spacing comes from:

    0.022 mm effective voxel size × downsample factor 8

### Material mapping

Material map:

    Data/label_to_material.txt

Contents:

    0 0.5 Air
    0.5 1.5 Water

Interpretation:

- Label 0 → Air
- Label 1 → Water

This is a first binary material approximation. It does not yet distinguish bone, soft tissue, or other materials.

### Phantom macro

The original water cylinder was replaced with a voxel phantom named:

    voxelPhantom

The voxel phantom is loaded in:

    phantom.mac

using:

    /gate/world/daughters/insert ImageNestedParametrisedVolume
    /gate/voxelPhantom/geometry/setHUToMaterialFile /usershared/Data/label_to_material.txt
    /gate/voxelPhantom/geometry/setImage /usershared/Data/Binary_test_downsample8.mha

The old waterCylinder rotation commands were removed from benchmarkCT.mac because the volume is no longer named waterCylinder.

Important:

- This first voxel phantom test is static.
- It does not yet rotate the voxel phantom during acquisition.
- That is acceptable for testing that the voxel phantom loads and dose scoring works.

### DoseActor

DoseActor is attached to:

    voxelPhantom

Current dose grid:

- Size: 30 × 30 × 14 mm
- Resolution: 60 × 60 × 28
- Voxel size: 0.5 × 0.5 × 0.5 mm

Dose output:

    output/CTDose-Dose.mhd
    output/CTDose-Dose.raw

### V2 high-stat run

The v2 voxel phantom simulation ran successfully with:

- Activity: 1000000 Bq
- Acquisition time: 0.5 s
- Approximate primaries: 500k

Detector ROOT diagnostics:

- Primaries: 499622
- Hits: 46864
- Singles: 40633

Unscaled voxel phantom dose:

- Shape: 28 × 60 × 60 in z,y,x order
- Max: 1.1174507e-05
- Mean: 5.3390036e-08
- Nonzero voxels: 49393 / 100800

### Flat-field scaling

The same high-stat flat-field scale factor from v1 was used:

    scale factor = 21.946676722203414

This factor came from:

- Measured photon-counting flat-field counts over 5 min: 2.282e6
- Simulated high-stat flat-field Singles: 103999

So:

    2.282e6 / 103999 = 21.9466767

Scaled voxel phantom dose:

- Max: 2.4524328e-04 Gy = 245 µGy
- Mean: 1.1717337e-06 Gy = 1.17 µGy
- Nonzero voxels: 49393 / 100800

The scaled dose files are:

    output/CTDose-Dose-scaled-flatfield.mhd
    output/CTDose-Dose-scaled-flatfield.raw

### V2 plots

Scaled voxel phantom dose plots are generated with:

    plot_scaled_voxel_dose.py

The plot files are:

    output/VoxelDose_scaled_axial_xy.png
    output/VoxelDose_scaled_axial_xy_log.png
    output/VoxelDose_scaled_coronal_xz.png
    output/VoxelDose_scaled_coronal_xz_log.png
    output/VoxelDose_scaled_sagittal_yz.png
    output/VoxelDose_scaled_sagittal_yz_log.png

These plots do not draw the old cylinder overlay. They show the scaled dose using the physical axes from the MHD header.

### Current interpretation

This is the first successful voxel-phantom dose model.

Compared with v1 water cylinder:

- v1 water-cylinder scaled mean dose: 0.612 µGy
- v2 voxel-phantom scaled mean dose: 1.17 µGy

The v2 mean dose is about 1.9× higher than v1.

The v2 maximum dose is much higher than v1 and should be interpreted cautiously, because it may be affected by local voxel geometry, downsampling, material boundaries, or Monte Carlo hot voxels.

### Known limitations

- The voxel phantom is downsampled by 8.
- The material model is binary only: Air and Water.
- The voxel phantom is currently static, not rotating.
- The full-resolution mask has not been used directly.
- The sample is not yet mapped to realistic tissue/bone/material classes.
- Dose grid resolution is 0.5 mm, coarser than the voxel phantom image.
- Detector model is still coarse: 0.5 mm detector pixels.
- The flat-field scaling assumes simulated Singles are comparable to measured photon-counting detector counts.

### Suggested next improvements

Possible next steps:

1. Add voxel phantom rotation, if modelling a full CT acquisition rather than a static exposure.
2. Improve material mapping beyond Air/Water.
3. Test a less aggressive downsampling factor, such as 4 instead of 8.
4. Compare dose grid resolution effects.
5. Validate the voxel phantom orientation against projection images.
6. Keep this v2 folder as a working checkpoint before making further changes.

## V3 rotating 5-minute voxel phantom checkpoint

This folder models the voxel phantom over a 5-minute rotating scan.

Project folder:

    /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_v3_voxel_rotating_5min

It was created by copying the working v2 voxel phantom model and adding sample rotation plus 5-minute acquisition timing.

### Acquisition

The scan duration was set to 300 s:

    /gate/application/setTimeSlice     1.0 s
    /gate/application/setTimeStart     0.0 s
    /gate/application/setTimeStop      300.0 s

This produces 300 projection frames:

    output/benchmarkCT_000.dat
    ...
    output/benchmarkCT_299.dat

The DoseActor output remains one accumulated dose volume:

    output/CTDose-Dose.mhd
    output/CTDose-Dose.raw

### Source activity

To keep the total simulated primaries manageable, the source activity was reduced:

    /gate/source/xraygun/setActivity 1666.7 becquerel

Over 300 s this gives approximately:

    1666.7 * 300 ≈ 500000 primaries

This keeps the simulated photon statistics similar to the high-stat v1/v2 runs while using realistic 5-minute scan timing.

### Rotation

The voxel phantom was rotated through 360 degrees over 300 s:

    /gate/voxelPhantom/moves/insert rotation
    /gate/voxelPhantom/rotation/setSpeed 1.2 deg/s
    /gate/voxelPhantom/rotation/setAxis 0 0 1

Since:

    360 deg / 300 s = 1.2 deg/s

### V3 run result

The v3 run produced:

- 300 projection `.dat` files
- one accumulated dose volume
- one ROOT diagnostic file

Unscaled rotating voxel dose:

- Shape: 28 × 60 × 60
- Max: 9.658798e-06
- Mean: 5.6443437e-08
- Nonzero voxels: 49654 / 100800

Scaled rotating voxel dose using the high-stat flat-field factor:

- Scale factor: 21.946676722203414
- Max: 2.1197852e-04 Gy = 212 µGy
- Mean: 1.2387459e-06 Gy = 1.24 µGy
- Nonzero voxels: 49654 / 100800

### V2 static vs V3 rotating comparison

V2 static voxel phantom:

- Max: 2.4524328e-04 Gy = 245 µGy
- Mean: 1.1717337e-06 Gy = 1.17 µGy

V3 rotating voxel phantom:

- Max: 2.1197852e-04 Gy = 212 µGy
- Mean: 1.2387459e-06 Gy = 1.24 µGy

Ratios, V3 / V2:

- Max ratio: 0.864
- Mean ratio: 1.057

The rotating scan reduced the maximum dose but kept the mean dose in the same range.

Central axial balance check:

- V2 right/left: 1.156
- V3 right/left: 1.046

This suggests the rotating scan reduced left/right one-sidedness, even though the PNGs look visually similar due to autoscaling and similar overall dose structure.

### Notes

The many `benchmarkCT_*.dat` files are expected. They are the 300 projection frames from the 300 one-second time slices.

The accumulated dose is still stored as a single dose volume in `CTDose-Dose.mhd/raw`.

This v3 folder should be treated as the current best rotating voxel-phantom checkpoint.

## Note on ROOT Singles in rotating 300-frame scans

For rotating scans with:

- TimeSlice = 1 s
- TimeStart = 0 s
- TimeStop = 300 s

GATE writes 300 projection frames.

The ROOT `Singles` count in `sample_debug.root` is much lower than in the equivalent single-frame/static runs:

- v3 rotating ds8: Singles = 151
- v4 rotating ds4: Singles = 163

This is likely because the ROOT output is only storing/counting one time slice or a per-frame-like subset, rather than the accumulated detector Singles over all 300 frames.

Multiplying by 300 gives:

- v3: 151 × 300 = 45,300
- v4: 163 × 300 = 48,900

which is comparable to the earlier high-stat static voxel sample Singles:

- v2 static voxel: Singles = 40,633

Therefore, ROOT Singles from the rotating 300-frame runs should not be interpreted as full-scan total detector counts unless ROOT accumulation/output settings are confirmed.

The DoseActor output is still interpreted as accumulated over the full scan.

## V4 rotating ds4 voxel phantom checkpoint

This folder models the binary voxel phantom using a less aggressive downsampling factor than v3.

Project folder:

    ct_dose_v4_voxel_rotating_ds4

Main changes compared with v3:

- Voxel mask downsample factor: 4 instead of 8
- Voxel phantom image: `Data/Binary_test_downsample4.mha`
- Voxel spacing: 0.088 mm
- Voxel image dimensions: 323 × 323 × 129
- 5-minute rotating scan retained
- 300 projection frames retained
- Total simulated primaries kept around 500k using:
  - Activity: 1666.7 Bq
  - Acquisition time: 300 s

Dose grid:

- Shape: 56 × 120 × 120 in z,y,x order
- Dose voxel size: 0.5 mm

Unscaled dose:

- Max: 5.0981667e-05
- Mean: 5.704632e-08
- Nonzero voxels: 149976 / 806400

Flat-field scaled dose:

- Scale factor: 21.946676722203414
- Max: 1.1188781e-03 Gy = 1.12 mGy
- Mean: 1.2519771e-06 Gy = 1.25 µGy
- Nonzero voxels: 149976 / 806400

Comparison with v3 rotating ds8:

- v3 scaled mean dose: 1.239 µGy
- v4 scaled mean dose: 1.252 µGy

The mean dose is very stable between ds8 and ds4, which is encouraging.

The max dose is much higher in v4 than v3, so max dose should be interpreted cautiously. It may be sensitive to voxel resolution, dose grid resolution, material boundaries, or local Monte Carlo hot voxels.

For rotating 300-frame scans, ROOT `Singles` in `sample_debug.root` appear to be per-frame-like rather than accumulated over the full scan. DoseActor output is still treated as the accumulated full-scan dose.

## V4 robust dose percentile summary

The raw maximum dose in v4 is sensitive to small hot voxels, voxel boundaries, and Monte Carlo statistics. Dose percentiles are more useful for summarising the dose distribution.

For the scaled v4 rotating ds4 voxel phantom dose:

All dose-grid voxels:

- Mean: 1.251977e-06 Gy = 1.25 µGy
- P50: 0 Gy
- P90: 3.4268564e-06 Gy = 3.43 µGy
- P95: 5.1507145e-06 Gy = 5.15 µGy
- P99: 1.0256089e-05 Gy = 10.3 µGy
- P99.9: 1.6881408e-04 Gy = 169 µGy
- Max: 1.1188781e-03 Gy = 1.12 mGy

Nonzero dose voxels only:

- Count: 149976 voxels
- Mean: 6.731705e-06 Gy = 6.73 µGy
- P50: 3.6484184e-06 Gy = 3.65 µGy
- P90: 8.250411e-06 Gy = 8.25 µGy
- P95: 1.0529928e-05 Gy = 10.5 µGy
- P99: 9.622144e-05 Gy = 96.2 µGy
- P99.9: 4.2848714e-04 Gy = 428 µGy
- Max: 1.1188781e-03 Gy = 1.12 mGy

Current preferred summary:

- Mean over whole dose grid: 1.25 µGy
- Mean over nonzero voxels: 6.73 µGy
- Nonzero-voxel P95: 10.5 µGy
- Nonzero-voxel P99: 96.2 µGy
- Maximum: 1.12 mGy, but interpret cautiously

Interpretation:

Most dose-containing voxels are in the single-digit to low-tens of µGy range. The maximum dose is much larger than the 99th percentile, so it is likely a small local hot spot or sensitive to local voxel/material/grid/statistical effects. For reporting or comparing runs, mean dose and percentile doses are more robust than the raw maximum.

## V5 clean 3-label mask checkpoint

This folder uses the improved clean segmentation exported as individual TIFF slices.

Project folder:

    ct_dose_v5_clean_mask

### Segmentation input

Input slices:

    Data/clean_mask_slices/FAD_corrected_SIPR_recon_####_seg.tif

Slice inspection:

- Number of slices: 517
- Slice range: 0000 to 0516
- Missing slices: none
- Slice shape: 1294 × 1294
- Data type: uint8
- Labels:
  - 1 = air
  - 2 = tissue
  - 3 = bone

### Downsampling and MHA conversion

The clean segmentation was downsampled by 4 using nearest-neighbour sampling for labels.

Script:

    make_clean_label_mha_ds4.py

Output files:

    Data/clean_labels_downsample4.mha
    Data/clean_labels_downsample4.raw

Downsampled label volume:

- Shape: 129 × 323 × 323 in z,y,x order
- DimSize: 323 × 323 × 129 in x,y,z order
- Spacing: 0.088 × 0.088 × 0.088 mm
- Labels/counts:
  - 1 air: 7,398,287 voxels
  - 2 tissue: 5,964,993 voxels
  - 3 bone: 95,161 voxels

Nearest-neighbour downsampling was used because max pooling would artificially expand the bone label.

### Material mapping

Material file:

    Data/label_to_material_clean.txt

Mapping:

    0.5 1.5 Air
    1.5 2.5 Water
    2.5 3.5 SpineBone

Interpretation:

- Label 1 → Air
- Label 2 → Water
- Label 3 → SpineBone

### Scan model

This run uses the same 5-minute rotating scan approximation as v4:

- TimeSlice: 1 s
- TimeStart: 0 s
- TimeStop: 300 s
- Projection frames: 300
- Rotation speed: 1.2 deg/s
- Activity: 1666.7 Bq
- Total simulated primaries: approximately 500k

Flat-field scale factor retained from the high-stat calibration:

    21.946676722203414

### V5 dose result

Unscaled dose:

- Dose shape: 56 × 120 × 120 in z,y,x order
- Max: 5.012307e-05
- Mean: 6.792729e-08
- Nonzero voxels: 120201 / 806400

Scaled dose:

- Max: 0.0011000348 Gy = 1.10 mGy
- Mean: 1.4907781e-06 Gy = 1.49 µGy
- Nonzero voxels: 120201 / 806400

### V5 dose percentiles

All dose-grid voxels:

- Mean: 1.4907781e-06 Gy = 1.49 µGy
- P50: 0 Gy
- P90: 2.8351387e-06 Gy = 2.84 µGy
- P95: 4.973119e-06 Gy = 4.97 µGy
- P99: 1.1463419e-05 Gy = 11.5 µGy
- P99.9: 2.4605566e-04 Gy = 246 µGy
- Max: 0.0011000348 Gy = 1.10 mGy

Nonzero dose voxels only:

- Count: 120201 voxels
- Mean: 1.0001277e-05 Gy = 10.0 µGy
- P50: 3.7845734e-06 Gy = 3.78 µGy
- P90: 9.249737e-06 Gy = 9.25 µGy
- P95: 1.46379425e-05 Gy = 14.6 µGy
- P99: 1.92382e-04 Gy = 192 µGy
- P99.9: 5.517603e-04 Gy = 552 µGy
- Max: 0.0011000348 Gy = 1.10 mGy

### Comparison with v4

v4 rough binary ds4:

- Mean scaled dose over whole grid: 1.252 µGy
- Mean scaled dose over nonzero voxels: 6.73 µGy
- Max scaled dose: 1.12 mGy

v5 clean 3-label ds4:

- Mean scaled dose over whole grid: 1.49 µGy
- Mean scaled dose over nonzero voxels: 10.0 µGy
- Max scaled dose: 1.10 mGy

The cleaner segmentation/material mapping increased the mean dose while leaving the maximum dose similar. The maximum should still be interpreted cautiously; mean and percentile doses are better summary metrics.

### Current interpretation

V5 is currently the best model because it uses:

- clean labelled segmentation
- tissue and bone labels
- 5-minute rotating scan geometry
- flat-field-scaled dose
- robust dose percentile summaries

The main remaining approximations are:

- tissue mapped to Water
- bone mapped to SpineBone
- detector model still coarse
- dose grid still 0.5 mm
- segmentation downsampled by 4
- flat-field scaling assumes simulated Singles are comparable to photon-counting detector counts

## V5 mask-dose overlay check

Mask-dose overlay plots were generated with:

    plot_v5_mask_dose_overlay.py

The sagittal view shows that the scaled dose map and segmentation contours align well. This suggests the v5 voxel phantom orientation, physical spacing, and dose grid placement are reasonable.

The axial/coronal overlays are harder to visually interpret due to contour density and colour scaling, but there is no obvious geometry failure from the sagittal check.

## V6 clean 3-label mask with corrected rotation axis

This folder is the current best model.

Project folder:

    ct_dose_v6_clean_mask_rotY

It was created from v5 by changing the voxel phantom rotation axis.

### Reason for v6

In the real projection data, scrolling through projections shows the object rotating horizontally. This suggests the physical sample rotation axis is vertical in the detector image.

In the GATE coordinate system used here:

- Source is at z = -155 mm
- Detector is at z = +232 mm
- Detector plane is approximately x-y
- Vertical detector direction is interpreted as y

Therefore, the voxel phantom rotation axis was changed from:

    /gate/voxelPhantom/rotation/setAxis 0 0 1

to:

    /gate/voxelPhantom/rotation/setAxis 0 1 0

This better matches the observed projection behaviour.

### V6 scan setup

The scan still models a 5-minute rotating acquisition:

- TimeSlice: 1 s
- TimeStart: 0 s
- TimeStop: 300 s
- Projection frames: 300
- Rotation speed: 1.2 deg/s
- Activity: 1666.7 Bq
- Total simulated primaries: approximately 500k

The source, detector, spectrum, focal spot, and flat-field scale factor are unchanged from v5.

### V6 segmentation and material model

The clean labelled segmentation is used:

- Label 1 = Air
- Label 2 = tissue, mapped to Water
- Label 3 = bone, mapped to SpineBone

The downsampled image is:

    Data/clean_labels_downsample4.mha

with:

- DimSize: 323 × 323 × 129
- Spacing: 0.088 × 0.088 × 0.088 mm

Material mapping:

    Data/label_to_material_clean.txt

### V6 dose result

Unscaled dose:

- Dose shape: 56 × 120 × 120 in z,y,x order
- Max: 5.0235427e-05
- Mean: 6.7755636e-08
- Nonzero voxels: 121551 / 806400

Flat-field scale factor:

    21.946676722203414

Scaled dose:

- Max: 0.0011025006 Gy = 1.10 mGy
- Mean: 1.4870111e-06 Gy = 1.49 µGy
- Nonzero voxels: 121551 / 806400

### V6 dose percentiles

All dose-grid voxels:

- Mean: 1.4870111e-06 Gy = 1.49 µGy
- P50: 0 Gy
- P90: 2.6905548e-06 Gy = 2.69 µGy
- P95: 4.8576885e-06 Gy = 4.86 µGy
- P99: 1.0972405e-05 Gy = 11.0 µGy
- P99.9: 2.471937e-04 Gy = 247 µGy
- Max: 0.0011025006 Gy = 1.10 mGy

Nonzero dose voxels only:

- Count: 121551 voxels
- Mean: 9.865207e-06 Gy = 9.87 µGy
- P50: 3.532084e-06 Gy = 3.53 µGy
- P90: 8.726068e-06 Gy = 8.73 µGy
- P95: 1.486715e-05 Gy = 14.9 µGy
- P99: 1.9026104e-04 Gy = 190 µGy
- P99.9: 5.5933703e-04 Gy = 559 µGy
- Max: 0.0011025006 Gy = 1.10 mGy

### Comparison with v5

v5 rotation axis:

    0 0 1

v6 rotation axis:

    0 1 0

The v5 and v6 dose statistics are very similar:

- v5 scaled whole-grid mean: 1.491 µGy
- v6 scaled whole-grid mean: 1.487 µGy
- v5 nonzero mean: 10.0 µGy
- v6 nonzero mean: 9.87 µGy
- v5 nonzero P95: 14.6 µGy
- v6 nonzero P95: 14.9 µGy
- v5 nonzero P99: 192 µGy
- v6 nonzero P99: 190 µGy

This shows the dose estimate is stable against the rotation-axis correction.

### Mask-dose overlay validation

The v6 mask-dose overlays look good visually. The segmentation contours align well with the scaled dose distribution, especially in the sagittal view.

This supports the interpretation that:

- voxel phantom orientation is reasonable
- physical spacing is reasonable
- dose grid placement is reasonable
- rotation axis 0 1 0 is the better current choice

### Current best dose summary

Use v6 as the current best model.

Preferred summary metrics:

- Whole-grid mean dose: 1.49 µGy
- Nonzero-voxel mean dose: 9.87 µGy
- Nonzero-voxel P95: 14.9 µGy
- Nonzero-voxel P99: 190 µGy
- Maximum: 1.10 mGy, interpret cautiously

The maximum dose remains sensitive to local voxel/grid/material/statistical effects, so mean and percentile doses are better for comparison and reporting.

## V6 dose by material label

Dose was summarised by resampling the segmentation labels onto the dose grid using nearest-neighbour matching of voxel centres.

Regions:

- sample = tissue + bone = labels 2 and 3
- tissue = label 2, mapped to Water
- bone = label 3, mapped to SpineBone

Scaled dose by sample/material region:

Sample, tissue + bone:

- Mean over all sample-labelled dose voxels: 1.38 µGy
- Mean over nonzero sample dose voxels: 3.87 µGy
- Nonzero P50: 3.41 µGy
- Nonzero P90: 7.35 µGy
- Nonzero P95: 8.93 µGy
- Nonzero P99: 12.6 µGy
- Max: 607 µGy, interpret cautiously

Tissue-as-Water:

- Mean over all tissue-labelled dose voxels: 1.36 µGy
- Mean over nonzero tissue dose voxels: 3.84 µGy
- Nonzero P95: 8.87 µGy
- Nonzero P99: 12.5 µGy

Bone-as-SpineBone:

- Mean over all bone-labelled dose voxels: 2.94 µGy
- Mean over nonzero bone dose voxels: 4.82 µGy
- Nonzero P95: 11.0 µGy
- Nonzero P99: 14.8 µGy

Interpretation:

The sample-only dose summary is more meaningful than the whole-grid dose summary because it excludes most air/background voxels.

The bone-labelled region receives a higher mean dose than tissue, which is physically reasonable because the bone material is denser/more attenuating.

The maximum dose remains sensitive to local hot voxels and should be interpreted cautiously. Percentiles are preferred for reporting.

## V6 material-dose overlay plots

Material-dose overlay plots were generated with:

    plot_v6_material_dose_overlay.py

These plots show:

- scaled dose as the background map
- tissue/sample region as a faint blue overlay
- bone region as a yellow/orange overlay
- material contours as thin boundary lines

Output files:

    output/V6_material_dose_overlay_axial_xy.png
    output/V6_material_dose_overlay_axial_xy_log.png
    output/V6_material_dose_overlay_coronal_xz.png
    output/V6_material_dose_overlay_coronal_xz_log.png
    output/V6_material_dose_overlay_sagittal_yz.png
    output/V6_material_dose_overlay_sagittal_yz_log.png

These plots are currently the best visual check that the v6 dose distribution aligns with the labelled segmentation.

## V7 clean 3-label mask, corrected rotation axis, 5x statistics

This folder is the current best model.

Project folder:

    ct_dose_v7_clean_mask_rotY_5xstats

It was created from v6 by increasing source statistics by approximately 5× while keeping the same scan geometry and flat-field scaling logic.

### Reason for v7

The v6 model was physically reasonable and visually validated, but the high-dose tail and maximum dose were still sensitive to Monte Carlo hot voxels.

v7 increases the number of simulated primaries to improve statistics.

### V7 scan setup

The scan still models a 5-minute rotating acquisition:

- TimeSlice: 1 s
- TimeStart: 0 s
- TimeStop: 300 s
- Projection frames: 300
- Rotation speed: 1.2 deg/s
- Rotation axis: 0 1 0
- Activity: 8333.3 Bq
- Total simulated primaries: approximately 2.5 million

The source, detector, spectrum, focal spot, segmentation, material mapping, and rotation axis are unchanged from v6.

### V7 dose scaling

Because v7 simulates approximately 5× more photons than v6, the flat-field scale factor was reduced by 5:

    v6 scale factor = 21.946676722203414
    v7 scale factor = 4.389335344440683

Scaled dose is still interpreted as corresponding to the measured 5-minute photon-counting flat-field exposure.

### V7 dose result

Unscaled dose:

- Dose shape: 56 × 120 × 120 in z,y,x order
- Max: 6.556326e-05
- Mean: 3.2606118e-07
- Nonzero voxels: 288594 / 806400

Scaled dose:

- Max: 0.00028777914 Gy = 288 µGy
- Mean: 1.4311917e-06 Gy = 1.43 µGy
- Nonzero voxels: 288594 / 806400

### V7 dose percentiles

All dose-grid voxels:

- Mean: 1.4311917e-06 Gy = 1.43 µGy
- P50: 0 Gy
- P90: 2.5214936e-06 Gy = 2.52 µGy
- P95: 3.7509935e-06 Gy = 3.75 µGy
- P99: 2.930074e-05 Gy = 29.3 µGy
- P99.9: 1.0134051e-04 Gy = 101 µGy
- Max: 0.00028777914 Gy = 288 µGy

Nonzero dose voxels only:

- Count: 288594 voxels
- Mean: 3.9990887e-06 Gy = 4.00 µGy
- P50: 1.6100106e-06 Gy = 1.61 µGy
- P90: 4.7434874e-06 Gy = 4.74 µGy
- P95: 1.6174481e-05 Gy = 16.2 µGy
- P99: 5.8913156e-05 Gy = 58.9 µGy
- P99.9: 1.219604e-04 Gy = 122 µGy
- Max: 0.00028777914 Gy = 288 µGy

### V7 dose by material label

Dose was summarised by resampling the segmentation labels onto the dose grid using nearest-neighbour matching of voxel centres.

Regions:

- sample = tissue + bone = labels 2 and 3
- tissue = label 2, mapped to Water
- bone = label 3, mapped to SpineBone

Sample, tissue + bone:

- Mean over all sample-labelled dose voxels: 1.383 µGy
- Mean over nonzero sample dose voxels: 1.743 µGy
- Nonzero P50: 1.516 µGy
- Nonzero P90: 3.308 µGy
- Nonzero P95: 3.949 µGy
- Nonzero P99: 5.374 µGy
- Max: 121 µGy, still interpret cautiously

Tissue-as-Water:

- Mean over all tissue-labelled dose voxels: 1.360 µGy
- Mean over nonzero tissue dose voxels: 1.719 µGy
- Nonzero P95: 3.873 µGy
- Nonzero P99: 5.220 µGy
- Max: 121 µGy, still interpret cautiously

Bone-as-SpineBone:

- Mean over all bone-labelled dose voxels: 2.881 µGy
- Mean over nonzero bone dose voxels: 3.144 µGy
- Nonzero P95: 6.311 µGy
- Nonzero P99: 7.967 µGy
- Max: 25.8 µGy

### Comparison with v6

v6, approximately 500k primaries:

- Whole-grid mean: 1.487 µGy
- Sample mean over all sample-labelled voxels: 1.382 µGy
- Sample nonzero P95: 8.93 µGy
- Sample nonzero P99: 12.56 µGy
- Sample max: 607 µGy

v7, approximately 2.5M primaries:

- Whole-grid mean: 1.431 µGy
- Sample mean over all sample-labelled voxels: 1.383 µGy
- Sample nonzero P95: 3.95 µGy
- Sample nonzero P99: 5.37 µGy
- Sample max: 121 µGy

The most important result is that the sample mean dose is essentially unchanged:

    v6 sample mean all = 1.382 µGy
    v7 sample mean all = 1.383 µGy

This strongly suggests that the sample mean dose estimate is stable.

The high-dose tail and maximum decreased substantially in v7, confirming that the v6 maximum was largely affected by Monte Carlo hot voxels/statistical noise.

### Current best dose summary

Use v7 as the current best model.

Preferred sample dose summary:

- Sample mean over all sample-labelled voxels: 1.38 µGy
- Sample mean over nonzero sample dose voxels: 1.74 µGy
- Sample nonzero P95: 3.95 µGy
- Sample nonzero P99: 5.37 µGy
- Sample maximum: 121 µGy, interpret cautiously

Material-specific summary:

- Tissue mean over all tissue-labelled voxels: 1.36 µGy
- Bone mean over all bone-labelled voxels: 2.88 µGy

The bone-labelled region receives a higher mean dose than tissue, which is physically reasonable.

The maximum dose should still be interpreted cautiously. Mean and percentile doses are preferred for reporting and comparison.

## Correction: flat-field count was per-pixel, not total detector count

Earlier scaling assumed the flat-field value was a total detector count. This was incorrect.

Clarification:

- Flat-field mean = 1153 counts per pixel
- Exposure time = 0.148 s
- Detector size = 1280 × 512 pixels
- Scan time = 300 s

Total detected photons over the full detector:

    1153 * 1280 * 512 * (300 / 0.148)
    ≈ 1.53e12 detected photons

The corrected v7 scale factor is:

    2945571.7739489703

This replaces the previous smaller scale factor and makes the earlier µGy-scaled dose estimates obsolete.

Corrected v7 dose summary:

Sample = tissue + bone:

- Mean over all sample-labelled dose voxels: 0.928 Gy
- Mean over nonzero sample dose voxels: 1.17 Gy
- Nonzero P95: 2.65 Gy
- Nonzero P99: 3.61 Gy
- Max: 81.3 Gy, interpret very cautiously

Tissue-as-Water:

- Mean over all tissue-labelled voxels: 0.913 Gy
- Nonzero P95: 2.60 Gy
- Nonzero P99: 3.50 Gy

Bone-as-SpineBone:

- Mean over all bone-labelled voxels: 1.93 Gy
- Nonzero P95: 4.24 Gy
- Nonzero P99: 5.35 Gy

Important:

The corrected values are now in the Gy range, not the µGy range. The raw maximum values remain highly sensitive to hot voxels and should not be used as the main reported dose metric.

## V7 comparison with measured dosimeter dose

A measured dosimeter value was available for the real scan:

- Dosimeter placed in front of the sample
- Measured dose: 2.4 Gy

This is not directly comparable to the whole-sample mean dose, because the dosimeter measures a front/entrance-region exposure rather than the average dose throughout the segmented sample volume.

Current corrected v7 simulation gives:

Sample = tissue + bone:

- Mean over all sample-labelled voxels: 0.928 Gy
- Mean over nonzero sample voxels: 1.17 Gy
- Nonzero P90: 2.22 Gy
- Nonzero P95: 2.65 Gy
- Nonzero P99: 3.61 Gy

Entrance-side 20% z-slab of sample:

- Mean over all voxels: 0.913 Gy
- Mean over nonzero voxels: 1.36 Gy
- Nonzero P90: 2.47 Gy
- Nonzero P95: 2.91 Gy
- Nonzero P99: 3.93 Gy

Interpretation:

The measured dosimeter value of 2.4 Gy agrees well with the upper-percentile / entrance-region simulated dose:

- Measured dosimeter: 2.4 Gy
- Simulated sample nonzero P90: 2.22 Gy
- Simulated sample nonzero P95: 2.65 Gy
- Simulated entrance-side slab P90: 2.47 Gy
- Simulated entrance-side slab P95: 2.91 Gy

This is a strong sanity check that the corrected full-detector flat-field scaling is in the right order of magnitude.

The whole-sample mean dose is lower because it averages over the full segmented sample volume, including lower-dose and weakly irradiated voxels.

The raw maximum dose remains much larger than the percentiles and should not be used as the main validation metric.

## Corrected scaling metadata and plots

The v7 scaling script now writes:

    output/CTDose-Dose-scaled-flatfield.metadata.json

This metadata records the corrected full-detector flat-field scaling:

- Flat-field mean: 1153 counts/pixel
- Detector pixels: 1280 × 512
- Scan time: 300 s
- Corrected scale factor: 2945571.7739489703

The scaled dose and material-overlay plotting scripts were updated so the plot titles indicate that corrected full-detector flat-field scaling was used.

Current scaled dose values are in Gy, not µGy.

## V9 current best high-statistics result

This folder is the current best model:

    ct_dose_v9_clean_mask_rotY_20xstats

It was created from v7 by increasing the simulated source statistics by 4× relative to v7, giving approximately 20× the original v6 statistics.

### V9 scan setup

The scan models the 5-minute rotating CBCT acquisition:

- TimeSlice: 1 s
- TimeStart: 0 s
- TimeStop: 300 s
- Projection frames: 300
- Rotation speed: 1.2 deg/s
- Rotation axis: 0 1 0
- Activity: 33333.3 Bq
- Total simulated primaries: approximately 10 million

The voxel phantom, material mapping, source spectrum, detector geometry, and corrected full-detector flat-field scaling are unchanged from v7.

### Corrected full-detector flat-field scaling

The scaling uses the corrected interpretation that the measured flat-field value is a per-pixel mean, not a total detector count.

Scaling inputs:

- Flat-field mean: 1153 counts/pixel
- Flat-field exposure time: 0.148 s
- Detector size: 1280 × 512 pixels
- Detector pixels: 655360
- Scan time: 300 s

Total detected photon estimate:

    1153 × 655360 × (300 / 0.148) = 1.5316825945945947e12

V9 corrected scale factor:

    736392.9434872426

This is 4× smaller than the v7 corrected scale factor because v9 simulates 4× more photons than v7.

### V9 scaled dose result

Unscaled dose:

- Shape: 56 × 120 × 120 in z,y,x order
- Max: 7.517237e-05
- Mean: 1.3031906e-06
- Nonzero voxels: 390400 / 806400

Corrected scaled dose:

- Max: 55.356403 Gy
- Mean over whole dose grid: 0.95966035 Gy
- Nonzero voxels: 390400 / 806400

All dose-grid voxels:

- Mean: 0.95966035 Gy
- P50: 0 Gy
- P90: 1.9133369 Gy
- P95: 4.0729694 Gy
- P99: 12.690287 Gy
- P99.9: 23.91432 Gy
- Max: 55.356403 Gy

Nonzero dose voxels only:

- Count: 390400
- Mean: 1.9822493 Gy
- P50: 1.0828784 Gy
- P90: 4.2172093 Gy
- P95: 7.703707 Gy
- P99: 17.27983 Gy
- P99.9: 27.008871 Gy
- Max: 55.356403 Gy

### V9 sample/material dose summary

Dose was summarised by resampling the segmentation labels onto the dose grid using nearest-neighbour matching of voxel centres.

Regions:

- sample = tissue + bone = labels 2 and 3
- tissue = label 2, mapped to Water
- bone = label 3, mapped to SpineBone

Sample, tissue + bone:

- Voxels: 305413
- Nonzero voxels: 267423
- Mean over all sample-labelled voxels: 0.92779237 Gy
- Mean over nonzero sample voxels: 1.05959427 Gy
- Nonzero P50: 0.99177277 Gy
- Nonzero P90: 1.68898225 Gy
- Nonzero P95: 1.93907511 Gy
- Nonzero P99: 2.66263366 Gy
- Max: 36.4464836 Gy, interpret cautiously

Tissue-as-Water:

- Voxels: 300874
- Nonzero voxels: 263189
- Mean over all tissue-labelled voxels: 0.91247290 Gy
- Mean over nonzero tissue voxels: 1.04312634 Gy
- Nonzero P50: 0.98414516 Gy
- Nonzero P90: 1.65726507 Gy
- Nonzero P95: 1.88476634 Gy
- Nonzero P99: 2.44503927 Gy
- Max: 36.4464836 Gy, interpret cautiously

Bone-as-SpineBone:

- Voxels: 4539
- Nonzero voxels: 4234
- Mean over all bone-labelled voxels: 1.94326127 Gy
- Mean over nonzero bone voxels: 2.08324575 Gy
- Nonzero P50: 2.02398396 Gy
- Nonzero P90: 3.14067221 Gy
- Nonzero P95: 3.51625276 Gy
- Nonzero P99: 4.31918001 Gy
- Max: 7.20201826 Gy

### Comparison with v7

The sample mean dose remained stable between v7 and v9:

- v7 sample mean over all sample-labelled voxels: 0.928 Gy
- v9 sample mean over all sample-labelled voxels: 0.928 Gy

The high-dose tail improved with v9 statistics:

- v7 sample nonzero P99: 3.61 Gy
- v9 sample nonzero P99: 2.66 Gy
- v7 sample max: 81.3 Gy
- v9 sample max: 36.4 Gy

This confirms that the sample mean dose is stable, while high-dose outliers are sensitive to Monte Carlo statistics.

### Visualisation notes

The global maximum dose occurs outside or near the sample/air region and can dominate the linear colour scale. This makes the tissue dose hard to see if the full global max is used for plotting.

The best current visualisation script is:

    plot_v9_material_dose_overlay_clipped.py

This keeps the air/background visible but clips the colour scale at the sample nonzero P99 dose.

For v9:

    sample nonzero P99 = 2.66263366 Gy

So the display colour scale is clipped at about 2.66 Gy. Dose values above this are saturated in the PNG only. The actual dose data and statistics are unchanged.

This is currently the preferred visualisation because it:

- keeps air/background context visible
- keeps tissue and bone overlays visible
- prevents rare air/hot voxels from dominating the colourbar
- makes the sample dose distribution much easier to see

Sample-only plots were also generated with:

    plot_v9_sample_only_dose.py

These are useful diagnostics but are less preferred for presentation because they remove the surrounding air/background context.

### Current interpretation

V9 is the current best high-statistics sample dose estimate.

Preferred reporting numbers:

- Sample mean over all sample-labelled voxels: 0.928 Gy
- Sample mean over nonzero sample voxels: 1.06 Gy
- Sample nonzero P95: 1.94 Gy
- Sample nonzero P99: 2.66 Gy
- Tissue mean over all tissue-labelled voxels: 0.912 Gy
- Bone mean over all bone-labelled voxels: 1.94 Gy

The measured front-of-sample mammography dosimeter dose was about 2.4 Gy and is likely dose-to-air/air kerma rather than absorbed dose in tissue. It is not directly identical to the sample absorbed dose, but it is broadly consistent with the v9 upper-percentile sample dose.

The raw maximum dose should not be used as the main reporting metric because it is sensitive to air/background hot voxels and Monte Carlo statistics.
