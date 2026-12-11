SNAPCARD AI — PUBLIC WEBSITE VERSION

This version is designed for a hosted Python service such as Render.
It does NOT use Ollama or Tesseract on the visitor's computer. Text PDFs are
read with PyMuPDF. Scanned/image-only pages are sent to the configured Gemini
AI model so it can read them and create topic-based revision cards.

FILES
- app.py          Main Flask website
- requirements.txt Python packages
- Procfile        Hosted start command
- .gitignore      Keeps local secrets and temporary files out of Git

IMPORTANT BEFORE DEPLOYING
1. Upload the contents of this folder to the ROOT of your GitHub repository.
   Do not upload only the ZIP file or the parent folder.
2. Create a Gemini API key in Google AI Studio: https://aistudio.google.com/
3. In your hosting dashboard, add an environment variable:
   Name:  GEMINI_API_KEY
   Value: your Gemini API key
   Never put the key in app.py, README, or GitHub.
4. Deploy as a Python web service. Build command:
   pip install -r requirements.txt
   Start command:
   gunicorn app:app --workers 1 --threads 4 --timeout 180
5. The app reads the PORT environment variable provided by the host.

DEFAULT AI MODEL
- gemini-2.5-flash (can be changed with the GEMINI_MODEL environment variable)

LIMITS / NOTES
- PDF size: 20 MB maximum.
- PDF length: 20 pages maximum.
- Up to 5 PDF generations per IP address per hour (simple in-memory limit).
- Free AI API access has provider-set quotas and can temporarily run out.
- A free hosting service may sleep when inactive and take time to wake up.
- AI API free-tier terms and availability can change. Check Google's current
  Gemini API pricing and terms before sharing the site widely.
- Do not upload private or sensitive documents. On the free tier, Google may
  use submitted content to improve its products according to its terms.
- Uploaded PDF files are temporarily processed and deleted from the server
  after the request; generated cards are returned in the page, not saved.

LOCAL TEST (OPTIONAL)
Install packages with: pip install -r requirements.txt
Set GEMINI_API_KEY in your environment, then run: python app.py
Open http://127.0.0.1:5000
