
from pathlib import Path
import nibabel as nib
import numpy as np
from scipy import ndimage

PATIENT_ID = "BraTS-GLI-00000-000"

SEG_PATH = Path(
    r"C:\Users\gaura\Videos\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
    r"\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
    rf"\{PATIENT_ID}\{PATIENT_ID}-seg.nii.gz"
)

seg = np.asanyarray(nib.load(str(SEG_PATH)).dataobj)

structure = np.ones((3, 3, 3), dtype=np.uint8)

thresholds = [1, 5, 10, 25, 50, 100]

for label in [1, 2, 3]:
    mask = seg == label
    components, count = ndimage.label(mask, structure=structure)
    sizes = np.bincount(components.ravel())[1:]

    print(f"\nLABEL {label}")
    print("Original voxels:", int(mask.sum()))
    print("Components:", count)

    for threshold in thresholds:
        retained = sizes[sizes >= threshold].sum()
        removed = int(mask.sum() - retained)

        print(
            f"Threshold >= {threshold:3d} voxels | "
            f"Retained: {retained:6d} | "
            f"Removed: {removed:6d} | "
            f"Retention: {100 * retained / mask.sum():.3f}%"
        )
