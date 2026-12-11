
import os
import re
import tempfile

import fitz
import pytesseract
from PIL import Image
from flask import Flask, request, render_template_string, flash, redirect, url_for
from io import BytesIO

app = Flask(__name__)
app.secret_key = "snapcard-secret-key"
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>SnapCard AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
    margin:0; padding:25px;
    font-family:Arial,sans-serif;
    background:#101528;color:white;text-align:center;
}
h1 {font-size:42px;color:#72e6c4}
.subtitle {color:#b8c2d9}
.panel {
    max-width:650px;margin:35px auto;padding:30px;
    background:#1b2540;border-radius:20px;
}
input {margin:20px;color:white}
button {
    padding:14px 25px;border:0;border-radius:10px;
    background:#7770ee;color:white;font-size:16px;
    cursor:pointer;
}
.grid {
    display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));
    gap:20px;max-width:1000px;margin:30px auto;
}
.card {height:260px;perspective:1000px;cursor:pointer}
.inner {
    position:relative;width:100%;height:100%;
    transition:transform .6s;transform-style:preserve-3d;
}
.card.flipped .inner {transform:rotateY(180deg)}
.face {
    position:absolute;inset:0;padding:22px;box-sizing:border-box;
    border-radius:18px;background:#263858;
    backface-visibility:hidden;display:flex;
    flex-direction:column;justify-content:space-between;
    overflow:auto;
}
.back {transform:rotateY(180deg);background:#17464a}
.topic {font-size:21px;font-weight:bold}
.summary {text-align:left;white-space:pre-wrap;line-height:1.5}
.small {color:#b8c2d9;font-size:12px}
</style>
</head>
<body>
<h1>✦ SnapCard</h1>
<p class="subtitle">Turn your PDF into topic-based revision cards.</p>

<div class="panel">
<form method="POST" action="/generate" enctype="multipart/form-data">
<input type="file" name="pdf" accept=".pdf" required>
<br>
<button type="submit">Create Revision Cards →</button>
</form>
<p class="small">Text PDFs and scanned PDFs supported. Maximum 20 pages.</p>
</div>

{% with messages=get_flashed_messages() %}
{% for message in messages %}
<p>{{message}}</p>
{% endfor %}
{% endwith %}

{% if cards %}
<h2>{{title}}</h2>
<p class="small">Tap a card to flip it.</p>
<div class="grid">
{% for card in cards %}
<div class="card" onclick="this.classList.toggle('flipped')">
<div class="inner">
<div class="face">
<div class="small">TOPIC {{loop.index}}</div>
<div class="topic">{{card.topic}}</div>
<div class="small">Tap to reveal notes ↻</div>
</div>
<div class="face back">
<div class="small">REVISION NOTES</div>
<div class="summary">{{card.summary}}</div>
<div class="small">Tap to return ↻</div>
</div>
</div>
</div>
{% endfor %}
</div>
{% endif %}
</body>
</html>
"""

def extract_text(path):
    doc = fitz.open(path)
    if len(doc) > 20:
        raise ValueError("Please upload a PDF with 20 pages or fewer.")

    pages = []

    for page in doc:
        text = page.get_text("text").strip()

        if len(text) < 35:
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
            image = Image.open(
                BytesIO(pix.tobytes("png"))
            ).convert("RGB")
            text = pytesseract.image_to_string(image, lang="eng")

        if text.strip():
            pages.append(text)

    doc.close()
    return "\n\n".join(pages)


def make_cards(text):
    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
    ]
    lines = [line for line in lines if line]

    # Detect likely headings.
    heading_indexes = []

    for i, line in enumerate(lines):
        words = line.split()

        if len(words) > 10 or len(line) > 90:
            continue

        numbered = bool(
            re.match(r"^(\d+(\.\d+)*[.)]?|[IVXLC]+[.)])\s+", line, re.I)
        )
        uppercase = (
            len(line) > 4 and line.upper() == line
            and any(c.isalpha() for c in line)
        )
        title_case = line.istitle() and len(words) <= 8

        if numbered or uppercase or title_case:
            heading_indexes.append(i)

    sections = []

    if len(heading_indexes) >= 2:
        for j, start in enumerate(heading_indexes):
            end = (
                heading_indexes[j + 1]
                if j + 1 < len(heading_indexes)
                else len(lines)
            )
            heading = lines[start]
            body = " ".join(lines[start + 1:end])

            if len(body) > 100:
                sections.append((heading, body))

    # Fallback: divide the text into a small number of topic groups.
    if not sections:
        paragraphs = [
            p.strip().replace("\n", " ")
            for p in re.split(r"\n\s*\n", text)
            if len(p.strip()) > 80
        ]

        if not paragraphs:
            paragraphs = [
                " ".join(lines[i:i + 12])
                for i in range(0, len(lines), 12)
            ]

        if not paragraphs:
            raise ValueError("No readable content found in this PDF.")

        count = min(5, max(2, len(paragraphs) // 2))
        groups = [[] for _ in range(min(count, len(paragraphs)))]

        for i, paragraph in enumerate(paragraphs):
            groups[min(len(groups)-1, i * len(groups) // len(paragraphs))].append(paragraph)

        for i, group in enumerate(groups):
            body = " ".join(group)
            topic = body.split(".")[0][:65]
            if len(topic.split()) > 9 or len(topic) < 4:
                topic = f"Main Topic {i + 1}"
            sections.append((topic, body))

    cards = []

    for heading, body in sections[:8]:
        sentences = re.split(r"(?<=[.!?])\s+", body)
        summary = "\n\n".join(sentences[:8]).strip()

        if summary:
            cards.append({
                "topic": heading,
                "summary": summary[:1200]
            })

    if not cards:
        raise ValueError("Could not create revision cards from this PDF.")

    return cards


@app.route("/")
def home():
    return render_template_string(HTML, cards=None, title="")


@app.route("/generate", methods=["POST"])
def generate():
    uploaded = request.files.get("pdf")

    if not uploaded or not uploaded.filename.lower().endswith(".pdf"):
        flash("Please select a valid PDF.")
        return redirect(url_for("home"))

    path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
            uploaded.save(f.name)
            path = f.name

        text = extract_text(path)

        if len(text.strip()) < 80:
            raise ValueError("Not enough readable text found.")

        cards = make_cards(text)
        title = uploaded.filename.rsplit(".", 1)[0]

        return render_template_string(
            HTML, cards=cards, title=title
        )

    except Exception as error:
        flash("Could not process PDF: " + str(error))
        return redirect(url_for("home"))

    finally:
        if path and os.path.exists(path):
            os.remove(path)


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
