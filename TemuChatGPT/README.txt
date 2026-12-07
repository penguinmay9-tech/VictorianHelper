TEMUCHATGPT — LOCAL AND PUBLIC-HOSTING READY

This folder is inside your VictorianHelper GitHub repository. Your existing VictorianHelper home page is kept separate and unchanged.

LOCAL VERSION (NO CLOUD API KEY)
1. Keep Ollama installed and make sure llama3.2:3b is available:
   ollama list
2. Open Command Prompt in this TemuChatGPT folder.
3. Run: python server.py (or py server.py)
4. Keep the black window open.
5. Visit http://localhost:8000

If Ollama is not running, start the Ollama app from the Windows Start menu.
With no GROQ_API_KEY set, the server uses your local Ollama model.

PUBLIC VERSION — WHAT IS PREPARED
The server can also use Groq's hosted AI API. The API key is read only by the Python server from an environment variable named GROQ_API_KEY. Never paste the key into index.html, GitHub, or this README.

The included render.yaml is a deployment blueprint for Render. The service needs:
- Root directory: TemuChatGPT
- Build command: pip install -r requirements.txt
- Start command: python server.py
- Environment variable: GROQ_API_KEY (set privately in the hosting dashboard)
- Optional: GROQ_MODEL (defaults to llama-3.3-70b-versatile)

A parent or guardian should help with provider/hosting accounts, review age requirements and terms, and supervise the API key and usage limits. Hosted AI services may have usage limits or charges depending on current terms. Do not enable paid usage without adult approval.

DEPLOYMENT LIMITATIONS
- GitHub Pages alone cannot run the Python server or host an AI model.
- Free hosting services may sleep when idle and have usage/resource limits.
- The website is not live until a hosting account is connected, the secret is added privately, and deployment succeeds.
- The basic in-memory request limit helps reduce spam but is not complete abuse or billing protection. Keep the service private until an adult has reviewed settings.

LOCAL MODEL
- OLLAMA_MODEL defaults to llama3.2:3b.
- OLLAMA_URL defaults to http://127.0.0.1:11434/api/chat.
