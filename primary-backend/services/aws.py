import boto3
import os

R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")
print(R2_ACCESS_KEY_ID)
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")
print(R2_SECRET_ACCESS_KEY)
R2_BUCKET_NAME = os.getenv("R2_BUCKET_NAME")
print(R2_BUCKET_NAME)
R2_ENDPOINT = os.getenv("R2_ENDPOINT")
print(R2_ENDPOINT)

if not all([R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET_NAME, R2_ENDPOINT]):
    raise ValueError(
        "R2 credentials, endpoint, and bucket name must be set in environment variables"
    )

    

s3 = boto3.client(
    "s3",
    endpoint_url=R2_ENDPOINT,
    aws_access_key_id=R2_ACCESS_KEY_ID,
    aws_secret_access_key=R2_SECRET_ACCESS_KEY,
    region_name="auto",
)


def upload_file_to_s3(file_path: str, object_name: str):
    try:
        s3.upload_file(file_path, R2_BUCKET_NAME, object_name)
        return True
    except Exception as e:
        print(f"Error uploading file to S3: {e}")
        return False
