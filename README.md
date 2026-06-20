# CardioMorph

**CardioMorph Atlas: A Statistical Approach to Evaluate Association between Pulmonary Tuberculosis and Cardiac Morphology from Chest X-rays**

---

## Overview

CardioMorph is a population-level atlas-based framework for quantifying cardiac morphological differences from routine chest X-rays (CXRs). This repository contains the source code accompanying the paper.

Patients with tuberculosis (TB) face an elevated risk of cardiovascular complications, yet the spatial impact of TB on cardiac structure remains understudied. We construct a representative cardiac template — the **CardioMorph Atlas** — and apply it to a multi-cohort dataset of 8,651 patients (2,626 with TB) drawn from four cohorts: Shenzhen, TBX11K, TB Portals, and MIMIC, spanning seven countries.

Cardiac borders and areas are encoded as **CardioMorph features** (border perimeters, regional areas, signed distance fields) and analysed for population-level morphological differences and association with all-cause mortality using Cox regression.

**Key findings:**
- TB patients showed significant lateral elongation of the left and right ventricles, with patterns distinct from those in pneumonia and cardiomegaly.
- Vector field analysis confirmed lateral extension of cardiac structures in TB.
- Upper area (HR: 2.18, 95% CI: 1.10–4.30, p = 0.022) and right perimeter (HR: 2.07, 95% CI: 1.06–4.02) were significantly associated with increased all-cause mortality in TB patients.
- Results support the feasibility of quantitatively assessing TB-related cardiac morphological alterations on routine CXRs.

---

## Repository Structure

```
cardiomorph_online_repo/
├── src/
│   ├── register_scans.py       # Affine registration of CXRs to a reference scan
│   ├── gen_visualisation.py    # Statistical map visualisation from atlas outputs
│   └── get_graph_features.py  # Extract CardioMorph graph/border features per patient
├── main.sh                     # End-to-end pipeline script (registration → atlas → features)
├── data/                       # Placeholder for input datasets (not distributed)
└── figure/                     # Output figures
```

---

## Pipeline

The full pipeline is orchestrated via [main.sh](main.sh) and consists of the following stages:

### 1. Segment scans
Cardiac regions are segmented from CXRs prior to registration. Segmentation outputs are expected in NIfTI format.

### 2. Register scans
Affine registration of each scan to a reference CXR using signed distance fields (SDFs):

```bash
python src/register_scans.py \
  --output_path "./Shenzhendataset/" \
  --input_path  "./Shenzhendataset/CXR_png/" \
  --scan_per_finding -1 \
  --region_index 122 \
  --ref_file_name CHNCXR_0001_0.png
```

### 3. Merge into 4D NIfTI
Registered SDF volumes are stacked into a 4D NIfTI file (`4D_sdf.nii.gz`) for group-level statistical analysis.

### 4. Generate atlas (FSL randomise)
Permutation-based group comparison using [FSL `randomise`](https://fsl.fmrib.ox.ac.uk/fsl/docs/#/statistics/randomise):

```bash
cd "./Shenzhendataset/fsl_122_Affine/"
randomise -i 4D_sdf.nii.gz -o diffPValue \
          -d design.mat -t design.con \
          -m template_sdf.nii -n 500 -T -x
```

Repeat for each cardiac region index (121, 122, 123, 125, 126).

### 5. Visualise statistical maps

```bash
python src/gen_visualisation.py "./Shenzhendataset/fsl_121_Affine" 0.99
```

### 6. Extract CardioMorph features

```bash
python src/get_graph_features.py \
  --dataset_name "Shenzhendataset" \
  --finding_col_name "finding" \
  --max_scans -1
```


## Dependencies

- Python 3.8+
- [FSL](https://fsl.fmrib.ox.ac.uk/) (for `randomise`)
- See individual scripts for Python package requirements

---

## Data

The datasets used in this study (Shenzhen, TBX11K, TB Portals, MIMIC) are publicly available from their respective sources and are not redistributed here. Place pre-processed data under `data/` following the structure expected by the pipeline scripts.

---

## Citation

If you use this code, please cite:

```bibtex
@article{singh2025cardiomorph,
  title   = {CardioMorph Atlas: A Statistical Approach to Evaluate Association
             between Pulmonary Tuberculosis and Cardiac Morphology from Chest X-rays},
  author  = {Singh, Amritpal and Azamat, Sena and Modanwal, Gourav and
             Mutha, Pushkar and Fu, Pingfu and Gandhi, Neel R. and
             Dhamdhere, Rohan and Lebowitz, Mendel and Al-Kindi, Sadeer and
             Aggarwal, Anurag and Xie, Yingda L. and Madabhushi, Anant},
  journal = {TODO: journal name},
  year    = {2025},
  doi     = {TODO: DOI}
}
```

---

## Authors

Amritpal Singh, Sena Azamat, Gourav Modanwal, Pushkar Mutha, Pingfu Fu, Neel R. Gandhi, Rohan Dhamdhere, Mendel Lebowitz, Sadeer Al-Kindi, Anurag Aggarwal, Yingda L. Xie, Anant Madabhushi
