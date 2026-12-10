from capture import capture_images
from preprocess import preprocess_images
from stitch import test_matching, test_alignment, stitch_images
from viewer import view_panorama

def main():
    while True:
        print("\n===== CS450 Image Reconstruction =====")
        print("1. Capture photographs")
        print("2. Preprocess photographs")
        print("3. Detect and match features")
        print("4. Align images")
        print("5. Stitch images")
        print("6. Run full processing pipeline")
        print("7. View panorama")
        print("0. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            capture_images()

        elif choice == "2":
            preprocess_images()

        elif choice == "3":
            test_matching()

        elif choice == "4":
            test_alignment()

        elif choice == "5":
            stitch_images()

        elif choice == "6":
            images = preprocess_images()

            if len(images) < 2:
                print("At least two images are required.")
                continue

            test_matching()
            test_alignment()
            result = stitch_images()

            if result is not None:
                print("\nPipeline completed successfully!")
            else:
                print("\nPipeline failed during stitching.")
        elif choice == "7":
            view_panorama()

        elif choice == "0":
            print("Program closed.")
            break

        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()