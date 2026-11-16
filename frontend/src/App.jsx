
import { useEffect, useMemo, useState } from "react";
import { Canvas, useLoader } from "@react-three/fiber";
import { OrbitControls, Environment } from "@react-three/drei";
import { OBJLoader } from "three/examples/jsm/loaders/OBJLoader.js";
import * as THREE from "three";
import MriViewer from "./components/slice_viewer/MriViewer";
import "./App.css";

const MODEL_URLS = [
  "/models/BraTS-GLI-00000-000_label_1.obj",
  "/models/BraTS-GLI-00000-000_label_2.obj",
  "/models/BraTS-GLI-00000-000_label_3.obj",
];

const LABELS = [
  { id: 1, name: "Label 1", color: "#38bdf8" },
  { id: 2, name: "Label 2", color: "#a78bfa" },
  { id: 3, name: "Label 3", color: "#fbbf24" },
];

const DEFAULT_VISIBILITY = { 1: true, 2: true, 3: true };
const DEFAULT_OPACITY = { 1: 100, 2: 100, 3: 100 };

function TumorMeshes({ visibility, opacity }) {
  const loadedObjects = useLoader(OBJLoader, MODEL_URLS);

  const { objects, center } = useMemo(() => {
    const clones = loadedObjects.map((original, index) => {
      const clone = original.clone(true);

      clone.traverse((child) => {
        if (child.isMesh) {
          child.material = new THREE.MeshStandardMaterial({
            color: LABELS[index].color,
            roughness: 0.65,
            metalness: 0.05,
            side: THREE.DoubleSide,
            transparent: false,
            opacity: 1,
          });

          child.castShadow = true;
          child.receiveShadow = true;
        }
      });

      return clone;
    });

    const bounds = new THREE.Box3();
    clones.forEach((object) => bounds.expandByObject(object));

    return {
      objects: clones,
      center: bounds.getCenter(new THREE.Vector3()),
    };
  }, [loadedObjects]);

  useEffect(() => {
    objects.forEach((object, index) => {
      const labelId = index + 1;
      const alpha = (opacity[labelId] ?? 100) / 100;

      object.traverse((child) => {
        if (!child.isMesh || !child.material) return;

        const materials = Array.isArray(child.material)
          ? child.material
          : [child.material];

        materials.forEach((material) => {
          material.opacity = alpha;
          material.transparent = alpha < 1;
          material.depthWrite = alpha >= 1;
          material.needsUpdate = true;
        });
      });
    });
  }, [objects, opacity]);

  return (
    <group
      position={[
        -center.x * 0.035,
        -center.y * 0.035,
        -center.z * 0.035,
      ]}
      scale={0.035}
    >
      {objects.map((object, index) => {
        const labelId = index + 1;

        return visibility[labelId] ? (
          <primitive key={labelId} object={object} />
        ) : null;
      })}
    </group>
  );
}

function Scene({ visibility, opacity }) {
  return (
    <>
      <color attach="background" args={["#090d17"]} />
      <ambientLight intensity={1.2} />
      <directionalLight position={[4, 5, 7]} intensity={2.2} />
      <pointLight position={[-5, -3, 4]} intensity={1} color="#818cf8" />

      <TumorMeshes visibility={visibility} opacity={opacity} />

      <OrbitControls
        makeDefault
        enableDamping
        dampingFactor={0.08}
        minDistance={2}
        maxDistance={12}
      />

      <Environment preset="city" />
    </>
  );
}

