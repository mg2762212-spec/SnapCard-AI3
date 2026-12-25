
from flask import Flask, render_template_string
import os

app = Flask(__name__)

DETECTOR_URL = "https://amritrajbhagat31-plant-disease-detector.static.hf.space/index.html"

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>PlantCare AI | Smart Leaf Health Assistant</title>

<style>
:root {
    --green: #1f6b45;
    --deep: #123d2b;
    --mint: #eaf5ed;
    --cream: #fbfdf9;
    --ink: #193126;
    --muted: #66776d;
}

* { box-sizing: border-box; }

body {
    margin: 0;
    background: var(--cream);
    color: var(--ink);
    font-family: Arial, sans-serif;
}

header {
    padding: 18px 7%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: white;
    border-bottom: 1px solid #e5eee6;
    position: sticky;
    top: 0;
    z-index: 2;
}

.brand {
    font-size: 22px;
    font-weight: bold;
    color: var(--deep);
}

.tag {
    color: var(--green);
    background: var(--mint);
    padding: 8px 12px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: bold;
}

main {
    max-width: 1100px;
    margin: auto;
    padding: 30px 22px 60px;
}

.hero {
    display: grid;
    grid-template-columns: 1.2fr .8fr;
    gap: 25px;
    align-items: center;
    padding: 25px 0 40px;
}

.eyebrow {
    color: var(--green);
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-size: 12px;
}

h1 {
    font-size: clamp(36px, 6vw, 60px);
    line-height: 1.05;
    color: var(--deep);
    margin: 14px 0;
}

.hero p {
    color: var(--muted);
    font-size: 17px;
    line-height: 1.7;
}

.hero-art {
    background: linear-gradient(145deg, #e3f2e5, #f6f8df);
    border-radius: 25px;
    min-height: 220px;
    display: grid;
    place-items: center;
    font-size: 95px;
}

.btn {
    display: inline-block;
    background: var(--green);
    color: white;
    text-decoration: none;
    padding: 13px 19px;
    border-radius: 12px;
    font-weight: bold;
    margin: 8px 8px 0 0;
}

.btn.secondary {
    background: var(--mint);
    color: var(--deep);
}

.panel {
    background: white;
    border: 1px solid #e3ece4;
    border-radius: 22px;
    padding: 22px;
    box-shadow: 0 10px 35px #163e2410;
}

.section-title {
    font-size: 27px;
    color: var(--deep);
    margin: 0 0 8px;
}

.sub {
    color: var(--muted);
    line-height: 1.6;
    margin-bottom: 18px;
}

.detector {
    display: block;
    width: 100%;
    height: 760px;
    border: 1px solid #e3ece4;
    border-radius: 14px;
    background: white;
}

.notice {
    font-size: 13px;
    color: #52685a;
    line-height: 1.6;
    background: #f4f6f2;
    padding: 14px;
    border-radius: 12px;
    margin-top: 16px;
}

.plants {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-top: 18px;
}

.plant {
    background: white;
    border: 1px solid #e5eee6;
    padding: 16px;
    border-radius: 15px;
    font-weight: bold;
}

.plant small {
    display: block;
    color: var(--muted);
    font-weight: normal;
    margin-top: 5px;
}

.tips {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin-top: 18px;
}

.tip {
    background: var(--mint);
    border-radius: 16px;
    padding: 18px;
}

.tip b {
    display: block;
    color: var(--deep);
    margin-bottom: 7px;
}

.tip p {
    color: #52685a;
    font-size: 14px;
    line-height: 1.55;
}

footer {
    text-align: center;
    padding: 25px;
    color: #718078;
    font-size: 13px;
}

@media(max-width:760px) {
    .hero { grid-template-columns: 1fr; }
    .hero-art { min-height: 150px; font-size: 75px; }
    .plants { grid-template-columns: repeat(2, 1fr); }
    .tips { grid-template-columns: 1fr; }
    header { padding: 15px 5%; }
    .detector { height: 760px; }
}
</style>
</head>

<body>

<header>
    <div class="brand">🌿 PlantCare AI</div>
    <div class="tag">CLASS 12 AI CAPSTONE</div>
</header>

<main>

<section class="hero">
    <div>
        <div class="eyebrow">Smarter plant care starts here</div>

        <h1>Give your plants<br>
        the care they deserve.</h1>

        <p>
        Upload a clear photo of a single plant leaf to explore
        an AI prediction of its possible condition, then learn
        simple ways to care for your plant.
        </p>

        <a class="btn" href="#detector">Try Leaf Detection ↓</a>
    </div>

    <div class="hero-art">🪴</div>
</section>

<section id="detector" class="panel">

    <h2 class="section-title">AI Leaf Health Detector</h2>

    <p class="sub">
        Upload one clear, well-lit leaf photo in the detector below.
    </p>

    <a class="btn" href="{{ detector_url }}" target="_blank"
       rel="noopener">
       Open Detector in New Tab ↗
    </a>

    <iframe
        class="detector"
        src="{{ detector_url }}"
        title="Plant Disease Detector"
        loading="eager"
        allow="camera; clipboard-read; clipboard-write"
        referrerpolicy="strict-origin-when-cross-origin">
    </iframe>

    <div class="notice">
        <b>Important:</b> This is an educational demonstration.
        AI predictions can be wrong. Do not use the result alone
        to decide how to treat a plant.
        If the detector does not load, use the Open Detector button.
    </div>

</section>

<section style="margin-top:36px">

    <h2 class="section-title">Plants Covered by the Model</h2>

    <p class="sub">
        The model supports 38 categories across 14 crops.
        These are examples.
    </p>

    <div class="plants">

        <div class="plant">🍅 Tomato
            <small>Leaf health categories</small>
        </div>

        <div class="plant">🥔 Potato
            <small>Leaf health categories</small>
        </div>

        <div class="plant">🫑 Pepper / Capsicum
            <small>Leaf health categories</small>
        </div>

        <div class="plant">🍇 Grape
            <small>Leaf health categories</small>
        </div>

        <div class="plant">🌽 Corn
            <small>Leaf health categories</small>
        </div>

        <div class="plant">🍎 Apple
            <small>Leaf health categories</small>
        </div>

        <div class="plant">🍓 Strawberry
            <small>Leaf health categories</small>
        </div>

        <div class="plant">🍒 Cherry
            <small>Leaf health categories</small>
        </div>

    </div>
</section>

<section style="margin-top:36px">

    <h2 class="section-title">Basic Plant-Care Reminders</h2>

    <div class="tips">

        <div class="tip">
            <b>☀️ Check Sunlight</b>
            <p>Learn the light needs of your plant and avoid
            sudden changes in its location.</p>
        </div>

        <div class="tip">
            <b>💧 Water Thoughtfully</b>
            <p>Check the soil before watering. Different plants
            need different watering routines.</p>
        </div>

        <div class="tip">
            <b>🔎 Inspect Leaves</b>
            <p>Look at both sides of leaves regularly and seek
            expert advice if symptoms spread.</p>
        </div>

    </div>
</section>

</main>

<footer>
    PlantCare AI · A Student Learning Project · SDG 15: Life on Land
</footer>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(
        PAGE,
        detector_url=DETECTOR_URL
    )

@app.route("/health")
def health():
    return {
        "status": "ok",
        "app": "PlantCare AI"
    }

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
