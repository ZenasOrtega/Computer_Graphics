# CS450 – Image Reconstruction and Stitching

## Project Overview

This project implements a simplified image reconstruction and stitching pipeline inspired by the SIGGRAPH 2025 paper *On-the-fly Reconstruction for Large-Scale Novel View Synthesis from Unposed Images*.

The program captures, imports, preprocesses, aligns, and stitches multiple 2D photographs into a combined image.

## Team Contributions

### Thao Nguyen
- Camera capture and image importing.
- Automatic image naming and organization.
- Image resizing and preprocessing.

### Jacob Zastera
- SIFT feature detection and matching.
- RANSAC-based homography estimation.
- Perspective transformation and image alignment.
- Sequential image stitching.
- Seam blending and automatic border cropping.

## Technologies

- Python
- OpenCV
- NumPy

## Installation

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

1. Capture photographs
2. Preprocess photographs
3. Detect and match features
4. Align images
5. Stitch images
6. Run full processing pipeline
0. Exit

Users can also manually import JPG or PNG photographs into the `images/` directory.

## Project Structure

```text
Computer_Graphics/
├── capture.py
├── preprocess.py
├── stitch.py
├── main.py
├── requirements.txt
├── README.md
├── images/
├── processed/
└── output/
```

## Experimental Results

The final experiment successfully stitched five photographs