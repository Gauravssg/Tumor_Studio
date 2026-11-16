
from functools import lru_cache
from pathlib import Path
import re
from io import BytesIO

import nibabel as nib
import numpy as np
from PIL import Image
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DATASET_ROOT = Path(
    r"C:\Users\gaura\Videos\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
) / "ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"

MODALITIES = {
    "t1n": "t1n",
    "t1c": "t1c",
    "t2w": "t2w",
    "t2f": "t2f",
}

SEGMENTATION_SUFFIX = "seg"

LABEL_COLORS = {
    1: (56, 189, 248),   # Cyan
    2: (167, 139, 250),  # Purple
    3: (251, 191, 36),   # Yellow
}

app = FastAPI(
    title="Tumor Studio MRI API",
    description="BraTS MRI slice and segmentation API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# DATASET ACCESS
# --------------------------------------------------

def get_patient_directory(patient_id: str) -> Path:
    if not re.fullmatch(r"BraTS-GLI-\d{5}-\d{3}", patient_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid BraTS patient ID",
        )

    patient_dir = DATASET_ROOT / patient_id

    if not patient_dir.is_dir():
        raise HTTPException(
            status_code=404,
            detail=f"Patient not found: {patient_id}",
        )

    return patient_dir


@lru_cache(maxsize=10)
def load_volume(patient_id: str, modality: str):
    if modality not in MODALITIES and modality != "seg":
        raise HTTPException(
            status_code=400,
            detail="Unsupported modality",
        )

    patient_dir = get_patient_directory(patient_id)
    suffix = MODALITIES.get(modality, SEGMENTATION_SUFFIX)

    file_path = patient_dir / f"{patient_id}-{suffix}.nii.gz"

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"File not found: {file_path.name}",
        )

    try:
        nii = nib.load(str(file_path))
        volume = np.asanyarray(nii.dataobj)

        return volume, nii.affine, nii.header.get_zooms()[:3]

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to read NIfTI file: {exc}",
        )


# --------------------------------------------------
# SLICE EXTRACTION
# --------------------------------------------------

def extract_slice(volume, plane: str, index: int):
    if plane == "axial":
        max_index = volume.shape[2] - 1
        if not 0 <= index <= max_index:
            raise HTTPException(400, f"Axial index must be 0 to {max_index}")
        image_slice = volume[:, :, index].T

    elif plane == "coronal":
        max_index = volume.shape[1] - 1
        if not 0 <= index <= max_index:
            raise HTTPException(400, f"Coronal index must be 0 to {max_index}")
        image_slice = volume[:, index, :].T

    elif plane == "sagittal":
        max_index = volume.shape[0] - 1
        if not 0 <= index <= max_index:
            raise HTTPException(400, f"Sagittal index must be 0 to {max_index}")
        image_slice = volume[index, :, :].T

    else:
        raise HTTPException(
            status_code=400,
            detail="Plane must be axial, coronal, or sagittal",
        )

    return image_slice, max_index


# --------------------------------------------------
# IMAGE NORMALIZATION
# --------------------------------------------------

def normalize_mri(image_slice):
    image = image_slice.astype(np.float32)

    nonzero = image[image > 0]

    if nonzero.size == 0:
        return np.zeros(image.shape, dtype=np.uint8)

    low, high = np.percentile(nonzero, [1, 99])

    if high <= low:
        return np.zeros(image.shape, dtype=np.uint8)

    image = np.clip(image, low, high)
    image = (image - low) / (high - low)

    image[image_slice <= 0] = 0

    return (image * 255).astype(np.uint8)


# --------------------------------------------------
# PNG GENERATION
# --------------------------------------------------

def create_png(mri_slice, segmentation_slice=None):
    grayscale = normalize_mri(mri_slice)

    rgb = np.stack(
        [grayscale, grayscale, grayscale],
        axis=-1,
    ).astype(np.float32)

    if segmentation_slice is not None:
        for label, color in LABEL_COLORS.items():
            mask = segmentation_slice == label

            if np.any(mask):
                color_array = np.array(color, dtype=np.float32)

                rgb[mask] = (
                    rgb[mask] * 0.35
                    + color_array * 0.65
                )

    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    output = BytesIO()
    Image.fromarray(rgb, mode="RGB").save(output, format="PNG")
    output.seek(0)

    return output


# --------------------------------------------------
# API ENDPOINTS
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "application": "Tumor Studio MRI API",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "dataset_directory_exists": DATASET_ROOT.is_dir(),
        "dataset_root": str(DATASET_ROOT),
    }


@app.get("/api/v1/patients/{patient_id}/metadata")
def patient_metadata(patient_id: str):
    patient_dir = get_patient_directory(patient_id)

    result = {}

    for modality in ["t1n", "t1c", "t2w", "t2f", "seg"]:
        volume, affine, spacing = load_volume(patient_id, modality)

        result[modality] = {
            "shape": list(volume.shape),
            "voxel_spacing": [float(x) for x in spacing],
            "data_type": str(volume.dtype),
        }

    return {
        "patient_id": patient_id,
        "modalities": result,
        "available_files": [
            file.name for file in patient_dir.glob("*.nii.gz")
        ],
    }


@app.get("/api/v1/patients/{patient_id}/slice")
def get_mri_slice(
    patient_id: str,
    modality: str = Query("t1c"),
    plane: str = Query("axial"),
    index: int = Query(74, ge=0),
    overlay: bool = Query(True),
):
    modality = modality.lower()
    plane = plane.lower()

    if modality not in MODALITIES:
        raise HTTPException(
            status_code=400,
            detail="Modality must be t1n, t1c, t2w, or t2f",
        )

    mri_volume, mri_affine, mri_spacing = load_volume(
        patient_id,
        modality,
    )

    mri_slice, max_index = extract_slice(
        mri_volume,
        plane,
        index,
    )

    segmentation_slice = None

    if overlay:
        seg_volume, seg_affine, seg_spacing = load_volume(
            patient_id,
            "seg",
        )

        if (
            mri_volume.shape != seg_volume.shape
            or not np.allclose(mri_affine, seg_affine)
        ):
            raise HTTPException(
                status_code=500,
                detail="MRI and segmentation geometry do not match",
            )

        segmentation_slice, _ = extract_slice(
            seg_volume,
            plane,
            index,
        )

    png = create_png(
        mri_slice,
        segmentation_slice,
    )

    return StreamingResponse(
        png,
        media_type="image/png",
        headers={
            "X-Patient-ID": patient_id,
            "X-Modality": modality,
            "X-Plane": plane,
            "X-Slice-Index": str(index),
            "X-Max-Slice-Index": str(max_index),
            "X-Overlay": str(overlay).lower(),
        },
    )
