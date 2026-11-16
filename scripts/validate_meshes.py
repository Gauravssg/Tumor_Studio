
from pathlib import Path
import trimesh
import numpy as np

mesh_dir = Path("data/outputs/3d_meshes")

mesh_files = sorted(mesh_dir.glob("*.obj"))

if not mesh_files:
    raise FileNotFoundError(
        f"No OBJ files found in {mesh_dir.resolve()}"
    )

print("TUMOR STUDIO - MESH VALIDATION")
print("=" * 55)

for file_path in mesh_files:
    mesh = trimesh.load(file_path, force="mesh", process=False)

    print(f"\nFile: {file_path.name}")
    print("Vertices:", len(mesh.vertices))
    print("Faces:", len(mesh.faces))
    print("Bounds (mm):\n", mesh.bounds)
    print("Dimensions (mm):", mesh.extents)
    print("Surface area (mm²):", round(mesh.area, 2))
    print("Watertight:", mesh.is_watertight)
    print("Winding consistent:", mesh.is_winding_consistent)
    print("Valid faces:", bool(np.all(mesh.area_faces > 0)))

print("\nMesh validation completed.")
