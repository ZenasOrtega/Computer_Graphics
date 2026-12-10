import cv2
from pathlib import Path

IMAGE_DIR = Path("images")
IMAGE_DIR.mkdir(exist_ok=True)


def capture_images():
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Cannot access camera.")
        return

    count = 1

    print("SPACE: Capture image")
    print("Q: Quit")

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Failed to read camera.")
                break

            preview = frame.copy()

            cv2.putText(
                preview,
                f"Next image: {count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow("Image Capture", preview)

            key = cv2.waitKey(1) & 0xFF

            if key == ord(" "):
                filename = IMAGE_DIR / f"image_{count:03d}.jpg"

                while filename.exists():
                    count += 1
                    filename = IMAGE_DIR / f"image_{count:03d}.jpg"

                if cv2.imwrite(str(filename), frame):
                    print(f"Saved: {filename}")
                    count += 1

            elif key == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    capture_images()