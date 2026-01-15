from service.redis_worker import r
from dotenv import load_dotenv
import asyncio
from service.R2download import downloadr2folder

load_dotenv()


def main():
    while True:
        queue_response = r.brpop("build-queue", timeout=0)
        queue, build_id = queue_response
        downloadr2folder(build_id)

if __name__ == "__main__":
    main()
