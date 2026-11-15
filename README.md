# Tumor Studio

**AI-Based 3D Brain Tumor Reconstruction and Segmentation**

---

## Overview

Tumor Studio is a full-stack application for automated 3D brain tumor segmentation and reconstruction from multi-modal MRI scans. It processes NIfTI neuroimaging data through deep learning models trained on the BraTS (Brain Tumor Segmentation) challenge dataset, generating interactive 3D surface meshes for clinical visualization.

## Architecture

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React + Vite + Three.js + Tailwind CSS | Interactive 3D tumor viewer, multi-planar slice inspector, upload interface |
| **Backend** | FastAPI + Uvicorn | REST API for file upload, inference, slice extraction, mesh serving |
| **ML Pipeline** | PyTorch + MONAI | 3D UNet / Swin UNETR segmentation models |
| **Medical Imaging** | NiBabel + SimpleITK + scikit-image | NIfTI loading, preprocessing, Marching Cubes 3D reconstruction |
| **Training** | Google Colab (GPU) | Cloud-based model training with A100/T4 GPUs |

## Project Structure

```
Tumor_Studio/
├── backend/          # FastAPI backend service
├── frontend/         # React + Three.js frontend
├── data/             # Medical datasets (Git-ignored)
├── models/           # Model configs and checkpoints (weights Git-ignored)
├── notebooks/        # Google Colab training notebooks
├── scripts/          # Automation and utility scripts
├── tests/            # Automated test suite
└── docs/             # Project documentation
```

## Environment

- **OS:** Windows 11
- **Python:** 3.13.16 (virtual environment: `.venv`)
- **Node.js:** v24.21.0
- **PyTorch:** 2.15.0 (CPU — local inference)
- **GPU Training:** Google Colab

## BraTS Dataset

This project uses the BraTS (Brain Tumor Segmentation) challenge dataset. Dataset files are **not included** in this repository due to size and licensing constraints. Place your BraTS data in `data/raw/`.

**Modalities:** T1, T1ce (contrast-enhanced), T2, FLAIR  
**Segmentation Labels:**
- **Label 1** — Necrotic / Non-Enhancing Tumor Core (NCR/NET)
- **Label 2** — Peritumoral Edema (ED)
- **Label 4** — GD-Enhancing Tumor (ET)

## Getting Started

```bash
# Clone the repository
git clone https://github.com/<your-username>/Tumor_Studio.git
cd Tumor_Studio

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows

# Step 1 — Install PyTorch (CPU) from the official PyTorch wheel index
python -m pip install torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu

# Step 2 — Install remaining dependencies
pip install -r requirements.txt
```

## License

This project is for academic and research purposes.
