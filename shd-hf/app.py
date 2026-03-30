from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import httpx
import os

app = FastAPI()

# 1. This looks for your secret key on Hugging Face (safer)
# 2. If it doesn't find it, it uses your OpenRouter key as a backup
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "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")

@app.post("/api/analyze")
async def analyze(request: Request):
    if not OPENROUTER_API_KEY:
        return JSONResponse({"error": "API key not configured."}, status_code=500)

    body = await request.json()
    prompt = body.get("prompt", "")
    if not prompt:
        return JSONResponse({"error": "No prompt provided."}, status_code=400)

    # OpenRouter Endpoint
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "https://huggingface.co/spaces", # Required for OpenRouter
        "Content-Type": "application/json"
    }

    # Using a high-quality FREE model from OpenRouter
    payload = {
        "model": "meta-llama/llama-3.3-70b-instruct:free",
   
        "messages": [
            {
                "role": "system", 
                "content": "You are a helpful Heart Health AI Assistant. Provide clear, supportive analysis based on user data."
            },
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.4
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)

        if resp.status_code != 200:
            err_data = resp.json()
            return JSONResponse({"error": f"API Error: {resp.status_code}"}, status_code=resp.status_code)

        data = resp.json()
        # OpenRouter/OpenAI response format
        text = data["choices"][0]["message"]["content"]
        return JSONResponse({"result": text})
        
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

# Serve the static files (HTML/CSS/JS) from the 'static' folder
# Make sure your index.html is inside a folder named 'static'
app.mount("/", StaticFiles(directory="static", html=True), name="static")