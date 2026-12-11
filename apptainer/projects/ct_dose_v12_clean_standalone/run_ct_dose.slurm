#!/bin/bash
#SBATCH --job-name=ct_dose
#SBATCH --partition=comp
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=12G
#SBATCH --output=logs/ct_dose_%j.out
#SBATCH --error=logs/ct_dose_%j.err

cd /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_v12_clean_standalone
mkdir -p logs output

apptainer exec \
  --bind "$PWD":/usershared \
  /home/lhar0019/yd88/Lachie/code/geant4/apptainer/images/gate.sif \
  /runGate.sh /usershared/benchmarkCT.mac
