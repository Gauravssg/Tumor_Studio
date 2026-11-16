
import trimesh
from pathlib import Path

file_path = Path(
    "data/outputs/3d_meshes/"
    "BraTS-GLI-00000-000_label_2.obj"
)

mesh = trimesh.load(file_path, force="mesh", process=False)

print("LABEL 2 DEFECT INSPECTION")
print("=" * 40)

print("Watertight:", mesh.is_watertight)
print("Euler number:", mesh.euler_number)
print("Connected components:", len(mesh.split(only_watertight=False)))
print("Boundary edges:", len(mesh.edges_boundary) if hasattr(mesh, "edges_boundary") else "Use face adjacency analysis")

components = mesh.split(only_watertight=False)

for index, component in enumerate(components):
    print(
        f"Component {index + 1}: "
        f"{len(component.vertices)} vertices, "
        f"{len(component.faces)} faces, "
        f"watertight={component.is_watertight}"
    )
