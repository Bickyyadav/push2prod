import os

def get_all_files(folder_path: str):
    response = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            response.append(os.path.join(root, file))
    return response