export default function App() {
  const [activeView, setActiveView] = useState("3d");
  const [visibility, setVisibility] = useState(DEFAULT_VISIBILITY);
  const [opacity, setOpacity] = useState(DEFAULT_OPACITY);

  const toggleLabel = (id) => {
    setVisibility((current) => ({
      ...current,
      [id]: !current[id],
    }));
  };

  const updateOpacity = (id, value) => {
    setOpacity((current) => ({
      ...current,
      [id]: Number(value),
    }));
  };

  const resetLayers = () => {
    setVisibility({ ...DEFAULT_VISIBILITY });
    setOpacity({ ...DEFAULT_OPACITY });
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">T</div>

          <div>
            <h1>
              Tumor<span>Studio</span>
            </h1>
            <p>3D MEDICAL IMAGING PLATFORM</p>
          </div>
        </div>

        <div className="topbar-right">
          <span className="status-dot" />
          <span>LOCAL ENVIRONMENT</span>
          <div className="avatar">TS</div>
        </div>
      </header>

      <main className="workspace">
        <aside className="sidebar">
          <div className="section-heading">
            <span>WORKSPACE</span>
          </div>

          <div className="patient-card">
            <div className="patient-avatar">MRI</div>

            <div>
              <strong>Patient 00000</strong>
              <p>BraTS-GLI-00000-000</p>
            </div>
          </div>

          <div className="section-heading">
            <span>VISUALIZATION</span>
          </div>

          <div className="mode-switch">
            <button
              type="button"
              className={activeView === "2d" ? "active" : ""}
              onClick={() => setActiveView("2d")}
              aria-pressed={activeView === "2d"}
            >
              2D MRI
            </button>

            <button
              type="button"
              className={activeView === "3d" ? "active" : ""}
              onClick={() => setActiveView("3d")}
              aria-pressed={activeView === "3d"}
            >
              3D VIEW
            </button>
          </div>

          {activeView === "3d" && (
            <>
              <div className="section-heading">
                <span>SEGMENTATION LAYERS</span>
              </div>

              <div className="layer-list">
                {LABELS.map((label) => (
                  <div className="layer-row" key={label.id}>
                    <span
                      className="layer-color"
                      style={{ background: label.color }}
                    />

                    <div className="layer-info">
                      <strong>{label.name}</strong>
                      <small>Segmentation region</small>
                    </div>

                    <input
                      type="checkbox"
                      aria-label={`Show ${label.name}`}
                      checked={visibility[label.id]}
                      onChange={() => toggleLabel(label.id)}
                    />
                  </div>
                ))}
              </div>

              <div className="section-heading">
                <span>INDIVIDUAL LAYER OPACITY</span>
              </div>

              <div className="layer-opacity-list">
                {LABELS.map((label) => (
                  <div className="setting-block" key={label.id}>
                    <div className="setting-title">
                      <label htmlFor={`opacity-${label.id}`}>
                        <span
                          className="opacity-color-dot"
                          style={{ background: label.color }}
                        />
                        {label.name}
                      </label>

                      <span>{opacity[label.id]}%</span>
                    </div>

                    <input
                      id={`opacity-${label.id}`}
                      type="range"
                      min="0"
                      max="100"
                      step="5"
                      value={opacity[label.id]}
                      disabled={!visibility[label.id]}
                      onChange={(event) =>
                        updateOpacity(label.id, event.target.value)
                      }
                    />
                  </div>
                ))}
              </div>

              <button
                className="reset-button"
                type="button"
                onClick={resetLayers}
              >
                Reset all layers
              </button>
            </>
          )}

          <div className="sidebar-footer">
            <span className="online-indicator" />
            Tumor Studio v0.4
          </div>
        </aside>

        <section className="main-content">
          {activeView === "2d" ? (
            <MriViewer />
          ) : (
            <>
              <div className="page-heading">
                <div>
                  <p className="breadcrumb">WORKSPACE / 3D VIEWER</p>
                  <h2>3D Tumor Reconstruction</h2>
                  <p>Interactive segmentation visualization</p>
                </div>

                <span className="data-badge">GROUND-TRUTH MESH</span>
              </div>

              <div className="viewer-card">
                <div className="viewer-toolbar">
                  <div>
                    <strong>3D MODEL VIEWPORT</strong>
                    <p>Drag to rotate · Scroll to zoom · Right-drag to pan</p>
                  </div>

                  <span className="viewport-status">
                    ● MODEL READY
                  </span>
                </div>

                <div className="canvas-container">
                  <Canvas
                    camera={{
                      position: [0, 0, 5],
                      fov: 45,
                      near: 0.1,
                      far: 100,
                    }}
                    dpr={[1, 1.5]}
                    gl={{ antialias: true, alpha: false }}
                  >
                    <Scene
                      visibility={visibility}
                      opacity={opacity}
                    />
                  </Canvas>

                  <div className="viewport-label">
                    BRATS · GLI · 00000
                  </div>
                </div>

                <div className="viewer-footer">
                  <span>3D RECONSTRUCTION</span>
                  <span>OBJ FORMAT · THREE.JS</span>
                </div>
              </div>

              <div className="info-grid">
                <div className="info-card">
                  <span>DATASET</span>
                  <strong>BraTS 2023 GLI</strong>
                  <small>Training dataset</small>
                </div>

                <div className="info-card">
                  <span>MODALITIES</span>
                  <strong>4 MRI sequences</strong>
                  <small>T1N · T1C · T2W · T2F</small>
                </div>

                <div className="info-card">
                  <span>SEGMENTATION</span>
                  <strong>3 labels</strong>
                  <small>Original label values: 1, 2, 3</small>
                </div>

                <div className="info-card">
                  <span>RECONSTRUCTION</span>
                  <strong>Marching Cubes</strong>
                  <small>OBJ surface meshes</small>
                </div>
              </div>

              <footer className="main-footer">
                Tumor Studio · AI-Based 3D Brain Tumor Reconstruction and Segmentation
              </footer>
            </>
          )}
        </section>
      </main>
    </div>
  );
}