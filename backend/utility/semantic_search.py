import openai
from fastapi import FastAPI
from supabase import Client, create_client

app = FastAPI()

# Initialize Supabase and OpenAI
supabase: Client = create_client("YOUR_URL", "YOUR_KEY")
openai.api_key = "YOUR_OPENAI_KEY"


def get_embedding(text: str):
    # Use OpenAI or a local model like Sentence-Transformers
    response = openai.Embedding.create(input=text, model="text-embedding-3-small")
    return response["data"][0]["embedding"]


@app.get("/search")
async def search_menu(q: str):
    # 1. Convert user query to vector
    query_vector = get_embedding(q)

    # 2. Call the RPC function in Supabase
    rpc_params = {
        "query_embedding": query_vector,
        "match_threshold": 0.5,  # Adjust based on how strict you want to be
        "match_count": 5,
    }

    result = supabase.rpc("match_menu_items", rpc_params).execute()
    return result.data
