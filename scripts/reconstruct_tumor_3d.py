
from pathlib import Path

import nibabel as nib
import numpy as np
from skimage.measure import marching_cubes, mesh_surface_area


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PATIENT_ID = "BraTS-GLI-00000-000"

PATIENT_DIR = Path(
    r"C:\Users\gaura\Videos\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
    r"\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
    rf"\{PATIENT_ID}"
)

OUTPUT_DIR = Path("data/outputs/3d_meshes")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SEGMENTATION_FILE = PATIENT_DIR / f"{PATIENT_ID}-seg.nii.gz"


# --------------------------------------------------
# LOAD SEGMENTATION
# --------------------------------------------------

print("Loading segmentation...")

seg_img = nib.load(str(SEGMENTATION_FILE))
segmentation = np.asanyarray(seg_img.dataobj)

affine = seg_img.affine
voxel_volume = abs(np.linalg.det(affine[:3, :3]))

print("Patient:", PATIENT_ID)
print("Volume shape:", segmentation.shape)
print("Voxel volume (mm3):", voxel_volume)


# --------------------------------------------------
# EXPORT OBJ MESH
# --------------------------------------------------

def export_obj(filename, vertices, faces):
    """Export a triangular mesh in OBJ format."""

    with open(filename, "w", encoding="utf-8") as file:
        file.write("# Tumor Studio 3D reconstruction\n")

        for vertex in vertices:
            file.write(
                f"v {vertex[0]:.6f} "
                f"{vertex[1]:.6f} "
                f"{vertex[2]:.6f}\n"
            )

        for face in faces:
            file.write(
                f"f {face[0] + 1} "
                f"{face[1] + 1} "
                f"{face[2] + 1}\n"
            )


# --------------------------------------------------
# RECONSTRUCT EACH LABEL
# --------------------------------------------------

labels = np.unique(segmentation)
print("\nFound labels:", labels)

for label in labels:
    if label == 0:
        continue

    print(f"\nProcessing label {int(label)}...")

    binary_mask = segmentation == label
    voxel_count = int(np.count_nonzero(binary_mask))

    if voxel_count < 10:
        print("Skipping: insufficient voxels")
        continue

    # Marching Cubes in voxel coordinates
    vertices_voxel, faces, normals, values = marching_cubes(
        binary_mask.astype(np.uint8),
        level=0.5
    )

    # Convert voxel coordinates to physical world coordinates
    vertices_world = nib.affines.apply_affine(
        affine,
        vertices_voxel
    )

    # Calculate surface area in mm2
    surface_area = mesh_surface_area(
        vertices_world,
        faces
    )

    # Calculate volume from segmentation voxels
    physical_volume = voxel_count * voxel_volume

    output_file = OUTPUT_DIR / (
        f"{PATIENT_ID}_label_{int(label)}.obj"
    )

    export_obj(output_file, vertices_world, faces)

    print("Voxel count:", voxel_count)
    print("Physical volume (mm3):", round(physical_volume, 2))
    print("Surface area (mm2):", round(float(surface_area), 2))
    print("Mesh vertices:", len(vertices_world))
    print("Mesh faces:", len(faces))
    print("Exported:", output_file.resolve())


print("\n3D reconstruction completed.")
