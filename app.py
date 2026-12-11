import os
import json
import base64
import tempfile
from collections import defaultdict, deque
from time import time

import fitz
import requests
from flask import Flask, request, render_template_string, flash, redirect, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "snapcard-session-key-change-in-production")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
MAX_PAGES = 20
MAX_TEXT_CHARS = 60000
MAX_CARDS = 8

# Lightweight per-process protection against accidental repeated submissions.
_REQUESTS = defaultdict(deque)

HTML = r"""
<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SnapCard AI — PDF Revision Cards</title>
<style>
:root{--bg:#0b1020;--panel:#121a2d;--text:#eef2ff;--muted:#a3aec8;--mint:#62e2c1;--line:#2a3856;--violet:#9385ff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 12% 0%,#252653 0,transparent 36%),radial-gradient(ellipse at 90% 25%,#123b42 0,transparent 28%),var(--bg);color:var(--text);font:15px/1.6 Inter,"Segoe UI",Arial,sans-serif;min-height:100vh}
.wrap{max-width:1080px;margin:auto;padding:26px 20px 60px}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:54px}.logo{font-size:21px;font-weight:850;letter-spacing:-.5px}.logo span{color:var(--mint)}.pill{border:1px solid var(--line);border-radius:30px;padding:6px 12px;color:var(--muted);font-size:11px}
.hero{text-align:center;max-width:760px;margin:auto}.eyebrow{color:var(--mint);font-size:11px;font-weight:850;letter-spacing:2px;text-transform:uppercase}h1{font-size:clamp(36px,6vw,59px);line-height:1.08;letter-spacing:-2.5px;margin:13px 0}.grad{background:linear-gradient(90deg,#b2a7ff,#62e2c1);color:transparent;background-clip:text}.sub{color:var(--muted);font-size:16px;max-width:610px;margin:0 auto}
.panel{max-width:760px;margin:34px auto 0;background:#121a2deF;border:1px solid var(--line);border-radius:23px;padding:25px;box-shadow:0 24px 80px #0005}.drop{display:block;border:1.5px dashed #59688c;border-radius:17px;padding:34px 18px;text-align:center;background:#151f36;cursor:pointer;transition:.2s}.drop:hover{border-color:var(--mint);background:#182641}.drop strong{display:block;font-size:17px;margin:9px}.drop small,.hint{color:var(--muted)}input[type=file]{display:none}.file-name{color:var(--mint);font-size:13px;margin-top:12px;min-height:20px}
button{border:0;border-radius:12px;background:linear-gradient(100deg,#8c7cff,#628dff);color:white;padding:14px 20px;font-weight:800;cursor:pointer}.submit{width:100%;margin-top:18px;font-size:15px}.submit:disabled{opacity:.6;cursor:wait}.hint{text-align:center;font-size:12px;margin-top:12px}.alert{max-width:760px;margin:16px auto;padding:13px 16px;border-radius:12px;background:#392631;border:1px solid #784253;color:#ffe0e7;overflow-wrap:anywhere}
.results{max-width:1000px;margin:48px auto 0}.result-head{text-align:center}.result-head h2{font-size:28px;margin:8px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(255px,1fr));gap:17px;margin-top:24px}.card{height:255px;perspective:1100px;cursor:pointer;outline:none}.inner{height:100%;position:relative;transform-style:preserve-3d;transition:transform .62s cubic-bezier(.2,.75,.2,1)}.card.flipped .inner{transform:rotateY(180deg)}.face{position:absolute;inset:0;backface-visibility:hidden;border:1px solid var(--line);border-radius:19px;background:linear-gradient(145deg,#1b2946,#121a2e);padding:21px;display:flex;flex-direction:column;justify-content:space-between;box-shadow:0 12px 30px #0002}.back{transform:rotateY(180deg);background:linear-gradient(145deg,#1c3b43,#142b36)}.tag{font-size:10px;color:var(--mint);text-transform:uppercase;letter-spacing:1.5px;font-weight:850}.cardtext{font-size:18px;font-weight:700;overflow:auto;white-space:pre-wrap}.back .cardtext{font-size:14px;font-weight:500;line-height:1.65}.tap{font-size:11px;color:var(--muted)}footer{text-align:center;color:#7885a4;font-size:12px;margin-top:55px}.notice{max-width:760px;margin:18px auto 0;text-align:center;color:#8491ad;font-size:11px}
@media(max-width:600px){.wrap{padding:20px 14px 40px}.top{margin-bottom:38px}.panel{padding:16px}.drop{padding:28px 12px}.card{height:235px}}
</style></head><body><div class="wrap">
<header class="top"><div class="logo">✦ SnapCard<span> AI</span></div><div class="pill">PDF → REVISION</div></header>
<section class="hero"><div class="eyebrow">Study smarter, not longer</div><h1>Turn your PDFs into<br><span class="grad">revision flashcards.</span></h1><p class="sub">Upload a chapter. AI finds the main topics and turns them into clear revision cards. Tap a card to flip it.</p></section>
{% with messages=get_flashed_messages() %}{% if messages %}{% for m in messages %}<div class="alert">{{m}}</div>{% endfor %}{% endif %}{% endwith %}
<section class="panel"><form action="/generate" method="post" enctype="multipart/form-data" id="form">
<label class="drop" for="pdf"><div style="font-size:34px">📄</div><strong>Choose a PDF to get started</strong><small>Text PDFs and scanned/image PDFs · Maximum 20 pages · 20 MB</small><div class="file-name" id="fileName">No file selected</div></label>
<input id="pdf" name="pdf" type="file" accept=".pdf,application/pdf" required>
<button class="submit" id="submit" type="submit">Create my revision cards →</button><div class="hint">Cards focus on topics and summaries — not quiz questions.</div></form></section>
{% if cards %}<section class="results"><div class="result-head"><div class="eyebrow">Your revision deck · {{cards|length}} cards</div><h2>{{title}}</h2><p class="hint">Tap or click any card to flip it. Swipe left or right to move between cards.</p></div><div class="grid">
{% for c in cards %}<div class="card" tabindex="0" role="button" aria-label="Flip card: {{c.topic}}" onclick="this.classList.toggle('flipped')" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();this.classList.toggle('flipped')}"><div class="inner"><div class="face"><div class="tag">Topic {{loop.index}}</div><div class="cardtext">{{c.topic}}</div><div class="tap">Tap to reveal revision notes ↻</div></div><div class="face back"><div class="tag">Revision notes</div><div class="cardtext">{{c.summary}}</div><div class="tap">Tap to return ↻</div></div></div></div>{% endfor %}</div></section>{% endif %}
<div class="notice">Avoid uploading private or sensitive documents. Uploaded PDFs are processed to create your cards and are not saved as a permanent library.</div>
<footer>SnapCard AI · Made for focused revision</footer></div>
<script>
const f=document.getElementById('pdf'),n=document.getElementById('fileName'),form=document.getElementById('form'),b=document.getElementById('submit');
f.addEventListener('change',()=>n.textContent=f.files.length?f.files[0].name:'No file selected');
form.addEventListener('submit',()=>{b.disabled=true;b.textContent='Reading your PDF and creating cards…'});
let sx=0;document.querySelectorAll('.card').forEach(card=>{card.addEventListener('touchstart',e=>{sx=e.changedTouches[0].screenX},{passive:true});card.addEventListener('touchend',e=>{const dx=e.changedTouches[0].screenX-sx;if(Math.abs(dx)>65){const cards=[...document.querySelectorAll('.card')],i=cards.indexOf(card),next=cards[i+(dx<0?1:-1)];if(next)next.scrollIntoView({behavior:'smooth',block:'center'});}},{passive:true});});
</script></body></html>
"""


