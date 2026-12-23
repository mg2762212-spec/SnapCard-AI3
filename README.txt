PLANTCARE AI - EXAMINER-READY WEBSITE FIX

This update fixes the embedded detector URL. The detector page must open at /index.html; its root URL returns a 404 page. The homepage now embeds the working page directly and removes the extra external-detector buttons and 404 fallback text.

DEPLOY ON RENDER
1. Extract this ZIP.
2. In your existing GitHub repository, replace app.py, requirements.txt, Procfile and render.yaml with these versions.
3. Commit the changes.
4. In Render, open your existing PlantCare AI web service and choose Manual Deploy > Deploy latest commit (or wait for auto-deploy).
5. Open your existing website URL after deployment. The detector should appear inside the PlantCare AI page.

The detector itself is hosted separately by Hugging Face. This update corrects its page address; it does not control outages or future changes to that external service.
