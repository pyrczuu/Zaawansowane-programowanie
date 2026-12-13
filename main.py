from contextlib import asynccontextmanager
from fastapi import FastAPI
from routers import links, movies, ratings, tags
from load_db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(links.router)
app.include_router(movies.router)
app.include_router(ratings.router)
app.include_router(tags.router)


def main():
    pass

if __name__ == "__main__":
    main()
