from fastapi import FastAPI , HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

api_key=os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Add it to your .env file"
    )

client=genai.Client(api_key=api_key)

class RecipeRequest(BaseModel):
    ingredients:str

MAX_REQUEST_PER_DAY=100
request_count=0

@app.post("/generate-recipes")
def generate_recipies(request: RecipeRequest):
    global request_count

    if request_count >= MAX_REQUEST_PER_DAY:
        raise HTTPException(
            status_code=429,
            detail="Daily limit reache - try again tommorow!!!",
        )

    prompt =f"""
    Suggest 3 simple recipes using some or all of these ingredients:
    {request.ingredients}

    for each recipe, include:
    - a short recipe name
    - the ingredients needed (mark clearly if extra common itemslike salt or oil are needed)
    -numbered step-by-step instructions
    

    keep the recipes realistic and easy for a beginner cook.
    """

    try:
        response=client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Something went wrong generating recipes: {str(e)}",
        )

    request_count+=1

    return {"recipes": response.text}

@app.get("/")
def health_check():
    return {"status": "backend is running"}

