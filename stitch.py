import numpy as np
import cv2
from pathlib import Path

IMAGE_DIR = Path("processed")
OUTPUT_DIR = Path("output")

OUTPUT_DIR.mkdir(exist_ok=True)


def match_features(image1, image2):
    gray1 = cv2.cvtColor(image1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY)

    # Detect SIFT features
    sift = cv2.SIFT_create()

    kp1, des1 = sift.detectAndCompute(gray1, None)
    kp2, des2 = sift.detectAndCompute(gray2, None)

    if des1 is None or des2 is None:
        return kp1, kp2, []

    # Match feature descriptors
    matcher = cv2.BFMatcher(cv2.NORM_L2)
    matches = matcher.knnMatch(des1, des2, k=2)

    # Lowe's ratio test
    good_matches = []

    for pair in matches:
        if len(pair) == 2:
            m, n = pair
            if m.distance < 0.75 * n.distance:
                good_matches.append(m)

    return kp1, kp2, good_matches


def test_matching():
    files = sorted(IMAGE_DIR.glob("*.jpg"))

    if len(files) < 2:
        print("At least two images are required.")
        return

    for i in range(len(files) - 1):
        image1 = cv2.imread(str(files[i]))
        image2 = cv2.imread(str(files[i + 1]))

        if image1 is None or image2 is None:
            print("Unable to read image pair.")
            continue

        kp1, kp2, matches = match_features(
            image1, image2
        )

        print(f"\nImage {i+1} and Image {i+2}")
        print(f"Image 1 features: {len(kp1)}")
        print(f"Image 2 features: {len(kp2)}")
        print(f"Good matches: {len(matches)}")

        result = cv2.drawMatches(
            image1, kp1,
            image2, kp2,
            sorted(matches, key=lambda m: m.distance)[:100],
            None,
            flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS
        )

        filename = OUTPUT_DIR / f"matches_{i+1}_{i+2}.jpg"

        cv2.imwrite(str(filename), result)

        print(f"Saved: {filename}")

def estimate_homography(image1, image2):
    kp1, kp2, matches = match_features(image1, image2)

    if len(matches) < 10:
        print("Not enough reliable matches.")
        return None

    # Extract corresponding feature coordinates
    src_points = np.float32([
        kp2[m.trainIdx].pt for m in matches
    ]).reshape(-1, 1, 2)

    dst_points = np.float32([
        kp1[m.queryIdx].pt for m in matches
    ]).reshape(-1, 1, 2)

    # Estimate homography using RANSAC
    H, mask = cv2.findHomography(
        src_points,
        dst_points,
        cv2.RANSAC,
        5.0
    )

    if H is None or mask is None:
        print("Homography estimation failed.")
        return None

    inliers = int(mask.sum())
    ratio = inliers / len(matches)

    print(f"Total matches: {len(matches)}")
    print(f"RANSAC inliers: {inliers}")
    print(f"Inlier ratio: {ratio:.2%}")

    if inliers < 10 or ratio < 0.3:
        print("Unreliable homography.")
        return None

    return H

def test_alignment():
    files = sorted(IMAGE_DIR.glob("*.jpg"))

    for i in range(len(files) - 1):
        image1 = cv2.imread(str(files[i]))
        image2 = cv2.imread(str(files[i + 1]))

        if image1 is None or image2 is None:
            continue

        print(f"\nAligning image {i+1} and {i+2}")

        H = estimate_homography(image1, image2)

        if H is None:
            print("Alignment skipped.")
            continue

        height, width = image1.shape[:2]

        aligned = cv2.warpPerspective(
            image2, H, (width, height)
        )

        filename = OUTPUT_DIR / f"aligned_{i+1}_{i+2}.jpg"

        cv2.imwrite(str(filename), aligned)

        print(f"Saved: {filename}")

