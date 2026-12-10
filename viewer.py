import cv2
import numpy as np
from pathlib import Path
from preprocess import preprocess_images

IMAGE_DIR = Path("processed")
WINDOW = "Viewer"

STEPS = 14        # frames per transition (higher = slower, smoother)
BLUR_PEAK = 6    # max blur strength, reached mid-transition
BLUR_SHARPNESS = 12   # higher = blur is shorter and more concentrated

KEY_MAP = {
    2424832: "left", 2555904: "right",    # Windows arrows
    65361: "left",   65363: "right",      # Linux arrows
    ord("a"): "left", ord("d"): "right",  # fallback
    ord("r"): "refresh",
}


def load_images():
    files = sorted(IMAGE_DIR.glob("*.jpg"))
    images = [cv2.imread(str(f)) for f in files]
    images = [img for img in images if img is not None]

    if not images:
        return []

    # Make every photo the same size so they can be blended
    h, w = images[0].shape[:2]
    return [cv2.resize(img, (w, h)) for img in images]


def transition(cur, nxt):
    for i in range(1, STEPS + 1):
        t = i / STEPS
        frame = cv2.addWeighted(cur, 1 - t, nxt, t, 0)

        # Blur ramps up, peaks at the midpoint, then fades back to sharp
        sigma = BLUR_PEAK * np.sin(np.pi * t) ** BLUR_SHARPNESS
        if sigma > 0.5:
            frame = cv2.GaussianBlur(frame, (0, 0), sigma)

        cv2.imshow(WINDOW, frame)
        cv2.waitKey(15)


def label(img, text):
    out = img.copy()
    cv2.putText(out, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 255, 0), 2)
    return out


def view_panorama():
    images = load_images()

    if not images:
        print("No photos found in processed/. Run option 2 first.")
        return

    idx = 0
    print("Left/Right (or A/D): move | R: refresh photos | Q/Esc: quit")

    while True:
        n = len(images)
        cv2.imshow(WINDOW, label(images[idx], f"{idx + 1} / {n}"))
        key = cv2.waitKeyEx(30)

        if key in (ord("q"), 27):
            break
        if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
            break

        move = KEY_MAP.get(key)

        if move in ("left", "right"):
            step = 1 if move == "right" else -1
            nxt = (idx + step) % n          # wraps around
            transition(images[idx], images[nxt])
            idx = nxt

        elif move == "refresh":
            print("Refreshing from images/ ...")
            preprocess_images()
            new_images = load_images()
            if new_images:
                images = new_images
                idx = 0
            else:
                print("No photos found in images/, keeping the current set.")

    cv2.destroyAllWindows()


if __name__ == "__main__":
    view_panorama()