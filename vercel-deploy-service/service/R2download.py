import boto3
import os
import mimetypes
from dotenv import load_dotenv

load_dotenv()

R2_ACCESS_KEY_ID = os.environ.get("R2_ACCESS_KEY_ID")
R2_SECRET_ACCESS_KEY = os.environ.get("R2_SECRET_ACCESS_KEY")
R2_ENDPOINT = os.environ.get("R2_ENDPOINT")
R2_BUCKET_NAME = os.environ.get("R2_BUCKET_NAME")

if not all([R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_ENDPOINT, R2_BUCKET_NAME]):
    raise ValueError("Missing R2 environment variables")

s3_client = boto3.client(
    service_name="s3",
    endpoint_url=R2_ENDPOINT,
    aws_access_key_id=R2_ACCESS_KEY_ID,
    aws_secret_access_key=R2_SECRET_ACCESS_KEY,
    region_name="auto",
)


def build_code(download_dir: str, build_id: str):
    abs_path = os.path.abspath(download_dir)
    command = f"cd /d {abs_path} && npm install && npm run build"
    exit_code = os.system(command)
    if exit_code != 0:
        print(f"Build failed with exit code {exit_code}")
    deploy_code(download_dir, build_id)


def deploy_code(download_dir: str, build_id: str):
    folder_name = download_dir.strip("/").split("/")[-1]
    dist_dir = os.path.join(download_dir, "dist")
    if not os.path.isdir(dist_dir):
        print(
            f"Warning: dist folder not found in {download_dir}. Uploading root content instead."
        )
        dist_dir = download_dir

    try:
        for root, _, files in os.walk(dist_dir):
            for file in files:
                local_path = os.path.join(root, file)
                relative_path = os.path.relpath(local_path, dist_dir)
                s3_key = f"{build_id}/dist/{relative_path}".replace("\\", "/")

                mime_type, _ = mimetypes.guess_type(local_path)
                if mime_type is None:
                    mime_type = "application/octet-stream"

                print(f"Uploading {local_path} to {s3_key} ({mime_type})")
                s3_client.upload_file(
                    local_path,
                    R2_BUCKET_NAME,
                    s3_key,
                    ExtraArgs={"ContentType": mime_type},
                )
        print(f"Successfully uploaded files.")
        return True
    except Exception as e:
        print(f"Error uploading files to S3: {e}")
        return False


def downloadr2folder(build_id: str):
    prefix = build_id if build_id.endswith("/") else f"{build_id}/"
    folder_name = build_id.strip("/")
    download_dir = f"./download/{folder_name}"

    os.makedirs(download_dir, exist_ok=True)

    paginator = s3_client.get_paginator("list_objects_v2")

    files_downloaded = False
    for page in paginator.paginate(Bucket=R2_BUCKET_NAME, Prefix=prefix):
        if "Contents" not in page:
            continue

        for obj in page["Contents"]:
            key = obj["Key"]
            if key.endswith("/"):
                continue

            relative_path = key[len(prefix) :] if key.startswith(prefix) else key
            local_path = os.path.join(download_dir, relative_path)

            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            print(f"Downloading: {key}")
            s3_client.download_file(R2_BUCKET_NAME, key, local_path)
            files_downloaded = True

    if files_downloaded:
        build_code(download_dir, build_id)
    else:
        print("No files found to build.")
