# CS450 – Image Reconstruction and Stitching

## Project Overview

This project implements a simplified image reconstruction and stitching pipeline inspired by the SIGGRAPH 2025 paper *On-the-fly Reconstruction for Large-Scale Novel View Synthesis from Unposed Images*.

The program captures, imports, preprocesses, aligns, and stitches multiple 2D photographs into a combined image. It also provides an interactive viewer with smooth transitions between captured viewpoints to simulate movement within a scene.

## Team Contributions

### Thao Nguyen
- Camera capture and image importing.
- Automatic image naming and organization.
- Image resizing and preprocessing.
- Preparation of experimental image datasets.

### Jacob Zastera
- SIFT feature detection and matching.
- RANSAC-based homography estimation.
- Perspective transformation and image alignment.
- Sequential image stitching.
- Seam blending and automatic border cropping.

### Zenas Ortega
- Interactive viewpoint navigation.
- Smooth transitions between consecutive photographs.
- Crossfade blending and Gaussian blur during transitions.
- Keyboard controls and viewpoint counter.
- Integration of the interactive viewer into the main program.

## Technologies

- Python
- OpenCV
- NumPy
- SIFT
- RANSAC
- Homography transformation
- Crossfade blending
- Gaussian blur

## Installation

Clone the repository:

```bash
git clone https://github.com/ZenasOrtega/Computer_Graphics.git
cd Computer_Graphics
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the main program:

```bash
python main.py
```

Available options:

| Option | Function |
|---|---|
| 1 | Capture photographs |
| 2 | Preprocess photographs |
| 3 | Detect and match features |
| 4 | Align images |
| 5 | Stitch images |
| 6 | Run full processing pipeline |
| 7 | View panorama |
| 0 | Exit |

Users can also manually import JPG, JPEG, or PNG photographs into the `images/` directory.

For better stitching results, photographs should have substantial overlap, consistent lighting, and minimal camera movement between consecutive views.

## Camera Controls

| Key | Action |
|---|---|
| Space | Capture a photograph |
| Q | Close the camera |

## Interactive Viewer

Select option 7 from the main menu after preprocessing the photographs.

The viewer loads the ordered photographs from the `processed/` directory and allows users to navigate between captured viewpoints.

Transitions use 14 intermediate frames with crossfade blending and Gaussian blur to simulate smooth movement.

| Key | Action |
|---|---|
| A | Previous viewpoint |
| D | Next viewpoint |
| Left Arrow | Previous viewpoint |
| Right Arrow | Next viewpoint |
| R | Refresh and preprocess photographs |
| Q / Esc | Close the viewer |

MacOS users should use A and D for reliable keyboard navigation.

## Project Structure

```text
Computer_Graphics/
├── capture.py
├── preprocess.py
├── stitch.py
├── viewer.py
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── images/
├── processed/
└── output/
```

## Processing Pipeline

1. Capture or import multiple photographs.
2. Resize and organize the photographs.
3. Detect SIFT keypoints and descriptors.
4. Match features between consecutive images.
5. Estimate homography matrices using RANSAC.
6. Apply perspective transformations.
7. Stitch and blend overlapping images.
8. Crop unused black borders.
9. Navigate between processed viewpoints using the interactive viewer.

## Experimental Results

The final stitching experiment successfully combined five photographs of a stuffed pillow.

| Metric | Result |
|---|---:|
| Input photographs | 5 |
| Successfully processed photographs | 5 |
| Successfully stitched photographs | 5 |
| Total feature matches | 581 |
| Total RANSAC inliers | 293 |
| Automatic border removal | Successful |
| Interactive viewpoint navigation | Successful |
| MacOS execution | Successful |

### Feature Matching Results

| Image Pair | Good Matches | RANSAC Inliers | Inlier Ratio |
|---|---:|---:|---:|
| Image 1–2 | 170 | 76 | 44.71% |
| Image 2–3 | 133 | 56 | 42.11% |
| Image 3–4 | 94 | 33 | 35.11% |
| Image 4–5 | 184 | 128 | 69.57% |

## Generated Outputs

- `matches_*.jpg`: Feature matching visualizations.
- `aligned_*.jpg`: Perspective-aligned photographs.
- `stitched_result.jpg`: Full stitched image.
- `stitched_cropped.jpg`: Cropped image without unused black borders.

### Final Stitched Result

![Final stitched result](output/stitched_cropped.jpg)

## Limitations

- Large viewpoint changes can cause alignment failures.
- Parallax can introduce ghosting and geometric distortion.
- Seam blending reduces visible artifacts but does not completely eliminate misalignment.
- Automatic cropping may remove some valid image content.
- The interactive viewer transitions between existing photographs rather than rendering new viewpoints from reconstructed geometry.
- The current implementation performs simplified 2D image stitching and simulated viewpoint navigation rather than full 3D reconstruction or Gaussian Splatting.

## Future Work

- Improve image alignment and seam optimization.
- Reduce ghosting caused by parallax.
- Implement camera pose estimation and depth reconstruction.
- Explore 3D Gaussian Splatting.
- Generate novel viewpoints using reconstructed 3D geometry.

## Reference

Meuleman et al. (2025). *On-the-fly Reconstruction for Large-Scale Novel View Synthesis from Unposed Images*. SIGGRAPH 2025.

https://repo-sam.inria.fr/nerphys/on-the-fly-nvs/