TEMUCHATGPT — LOCAL AI VERSION

This folder is inside your VictorianHelper GitHub repository so your existing website stays intact.

TO RUN ON YOUR WINDOWS COMPUTER
1. Keep Ollama installed and make sure the model exists:
   ollama list
   You should see llama3.2:3b.
2. Open Command Prompt in this TemuChatGPT folder.
3. Run: python server.py
   If needed, use: py server.py
4. Keep the black window open.
5. Visit http://localhost:8000 in your browser.

If Ollama is not running, start the Ollama app from the Windows Start menu.
The website talks to Ollama on this same computer. It does not need a paid API key.

IMPORTANT HOSTING NOTE
GitHub Pages can publish the static HTML, but it cannot run Python or your local Ollama model.
The AI chat backend in this version runs on your computer only. To make a public website with real AI for other people, a separate hosted backend and suitable model hosting are needed. Do not put secret API keys in browser JavaScript.