def check_rate_limit(ip):
    now = time()
    q = _REQUESTS[ip]
    while q and now - q[0] > 3600:
        q.popleft()
    if len(q) >= 5:
        raise ValueError("This browser has reached the limit of 5 PDF requests per hour. Please try again later.")
    q.append(now)


def parse_json_response(raw):
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1]
        if raw.endswith("```"):
            raw = raw[:-3]
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("The AI returned an unreadable response. Please try again.")
    return json.loads(raw[start:end + 1])


def gemini_request(parts):
    if not GEMINI_API_KEY:
        raise RuntimeError("The website owner has not connected the AI service yet. Please try again later.")
    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"temperature": 0.25, "responseMimeType": "application/json"}
    }
    try:
        response = requests.post(
            GEMINI_URL,
            headers={"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"},
            json=payload,
            timeout=150
        )
    except requests.Timeout as exc:
        raise RuntimeError("The AI took too long to respond. Please try a smaller PDF.") from exc
    except requests.RequestException as exc:
        raise RuntimeError("Could not reach the AI service. Please try again later.") from exc
    if response.status_code == 429:
        raise RuntimeError("The free AI service is temporarily at its usage limit. Please try again later.")
    if response.status_code in (401, 403):
        raise RuntimeError("The website's AI key is invalid or does not have access. Please contact the website owner.")
    if response.status_code != 200:
        raise RuntimeError(f"The AI service returned an error (HTTP {response.status_code}). Please try again later.")
    try:
        return response.json()["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("The AI could not create cards from this PDF. Try a clearer or shorter document.") from exc


def extract_pdf_content(pdf_path):
    doc = fitz.open(pdf_path)
    if len(doc) > MAX_PAGES:
        doc.close()
        raise ValueError(f"This PDF has more than {MAX_PAGES} pages. Please upload a shorter PDF.")
    parts = []
    text_pages = []
    scanned_images = []
    for page_no, page in enumerate(doc, start=1):
        page_text = page.get_text("text").strip()
        if len(page_text) >= 40:
            text_pages.append(f"PAGE {page_no}:\n{page_text}")
        else:
            pix = page.get_pixmap(matrix=fitz.Matrix(1.35, 1.35), alpha=False)
            png_bytes = pix.tobytes("png")
            # Keep each page image reasonably small for API transfer.
            if len(png_bytes) > 3_000_000:
                pix = page.get_pixmap(matrix=fitz.Matrix(1.0, 1.0), alpha=False)
                png_bytes = pix.tobytes("png")
            scanned_images.append((page_no, png_bytes))
    doc.close()

    if text_pages:
        text = "\n\n".join(text_pages)[:MAX_TEXT_CHARS]
        parts.append({"text": "TEXT EXTRACTED FROM THE PDF:\n" + text})
    if scanned_images:
        parts.append({"text": "The following are scanned/image-only PDF pages. Read their visible text and use it as source material. Preserve the page order."})
        for page_no, image_bytes in scanned_images:
            parts.append({"text": f"Scanned PDF page {page_no}:"})
            parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(image_bytes).decode("ascii")}})
    if not text_pages and not scanned_images:
        raise ValueError("No readable pages were found in this PDF.")
    return parts


