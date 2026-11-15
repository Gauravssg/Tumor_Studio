# Architecture — Tumor Studio

## System Architecture

```
NIfTI Upload → FastAPI Backend → Preprocessing (SimpleITK) → Model Inference (PyTorch/MONAI)
    → Segmentation Mask → Marching Cubes (scikit-image) → 3D Mesh (GLTF/OBJ)
    → React Frontend → Three.js 3D Viewer
```

## Data Flow

1. **Upload:** User uploads `.nii.gz` MRI scan via React drag-and-drop interface.
2. **Preprocessing:** Backend normalizes intensity, resamples spacing, and extracts modality channels.
3. **Inference:** Pre-trained 3D segmentation model produces voxel-wise tumor labels.
4. **Reconstruction:** Marching Cubes algorithm converts 3D label volume into surface mesh.
5. **Visualization:** Three.js renders the 3D brain and tumor mesh with interactive controls.

## Component Details

*To be completed during development.*
