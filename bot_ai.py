from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.tavily import TavilyTools

from decouple import config

from models.movies import MovieRecommendation
from prompts.movie_search import description, instructions

OPENAI_API_KEY = config('OPENAI_API_KEY')
TAVILY_API_KEY = config('TAVILY_API_KEY')

movie_recommendation_agent = Agent(name="MoviePro",
                                   tools=[TavilyTools(api_key=TAVILY_API_KEY,
                                                      enable_search=True,
                                                      max_tokens=8000,
                                                      search_depth="advanced",
                                                      format="json")],
                                   model=OpenAIChat(id="gpt-4o", api_key=OPENAI_API_KEY),
                                   description=description,
                                   instructions=instructions,
                                   add_datetime_to_context=True,
                                   output_schema=MovieRecommendation,
                                   debug_mode=True,
                                   debug_level=1,
                                   )


async def recommendations(input_):
    #"Estou procurando filmes similares ao Medo da Verdade. "
    #"Gosto de filmes de ação, policial, drama realista com narrativa intensa e abordagem complexa e filosófica."
    result = await movie_recommendation_agent.arun(
        input=input_,
        stream=False
    )
    json_output = []
    if result and result.content:
        data: MovieRecommendation = result.content
        json_output = data.model_dump_json()
    return json_output