def stitch_images():
    files = sorted(IMAGE_DIR.glob("*.jpg"))
    images = [cv2.imread(str(file)) for file in files]
    images = [img for img in images if img is not None]

    if len(images) < 2:
        print("Not enough images.")
        return None

    accepted = [images[0]]
    transforms = [np.eye(3)]

    # Incrementally estimate image transformations
    for i in range(1, len(images)):
        print(f"\nStitching image {i+1}")

        H = estimate_homography(images[i-1], images[i])

        if H is None:
            print("Stopping: unreliable alignment.")
            break

        transforms.append(transforms[-1] @ H)
        accepted.append(images[i])

    if len(accepted) < 2:
        print("Stitching failed.")
        return None

    # Use the middle image as the reference
    reference_index = len(transforms) // 2

    reference_inverse = np.linalg.inv(
        transforms[reference_index]
    )

    transforms = [
        reference_inverse @ H
        for H in transforms
    ]

    # Calculate the expanded canvas boundaries
    corners = []

    for image, H in zip(accepted, transforms):
        h, w = image.shape[:2]

        points = np.float32([
            [0, 0], [w, 0],
            [w, h], [0, h]
        ]).reshape(-1, 1, 2)

        transformed = cv2.perspectiveTransform(points, H)
        corners.append(transformed)

    corners = np.concatenate(corners)

    if not np.isfinite(corners).all():
        print("Invalid transformation.")
        return None

    xmin, ymin = np.floor(
        corners.min(axis=0).ravel()
    ).astype(int)

    xmax, ymax = np.ceil(
        corners.max(axis=0).ravel()
    ).astype(int)

    width = xmax - xmin
    height = ymax - ymin

    if width <= 0 or height <= 0 or width * height > 16000000:
        print("Invalid canvas dimensions.")
        return None

    translation = np.array([
        [1, 0, -xmin],
        [0, 1, -ymin],
        [0, 0, 1]
    ], dtype=np.float64)

    canvas = np.zeros((height, width, 3), dtype=np.float32)
    weights = np.zeros((height, width), dtype=np.float32)

    # Warp and blend each accepted image
    for image, H in zip(accepted, transforms):
        matrix = translation @ H

        warped = cv2.warpPerspective(
            image, matrix, (width, height)
        )

        mask = np.ones(image.shape[:2], dtype=np.uint8)

        mask = cv2.warpPerspective(
            mask, matrix, (width, height),
            flags=cv2.INTER_NEAREST
        )

        # Feather blending
        padded = np.pad(mask, 1)
        weight = cv2.distanceTransform(
            padded, cv2.DIST_L2, 3
        )[1:-1, 1:-1]

        # Identify valid and overlapping regions
        valid = mask > 0
        overlap = valid & (weights > 0)
        new_region = valid & (weights == 0)

        # Copy pixels from non-overlapping regions
        canvas[new_region] = warped[new_region]

        # Smooth transitions near seams
        alpha = np.clip(
            (weight - weights + 15.0) / 30.0,
            0.0,
            1.0
        )

        alpha = alpha[overlap, None]

        canvas[overlap] = (
            canvas[overlap] * (1.0 - alpha)
            + warped[overlap].astype(np.float32) * alpha
        )

        weights = np.maximum(weights, weight)

    result = canvas
    result = np.clip(result, 0, 255).astype(np.uint8)

    # Find the largest fully valid rectangular region
    valid_mask = (weights > 0).astype(np.uint8)

    heights = np.zeros(valid_mask.shape[1], dtype=int)
    best_area = 0
    best_rect = None

    for y, row in enumerate(valid_mask):
        heights = np.where(row > 0, heights + 1, 0)
        stack = []

        for x in range(len(heights) + 1):
            current = heights[x] if x < len(heights) else 0

            while stack and heights[stack[-1]] > current:
                h = heights[stack.pop()]
                left = stack[-1] + 1 if stack else 0
                w = x - left
                area = h * w

                if area > best_area:
                    best_area = area
                    best_rect = (left, y - h + 1, w, h)

            stack.append(x)

    # Save an additional cropped result
    if best_rect is not None:
        x, y, w, h = best_rect
        cropped = result[y:y+h, x:x+w]

        cv2.imwrite(
            str(OUTPUT_DIR / "stitched_cropped.jpg"),
            cropped
        )

        print("Saved: output/stitched_cropped.jpg")

    print(f"Final image size: {result.shape[1]} x {result.shape[0]}")

    filename = OUTPUT_DIR / "stitched_result.jpg"
    cv2.imwrite(str(filename), result)

    print(f"\nSuccessfully stitched {len(accepted)} images.")
    print(f"Saved: {filename}")

    return result

if __name__ == "__main__":
    test_matching()
    test_alignment()
    stitch_images()