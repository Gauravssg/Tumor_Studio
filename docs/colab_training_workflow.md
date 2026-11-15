# Google Colab Training Workflow — Tumor Studio

## Overview

Model training for Tumor Studio is performed on Google Colab using cloud GPUs (T4 / A100) due to the high VRAM requirements of 3D medical image segmentation. Trained model weights are then exported and transferred to the local machine for CPU-based inference via the FastAPI backend.

## Workflow

### 1. Prepare Data
- Upload BraTS dataset to Google Drive.
- Mount Google Drive in Colab notebook.

### 2. Train Model
- Use MONAI transforms and data loaders for 3D volumetric patches.
- Train 3D UNet or Swin UNETR with Dice + Cross-Entropy loss.
- Monitor with Dice Score and Hausdorff Distance 95 metrics.

### 3. Export Weights
- Save best checkpoint as `.pt` (PyTorch) or `.onnx` (ONNX Runtime).
- Download weights from Colab to local `models/checkpoints/`.

### 4. Local Inference
- Load exported weights in FastAPI backend.
- Run single-sample inference on CPU (or local GPU if available).
- Generate segmentation mask and 3D surface mesh.

## Notebook Index

| Notebook | Purpose |
|----------|---------|
| `01_brats_data_exploration.ipynb` | Dataset inspection and visualization |
| `02_colab_gpu_training.ipynb` | Full training pipeline on Colab GPU |
| `03_model_evaluation.ipynb` | Validation metrics and qualitative results |
| `04_export_to_onnx.ipynb` | Model optimization and ONNX export |

*Detailed training instructions to be added when notebooks are developed.*
