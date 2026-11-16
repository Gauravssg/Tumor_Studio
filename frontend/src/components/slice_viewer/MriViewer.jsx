
import { useEffect, useMemo, useState } from "react";
import "./MriViewer.css";

const API_BASE = "http://127.0.0.1:8000/api/v1";

const PATIENT_ID = "BraTS-GLI-00000-000";

const MODALITIES = [
  { value: "t1n", label: "T1N · Native T1" },
  { value: "t1c", label: "T1C · Contrast T1" },
  { value: "t2w", label: "T2W · T2 Weighted" },
  { value: "t2f", label: "T2F · FLAIR" },
];

const PLANES = [
  { value: "axial", label: "Axial" },
  { value: "coronal", label: "Coronal" },
  { value: "sagittal", label: "Sagittal" },
];

function MriViewer() {
  const [modality, setModality] = useState("t1c");
  const [plane, setPlane] = useState("axial");
  const [sliceIndex, setSliceIndex] = useState(74);
  const [overlay, setOverlay] = useState(true);

  const [metadata, setMetadata] = useState(null);
  const [metadataError, setMetadataError] = useState("");
  const [metadataLoading, setMetadataLoading] = useState(true);

  const [imageLoading, setImageLoading] = useState(true);
  const [imageError, setImageError] = useState("");

  // Load patient metadata from FastAPI
  useEffect(() => {
    const controller = new AbortController();

    async function loadMetadata() {
      try {
        setMetadataLoading(true);
        setMetadataError("");

        const response = await fetch(
          `${API_BASE}/patients/${PATIENT_ID}/metadata`,
          { signal: controller.signal }
        );

        if (!response.ok) {
          throw new Error(`Metadata request failed: ${response.status}`);
        }

        const data = await response.json();
        setMetadata(data);
      } catch (error) {
        if (error.name !== "AbortError") {
          setMetadataError(error.message);
        }
      } finally {
        if (!controller.signal.aborted) {
          setMetadataLoading(false);
        }
      }
    }

    loadMetadata();

    return () => controller.abort();
  }, []);

  // Calculate maximum slice index for selected plane
  const maxSlice = useMemo(() => {
    if (!metadata?.modalities?.[modality]?.shape) {
      return plane === "axial" ? 154 : 239;
    }

    const shape = metadata.modalities[modality].shape;

    if (plane === "axial") return shape[2] - 1;
    if (plane === "coronal") return shape[1] - 1;

    return shape[0] - 1;
  }, [metadata, modality, plane]);

  // Adjust slice index when changing orientation
  useEffect(() => {
    setSliceIndex(Math.floor(maxSlice / 2));
  }, [maxSlice]);

  // Build API image URL
  const imageUrl = useMemo(() => {
    const params = new URLSearchParams({
      modality,
      plane,
      index: String(sliceIndex),
      overlay: String(overlay),
    });

    return `${API_BASE}/patients/${PATIENT_ID}/slice?${params.toString()}`;
  }, [modality, plane, sliceIndex, overlay]);

  const handleImageLoad = () => {
    setImageLoading(false);
    setImageError("");
  };

  const handleImageError = () => {
    setImageLoading(false);
    setImageError(
      "Unable to load MRI image. Check that the FastAPI backend is running."
    );
  };

  return (
    <section className="mri-viewer">

      {/* HEADER */}
      <div className="mri-header">
        <div>
          <p className="mri-breadcrumb">
            WORKSPACE / MRI VIEWER
          </p>

          <h2>2D MRI Slice Viewer</h2>

          <p>
            Multimodal brain MRI and ground-truth segmentation
          </p>
        </div>

        <span className="mri-status">
          <span className="mri-status-dot" />
          {metadata ? "DATA CONNECTED" : "CONNECTING"}
        </span>
      </div>

      {/* CONTROLS */}
      <div className="mri-controls">

        <div className="mri-control">
          <label htmlFor="mri-modality">MRI MODALITY</label>

          <select
            id="mri-modality"
            value={modality}
            onChange={(event) => {
              setModality(event.target.value);
              setImageLoading(true);
            }}
          >
            {MODALITIES.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>
        </div>

        <div className="mri-control">
          <label htmlFor="mri-plane">VIEW ORIENTATION</label>

          <select
            id="mri-plane"
            value={plane}
            onChange={(event) => {
              setPlane(event.target.value);
              setImageLoading(true);
            }}
          >
            {PLANES.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>
        </div>

        <label className="mri-overlay-toggle">
          <input
            type="checkbox"
            checked={overlay}
            onChange={(event) => {
              setOverlay(event.target.checked);
              setImageLoading(true);
            }}
          />

          <span>Segmentation overlay</span>
        </label>

      </div>

      {/* MRI IMAGE */}
      <div className="mri-image-card">

        <div className="mri-image-toolbar">
          <div>
            <strong>
              {modality.toUpperCase()} / {plane.toUpperCase()}
            </strong>

            <p>
              Patient: {PATIENT_ID}
            </p>
          </div>

          <span>
            SLICE {sliceIndex} / {maxSlice}
          </span>
        </div>

        <div className="mri-image-container">

          {metadataLoading && (
            <div className="mri-message">
              Loading patient metadata...
            </div>
          )}

          {metadataError && (
            <div className="mri-error">
              {metadataError}
            </div>
          )}

          {!metadataLoading && !metadataError && (
            <>
              {imageLoading && (
                <div className="mri-message">
                  Loading MRI slice...
                </div>
              )}

              {imageError ? (
                <div className="mri-error">
                  {imageError}
                </div>
              ) : (
                <img
                  key={imageUrl}
                  src={imageUrl}
                  alt={`${modality.toUpperCase()} ${plane} MRI slice ${sliceIndex}`}
                  className="mri-image"
                  onLoad={handleImageLoad}
                  onError={handleImageError}
                  style={{
                    display: imageLoading ? "none" : "block",
                  }}
                />
              )}
            </>
          )}

        </div>

        <div className="mri-image-footer">
          <span>BRATS 2023 GLI</span>
          <span>GROUND-TRUTH SEGMENTATION</span>
        </div>

      </div>

      {/* SLICE NAVIGATION */}
      <div className="mri-navigation">

        <div className="mri-navigation-heading">
          <label htmlFor="mri-slice-slider">
            SLICE NAVIGATION
          </label>

          <strong>
            {sliceIndex} / {maxSlice}
          </strong>
        </div>

        <input
          id="mri-slice-slider"
          type="range"
          min="0"
          max={maxSlice}
          value={Math.min(sliceIndex, maxSlice)}
          onChange={(event) => {
            setSliceIndex(Number(event.target.value));
            setImageLoading(true);
          }}
        />

        <div className="mri-navigation-actions">

          <button
            type="button"
            disabled={sliceIndex === 0}
            onClick={() => {
              setSliceIndex((value) => Math.max(0, value - 1));
              setImageLoading(true);
            }}
          >
            Previous slice
          </button>

          <button
            type="button"
            onClick={() => {
              setSliceIndex(Math.floor(maxSlice / 2));
              setImageLoading(true);
            }}
          >
            Middle slice
          </button>

          <button
            type="button"
            disabled={sliceIndex >= maxSlice}
            onClick={() => {
              setSliceIndex((value) => Math.min(maxSlice, value + 1));
              setImageLoading(true);
            }}
          >
            Next slice
          </button>

        </div>

      </div>

      {/* LEGEND */}
      <div className="mri-legend">

        <strong>SEGMENTATION LEGEND</strong>

        <div>
          <span className="legend-item">
            <i style={{ background: "#38bdf8" }} />
            Label 1
          </span>

          <span className="legend-item">
            <i style={{ background: "#a78bfa" }} />
            Label 2
          </span>

          <span className="legend-item">
            <i style={{ background: "#fbbf24" }} />
            Label 3
          </span>
        </div>

      </div>

      {/* METADATA */}
      {metadata && (
        <div className="mri-metadata">
          <span>Volume: 240 × 240 × 155</span>
          <span>Voxel spacing: 1 × 1 × 1 mm</span>
          <span>Patient: {PATIENT_ID}</span>
        </div>
      )}

    </section>
  );
}

export default MriViewer;
