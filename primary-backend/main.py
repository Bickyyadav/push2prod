import uvicorn
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from api.v1.user import router as user_router
from services.redis_client import r
from services.aws import upload_file_to_s3


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        r.ping()
        print("Redis connection successful! 🚀")
    except Exception as e:
        print(f"Redis connection failed: {e}")
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(user_router, prefix="/api/v1")


@app.get("/")
def main():
    return {"message": "Hello from vercel!"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