def generate_cards(parts):
    prompt = f"""You are creating revision notes for a student from the supplied PDF content and page images.
Create a small, useful set of topic-based revision flashcards. Do NOT create question-and-answer quiz cards.
The front of each card must be a short main-topic heading. The back must contain a clear, concise summary of the relevant content, including important steps, definitions, formulas, examples, or key points where present.
Use only information supported by the PDF. Do not invent missing details. Combine related ideas and avoid tiny subtopic cards. Choose the number of cards based on the amount of material: usually 2-5 cards for a short chapter and no more than 8 cards overall. Make each summary self-contained and easy to revise.
Return only JSON in this exact shape:
{{"title":"short document or chapter title","cards":[{{"topic":"main topic heading","summary":"revision summary with concise paragraphs or bullet-like lines"}}]}}
"""
    raw = gemini_request([{"text": prompt}] + parts)
    try:
        data = parse_json_response(raw)
    except Exception as exc:
        raise RuntimeError("The AI response could not be formatted into cards. Please try again.") from exc
    cards = []
    for item in data.get("cards", [])[:MAX_CARDS]:
        topic = str(item.get("topic", "")).strip()
        summary = str(item.get("summary", "")).strip()
        if topic and summary:
            cards.append({"topic": topic[:160], "summary": summary[:2200]})
    if not cards:
        raise RuntimeError("The AI did not find enough clear topics to make revision cards. Try another PDF.")
    title = str(data.get("title", "Your revision deck")).strip()[:120] or "Your revision deck"
    return title, cards


@app.errorhandler(413)
def too_large(_error):
    flash("That file is too large. Please upload a PDF smaller than 20 MB.")
    return redirect(url_for("home")), 303


@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML, cards=None, title="")


@app.route("/generate", methods=["POST"])
def generate():
    uploaded = request.files.get("pdf")
    if uploaded is None or not uploaded.filename:
        flash("Please choose a PDF file first.")
        return redirect(url_for("home"))
    filename = secure_filename(uploaded.filename)
    if not filename.lower().endswith(".pdf"):
        flash("Please upload a PDF file.")
        return redirect(url_for("home"))
    temp_path = None
    try:
        check_rate_limit(request.headers.get("X-Forwarded-For", request.remote_addr or "unknown").split(",")[0].strip())
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp:
            uploaded.save(temp.name)
            temp_path = temp.name
        with open(temp_path, "rb") as f:
            if f.read(5) != b"%PDF-":
                raise ValueError("This file does not look like a valid PDF. Please choose another file.")
        parts = extract_pdf_content(temp_path)
        title, cards = generate_cards(parts)
        return render_template_string(HTML, cards=cards, title=title)
    except Exception as exc:
        flash(str(exc))
        return redirect(url_for("home"))
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.route("/health")
def health():
    return {"status": "ok", "service": "SnapCard AI"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
