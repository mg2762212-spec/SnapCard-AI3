PLANTCARE AI - UPDATED WEBSITE

This ZIP contains the Flask website and Render deployment files.

IMPORTANT: The website and AI detector are two separate services. This update fixes the website's detector address to the current static Hugging Face host shown by the official Space page, adds a direct-open button, and adds a /health check. It cannot repair the third-party detector if that service itself is unavailable.

DEPLOY ON RENDER
1. Extract this ZIP.
2. In your existing GitHub repository, replace app.py, requirements.txt, Procfile and render.yaml with these versions. Upload the files inside this folder, not the ZIP itself.
3. Commit the changes.
4. In Render, open your existing PlantCare AI web service and choose Manual Deploy > Deploy latest commit (or wait for auto-deploy).
5. When deployment finishes, open your existing website URL.
6. If the embedded box shows 404, click “Open AI detector directly”. If that direct page also errors, the external Hugging Face service needs repair by its owner.

The website's /health route should show a small JSON status response if Flask is running.
