from services.file import get_all_files
import os

# usage: test with one of the existing directories
existing_dirs = os.listdir("./output")
if existing_dirs:
    test_dir = f"./output/{existing_dirs[0]}"
    print(f"Testing with: {test_dir}")
    files = get_all_files(test_dir)
    print(f"Found {len(files)} files:")
    for f in files[:5]:
        print(f)
else:
    print("No directories in output to test")
