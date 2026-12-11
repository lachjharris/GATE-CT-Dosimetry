#!/bin/bash
#SBATCH --job-name=aircal
#SBATCH --partition=comp
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --output=logs/aircal_%j.out
#SBATCH --error=logs/aircal_%j.err

cd /home/lhar0019/yd88/Lachie/code/geant4/apptainer/projects/ct_dose_v12_clean_standalone
mkdir -p logs output/aircal

apptainer exec \
  --bind "$PWD":/usershared \
  /home/lhar0019/yd88/Lachie/code/geant4/apptainer/images/gate.sif \
  /runGate.sh /usershared/aircal.mac
