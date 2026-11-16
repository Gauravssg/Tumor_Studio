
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

segmentation = np.asanyarray(
    nib.load(str(SEG_PATH)).dataobj
)

# 26-connectivity: face, edge and corner neighbours
structure = np.ones((3, 3, 3), dtype=np.uint8)

print("ORIGINAL SEGMENTATION CONNECTIVITY")
print("=" * 55)

for label_value in [1, 2, 3]:

    mask = segmentation == label_value

    components, count = ndimage.label(
        mask,
        structure=structure
    )

    sizes = np.bincount(components.ravel())[1:]
    sorted_sizes = np.sort(sizes)[::-1]

    print(f"\nLabel {label_value}")
    print("Total voxels:", int(mask.sum()))
    print("Connected components:", count)
    print("Largest 10 component sizes:", sorted_sizes[:10].tolist())

    if len(sorted_sizes):
        print(
            "Largest component voxel share:",
            round(100 * sorted_sizes[0] / mask.sum(), 2),
            "%"
        )

print("\nAnalysis completed. Original segmentation unchanged.")
