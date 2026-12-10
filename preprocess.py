import cv2
from pathlib import Path

IMAGE_DIR = Path("images")
OUTPUT_DIR = Path("processed")

OUTPUT_DIR.mkdir(exist_ok=True)


def preprocess_images():
    valid_extensions = {".jpg", ".jpeg", ".png"}

    image_files = sorted(
        file for file in IMAGE_DIR.iterdir()
        if file.suffix.lower() in valid_extensions
    )

    if not image_files:
        print("No images found.")
        return []
    
    # Clear old results so they never mix with the new batch
    for old in OUTPUT_DIR.glob("*.jpg"):
        old.unlink()
    
    processed_images = []

    for index, file in enumerate(image_files, start=1):
        image = cv2.imread(str(file))

        if image is None:
            print(f"Cannot read: {file}")
            continue

        height, width = image.shape[:2]

        # Resize while maintaining aspect ratio
        scale = min(1.0, 1280 / width, 1280 / height)

        resized = cv2.resize(
            image,
            (max(1, int(width * scale)),
             max(1, int(height * scale))),
            interpolation=cv2.INTER_AREA
        )

        # Save processed image
        output_path = OUTPUT_DIR / f"image_{index:03d}.jpg"

        if cv2.imwrite(str(output_path), resized):
            processed_images.append(resized)
            print(f"Processed: {file.name} -> {output_path}")
        else:
            print(f"Failed to save: {output_path}")

    print(f"\nTotal processed images: {len(processed_images)}")

    return processed_images


if __name__ == "__main__":
    preprocess_images()