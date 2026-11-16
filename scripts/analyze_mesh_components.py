
from pathlib import Path
import trimesh

mesh_path = Path(
    "data/outputs/3d_meshes/"
    "BraTS-GLI-00000-000_label_2.obj"
)

mesh = trimesh.load(
    mesh_path,
    force="mesh",
    process=False
)

components = mesh.split(only_watertight=False)

components = sorted(
    components,
    key=lambda item: len(item.faces),
    reverse=True
)

print("LABEL 2 COMPONENT ANALYSIS")
print("=" * 55)

total_faces = sum(len(c.faces) for c in components)

for index, component in enumerate(components[:20], start=1):
    percentage = len(component.faces) / total_faces * 100

    print(
        f"Component {index}: "
        f"Vertices={len(component.vertices)}, "
        f"Faces={len(component.faces)}, "
        f"Area={component.area:.2f} mm2, "
        f"Watertight={component.is_watertight}, "
        f"Face share={percentage:.3f}%"
    )

print("\nTotal components:", len(components))
print("Total faces:", total_faces)
print("Components omitted from display:", max(0, len(components) - 20))
