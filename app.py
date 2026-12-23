from flask import Flask, render_template_string
import os

app = Flask(__name__)

# Official app host shown by the Hugging Face Space page.
DETECTOR_URL = "https://amritrajbhagat31-plant-disease-detector.static.hf.space/"
SPACE_PAGE_URL = "https://huggingface.co/spaces/amritrajbhagat31/plant-disease-detector"

PAGE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PlantCare AI | Smart Leaf Health Assistant</title>
<style>
:root{--green:#1f6b45;--deep:#123d2b;--mint:#eaf5ed;--cream:#fbfdf9;--ink:#193126;--muted:#66776d}
*{box-sizing:border-box}body{margin:0;background:var(--cream);color:var(--ink);font-family:Arial,system-ui,sans-serif}
header{padding:18px 7%;display:flex;align-items:center;justify-content:space-between;background:#fff;border-bottom:1px solid #e5eee6;position:sticky;top:0;z-index:2}
.brand{font-size:20px;font-weight:800;color:var(--deep)}.brand span{color:#5c9b68}.tag{font-size:12px;color:var(--green);background:var(--mint);padding:7px 11px;border-radius:99px;font-weight:700}
main{max-width:1100px;margin:auto;padding:35px 22px 65px}.hero{display:grid;grid-template-columns:1.2fr .8fr;gap:28px;align-items:center;padding:25px 0 38px}.eyebrow{color:var(--green);font-weight:800;text-transform:uppercase;font-size:12px;letter-spacing:1.5px}h1{font-size:clamp(36px,6vw,60px);line-height:1.04;margin:14px 0;color:var(--deep)}.hero p{font-size:17px;line-height:1.7;color:var(--muted)}.hero-art{background:linear-gradient(145deg,#e3f2e5,#f6f8df);border-radius:28px;min-height:230px;display:grid;place-items:center;font-size:95px}
.btn{display:inline-block;background:var(--green);color:white;text-decoration:none;padding:13px 19px;border-radius:12px;font-weight:750;margin:8px 8px 0 0}.btn:hover{background:var(--deep)}.btn.secondary{background:#eaf5ed;color:var(--deep)}
.panel{background:#fff;border:1px solid #e3ece4;border-radius:22px;padding:22px;box-shadow:0 10px 35px #163e2410}.section-title{font-size:27px;color:var(--deep);margin:0 0 8px}.sub{color:var(--muted);line-height:1.6;margin:0 0 18px}.detector{display:block;width:100%;height:720px;border:1px solid #e3ece4;border-radius:14px;background:#f6f8f5}.notice{font-size:13px;color:#52685a;line-height:1.6;background:#f4f6f2;padding:14px 16px;border-radius:12px;margin-top:16px}
.plants{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:18px}.plant{background:#fff;border:1px solid #e5eee6;padding:16px;border-radius:15px;font-weight:700}.plant small{display:block;color:var(--muted);font-weight:500;margin-top:5px}.tips{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:18px}.tip{background:var(--mint);border-radius:16px;padding:18px}.tip b{display:block;color:var(--deep);margin-bottom:7px}.tip p{margin:0;color:#52685a;font-size:14px;line-height:1.55}footer{text-align:center;padding:25px;color:#718078;font-size:13px}
@media(max-width:760px){.hero{grid-template-columns:1fr}.hero-art{min-height:150px;font-size:75px}.plants{grid-template-columns:repeat(2,1fr)}.tips{grid-template-columns:1fr}.detector{height:760px}header{padding:15px 5%}}
</style></head><body>
<header><div class="brand">🌿 PlantCare<span> AI</span></div><div class="tag">CLASS 12 AI CAPSTONE</div></header>
<main>
<section class="hero"><div><div class="eyebrow">Smarter plant care starts here</div><h1>Give your plants<br>the care they deserve.</h1><p>Upload a clear photo of a single plant leaf to explore an AI prediction of its possible condition, then learn simple ways to care for your plant.</p><a class="btn" href="#detector">Try leaf detection ↓</a></div><div class="hero-art" aria-label="Plant illustration">🪴</div></section>
<section id="detector" class="panel"><h2 class="section-title">AI Leaf Health Detector</h2><p class="sub">Upload one clear, well-lit leaf photo in the detector below.</p>
<p><a class="btn" href="__DETECTOR_URL__" target="_blank" rel="noopener">Open AI detector directly ↗</a><a class="btn secondary" href="__SPACE_PAGE_URL__" target="_blank" rel="noopener">Open Hugging Face page ↗</a></p>
<iframe class="detector" src="__DETECTOR_URL__" title="Plant disease image classifier" loading="lazy" allow="camera; clipboard-read; clipboard-write"></iframe>
<div class="notice"><b>If you see a 404 inside the box:</b> use the green “Open AI detector directly” button above. The detector is hosted separately on Hugging Face, so an issue with that service does not mean this PlantCare AI website itself is broken. If the direct link also shows an error, the external detector needs attention from its owner; the website code cannot repair that external service.</div>
<div class="notice"><b>Important:</b> This is an educational demonstration. AI predictions can be wrong. Do not use the result alone to decide how to treat a plant.</div></section>
<section style="margin-top:36px"><h2 class="section-title">Plants covered by the model</h2><p class="sub">The model card describes 38 categories across 14 crops. These are examples.</p><div class="plants">
<div class="plant">🍅 Tomato<small>Leaf health categories</small></div><div class="plant">🥔 Potato<small>Leaf health categories</small></div><div class="plant">🫑 Pepper / Capsicum<small>Leaf health categories</small></div><div class="plant">🍇 Grape<small>Leaf health categories</small></div><div class="plant">🌽 Corn<small>Leaf health categories</small></div><div class="plant">🍎 Apple<small>Leaf health categories</small></div><div class="plant">🍓 Strawberry<small>Leaf health categories</small></div><div class="plant">🍒 Cherry<small>Leaf health categories</small></div></div></section>
<section style="margin-top:36px"><h2 class="section-title">Basic plant-care reminders</h2><div class="tips"><div class="tip"><b>☀️ Check sunlight</b><p>Learn the light needs of your plant and avoid sudden changes in its location.</p></div><div class="tip"><b>💧 Water thoughtfully</b><p>Check the soil before watering. Different plants need different watering routines.</p></div><div class="tip"><b>🔎 Inspect leaves</b><p>Look at both sides of leaves regularly and seek expert advice if symptoms spread.</p></div></div></section>
</main><footer>PlantCare AI · A student learning project · SDG 15: Life on Land</footer></body></html>'''

PAGE = PAGE.replace("__DETECTOR_URL__", DETECTOR_URL).replace("__SPACE_PAGE_URL__", SPACE_PAGE_URL)

@app.route("/")
def home():
    return render_template_string(PAGE)

@app.route("/health")
def health():
    return {"status": "ok", "app": "PlantCare AI"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
