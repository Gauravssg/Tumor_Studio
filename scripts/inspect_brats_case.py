
from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, CheckButtons
from matplotlib.colors import ListedColormap, BoundaryNorm

# Dataset configuration
PATIENT_ID = "BraTS-GLI-00000-000"

PATIENT_DIR = Path(
    r"C:\Users\gaura\Videos\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
    r"\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
    rf"\{PATIENT_ID}"
)

OUTPUT_DIR = Path("data/outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODALITIES = ["t1n", "t1c", "t2w", "t2f"]

# Load MRI volumes
images = {}

for modality in MODALITIES:
    path = PATIENT_DIR / f"{PATIENT_ID}-{modality}.nii.gz"
    images[modality] = nib.load(str(path)).get_fdata()

# Load segmentation
seg_path = PATIENT_DIR / f"{PATIENT_ID}-seg.nii.gz"
segmentation = nib.load(str(seg_path)).get_fdata()

# Validate dimensions
reference_shape = images["t1n"].shape

for name, volume in images.items():
    if volume.shape != reference_shape:
        raise ValueError(f"{name} dimensions do not match T1N")

if segmentation.shape != reference_shape:
    raise ValueError("Segmentation dimensions do not match T1N")

# Normalize each modality independently
def normalize_image(data):
    nonzero = data[data > 0]

    if nonzero.size == 0:
        return data

    low, high = np.percentile(nonzero, [1, 99])

    if high <= low:
        return data

    return np.clip((data - low) / (high - low), 0, 1)


normalized = {
    name: normalize_image(volume)
    for name, volume in images.items()
}

# Segmentation colors: labels 0, 1, 2, 3
tumor_cmap = ListedColormap([
    "black", "red", "lime", "yellow"
])
tumor_norm = BoundaryNorm(
    [-0.5, 0.5, 1.5, 2.5, 3.5],
    tumor_cmap.N
)

# Initial state
slice_index = 74
current_modality = "t1c"
overlay_enabled = True

# Figure layout
fig = plt.figure(figsize=(12, 8))
plt.subplots_adjust(
    left=0.25,
    bottom=0.20,
    right=0.95,
    top=0.88
)

ax_image = fig.add_axes([0.30, 0.30, 0.62, 0.55])

# Initial image
image_artist = ax_image.imshow(
    np.rot90(normalized[current_modality][:, :, slice_index]),
    cmap="gray"
)

overlay_artist = ax_image.imshow(
    np.ma.masked_where(
        np.rot90(segmentation[:, :, slice_index]) == 0,
        np.rot90(segmentation[:, :, slice_index])
    ),
    cmap=tumor_cmap,
    norm=tumor_norm,
    alpha=0.45,
    interpolation="nearest",
    visible=overlay_enabled
)

ax_image.axis("off")


def update_view():
    global image_artist, overlay_artist

    image_data = np.rot90(
        normalized[current_modality][:, :, slice_index]
    )

    seg_data = np.rot90(
        segmentation[:, :, slice_index]
    )

    image_artist.set_data(image_data)

    overlay_artist.set_data(
        np.ma.masked_where(seg_data == 0, seg_data)
    )

    overlay_artist.set_visible(overlay_enabled)

    ax_image.set_title(
        f"{PATIENT_ID} | {current_modality.upper()} | "
        f"Axial Slice {slice_index}"
    )

    fig.canvas.draw_idle()


# Slice slider
slider_ax = fig.add_axes([0.30, 0.12, 0.60, 0.035])

slice_slider = Slider(
    slider_ax,
    "Slice",
    0,
    reference_shape[2] - 1,
    valinit=slice_index,
    valstep=1
)


def on_slice_change(value):
    global slice_index
    slice_index = int(value)
    update_view()


slice_slider.on_changed(on_slice_change)

# Modality selector
modality_ax = fig.add_axes([0.04, 0.48, 0.16, 0.25])

modality_radio = RadioButtons(
    modality_ax,
    MODALITIES,
    active=1
)


def on_modality_change(label):
    global current_modality
    current_modality = label
    update_view()


modality_radio.on_clicked(on_modality_change)

# Segmentation toggle
overlay_ax = fig.add_axes([0.04, 0.30, 0.18, 0.12])

overlay_check = CheckButtons(
    overlay_ax,
    ["Tumor overlay"],
    [overlay_enabled]
)


def on_overlay_change(label):
    global overlay_enabled
    overlay_enabled = not overlay_enabled
    update_view()


overlay_check.on_clicked(on_overlay_change)

# Segmentation-only view
mask_ax = fig.add_axes([0.30, 0.01, 0.60, 0.07])
mask_button = plt.Button(mask_ax, "Show segmentation mask")


def show_mask(event):
    mask_figure, mask_plot = plt.subplots(figsize=(7, 7))

    mask_plot.imshow(
        np.rot90(segmentation[:, :, slice_index]),
        cmap=tumor_cmap,
        norm=tumor_norm,
        interpolation="nearest"
    )

    mask_plot.set_title(
        f"Segmentation Mask | Slice {slice_index}"
    )
    mask_plot.axis("off")
    mask_figure.tight_layout()
    mask_figure.show()


mask_button.on_clicked(show_mask)

# Initial title
ax_image.set_title(
    f"{PATIENT_ID} | {current_modality.upper()} | "
    f"Axial Slice {slice_index}"
)

print("Interactive MRI Viewer loaded.")
print("Patient:", PATIENT_ID)
print("Available modalities:", MODALITIES)
print("Total axial slices:", reference_shape[2])
print("Segmentation labels:", np.unique(segmentation))

plt.show()
