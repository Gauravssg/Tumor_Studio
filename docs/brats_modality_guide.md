# BraTS Modality Guide — Tumor Studio

## MRI Modalities in BraTS Dataset

| Modality | Full Name | Clinical Purpose |
|----------|-----------|-----------------|
| **T1** | T1-weighted | Anatomical structure, gray/white matter contrast |
| **T1ce** | T1-weighted Contrast-Enhanced | Highlights enhancing tumor regions with gadolinium contrast agent |
| **T2** | T2-weighted | Visualizes edema and fluid-filled regions |
| **FLAIR** | Fluid-Attenuated Inversion Recovery | Suppresses CSF signal to highlight periventricular lesions and edema |

## Tumor Sub-Region Labels

| Label Value | Sub-Region | Abbreviation | Description |
|:-----------:|-----------|:------------:|-------------|
| 1 | Necrotic / Non-Enhancing Tumor Core | NCR/NET | Dead tissue and non-enhancing solid tumor |
| 2 | Peritumoral Edema | ED | Swelling surrounding the tumor |
| 4 | GD-Enhancing Tumor | ET | Actively growing, contrast-enhancing tumor |

## Evaluation Regions

| Region | Composition | Clinical Significance |
|--------|------------|----------------------|
| **Whole Tumor (WT)** | Labels 1 + 2 + 4 | Total visible tumor extent |
| **Tumor Core (TC)** | Labels 1 + 4 | Solid tumor mass without edema |
| **Enhancing Tumor (ET)** | Label 4 only | Most aggressive, actively growing component |

## File Naming Convention (BraTS 2023)

```
BraTS-GLI-00001-000/
├── BraTS-GLI-00001-000-t1n.nii.gz      # T1
├── BraTS-GLI-00001-000-t1c.nii.gz      # T1ce
├── BraTS-GLI-00001-000-t2w.nii.gz      # T2
├── BraTS-GLI-00001-000-t2f.nii.gz      # FLAIR
└── BraTS-GLI-00001-000-seg.nii.gz      # Ground truth segmentation
```

*Detailed modality analysis to be added during data exploration phase.*
