import json
from typing import Optional
from pathlib import Path

from fastapi import Request, FastAPI
from fastapi.middleware import cors
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from bot_ai import recommendations

app = FastAPI()

app.add_middleware(
    cors.CORSMiddleware,
    allow_origins=["https://moviepro.srv811494.hstgr.cloud/"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Path("static").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="frontend")


class SearchRequest(BaseModel):
    query: str


class Movie(BaseModel):
    title: str
    release_year: int
    director: str
    durations_minutes: int
    imdb_rating: float
    age_rating: str
    genres: list[str]
    synopsis: str
    recommendation_reason: str
    poster_url: Optional[str]


class SearchResponse(BaseModel):
    movies: list[Movie]
    count: int


async def fetch_movie_recommendations(query: str) -> list[dict]:
    """
    Função assíncrona que simula uma busca de recomendações de filmes.
    Em produção, essa função faria chamadas a APIs externas ou bancos de dados.
    A requisição pode levar até 30 segundos.
    """
    response = await recommendations(query)
    return json.loads(response).get("movies")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/api/search", response_model=SearchResponse)
async def search_movies(request: SearchRequest) -> SearchResponse:
    """
    Endpoint para buscar recomendações de filmes baseado na query do usuário.
    A função é assíncrona e pode levar até 30 segundos para responder.
    """
    movies_data = await fetch_movie_recommendations(request.query)

    movies = [Movie(**movie) for movie in movies_data]

    return SearchResponse(movies=movies, count=len(movies))
