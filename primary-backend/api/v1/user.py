from fastapi import APIRouter
from git import Repo
from pydantic import BaseModel, HttpUrl
from services.generate_unique_id import generate_unique_id
from services.file import get_all_files
import os
from services.aws import upload_file_to_s3
from services.redis_client import r

router = APIRouter()


class UrlRequest(BaseModel):
    url: HttpUrl


@router.post("/url")
def process_url(request: UrlRequest):
    unique_id = generate_unique_id()
    repo = Repo.clone_from(str(request.url), f"./output/{unique_id}")
    files = get_all_files(f"./output/{unique_id}")
    for file in files:
        rel_path = os.path.relpath(file, f"./output/{unique_id}")
        object_name = f"{unique_id}/{rel_path}".replace("\\", "/")
        upload_file_to_s3(file, object_name)
    r.lpush("build-queue", unique_id)
    print("Waiting for item...", flush=True)
    # queue_response = r.brpop("build-queue", timeout=0)
    # print(f"Dequeued item: {queue_response}", flush=True)
    return {"received_url": str(request.url), "unique_id": unique_id, "files": files}