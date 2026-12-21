#!/usr/bin/env python3
"""Genera da terminale il Kit Stampa QR (HTML + SVG singoli) per una partita Villa Mezzanotte, senza spoiler."""
import argparse, pathlib, re, subprocess, json

ROOT = pathlib.Path(__file__).resolve().parent

def get_game_public_meta(code, base_url):
    js = f"""
    ObjC.import('Foundation');
    function loadFile(p) {{ return $.NSString.stringWithContentsOfFileEncodingError(p, 4, null).js; }}
    eval(loadFile({json.dumps(str(ROOT / 'src' / 'qrcode.js'))}));
    eval(loadFile({json.dumps(str(ROOT / 'src' / 'engine.js'))}));
    var g = this.VM.generate({json.dumps(code)});
    function mkQr(txt) {{ var q = qrcode(0, 'M'); q.addData(txt); q.make(); return q.createSvgTag({{cellSize:4, margin:2, scalable:true}}); }}
    var b = {json.dumps(base_url)};
    var cards = {{
      code: g.code,
      n: g.n,
      entry: {{ title: 'Villa Mezzanotte — Ingresso', code: g.code, sub: 'Inquadra per entrare nella partita', url: b + '#g=' + g.code, svg: mkQr(b + '#g=' + g.code) }},
      roles: g.act.map(function(i, idx) {{
        var c = this.VM.CHARS[i];
        var u = b + '#g=' + g.code + '&r=' + i;
        return {{ idx: idx + 1, id: i, name: c.name, role: c.role, look: this.VM.look(g, i), url: u, svg: mkQr(u) }};
      }}, this),
      clues: this.VM.CLUES.map(function(c) {{
        var pub = g.codes[c.k];
        var u = b + '#g=' + g.code + '&k=' + pub;
        return {{ key: c.k, act: c.act, title: c.title, code: pub, hide: c.hide, url: u, svg: mkQr(u) }};
      }})
    }};
    JSON.stringify(cards);
    """
    res = subprocess.run(['osascript', '-l', 'JavaScript', '-e', js], capture_output=True, text=True, check=True)
    return json.loads(res.stdout.strip())

def main():
    ap = argparse.ArgumentParser(description="Genera il Kit QR Code stampabile (Zero Spoiler)")
    ap.add_argument('--code', default='VILLA-3112-10', help='Codice partita es. VILLA-3112-10 (8, 9 o 10 giocatori)')
    ap.add_argument('--url', default='https://cucinaaaa-bit.github.io/villa-mezzanotte/', help='URL pubblico GitHub Pages')
    ap.add_argument('--out', default=str(ROOT / 'qr-kit'), help='Cartella di output')
    args = ap.parse_args()

    base = args.url.strip()
    if not base.endswith('/') and not base.endswith('.html'):
        base += '/'

    data = get_game_public_meta(args.code, base)
    outdir = pathlib.Path(args.out)
    svgdir = outdir / f"svg-{data['code']}"
    svgdir.mkdir(parents=True, exist_ok=True)

    # Salva SVG singoli
    (svgdir / "00-ingresso.svg").write_text(data['entry']['svg'], encoding='utf-8')
    for r in data['roles']:
        slug = re.sub(r'[^a-z0-9]+', '-', r['name'].lower()).strip('-')
        (svgdir / f"segnaposto-{r['idx']:02d}-{slug}.svg").write_text(r['svg'], encoding='utf-8')
    for idx, c in enumerate(data['clues'], 1):
        (svgdir / f"indizio-atto{c['act']}-{idx:02d}-{c['key']}.svg").write_text(c['svg'], encoding='utf-8')

    roman = ['I', 'II', 'III']
    roles_html = "".join(
        f"""<div class="qr-card"><span class="badge">SEGNAPOSTO #{r['idx']}</span>{r['svg']}
        <h4>{r['name']}</h4><div class="s">{r['role']}</div>
        <div class="s"><b>Dress code:</b> {r['look']}</div>
        <div class="cut">✂ Piega e metti sul piatto</div></div>"""
        for r in data['roles']
    )
    clues_html = "".join(
        f"""<div class="qr-card"><span class="badge">ATTO {roman[c['act']-1]}</span>{c['svg']}
        <h4>{c['title']}</h4><div class="k">{c['code']}</div>
        <div class="s">📍 {c['hide']}</div>
        <div class="cut">✂ Nascondi prima della cena</div></div>"""
        for c in data['clues']
    )

    sheet = f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<title>Kit QR Code — {data['code']} — Villa Mezzanotte</title>
<style>
body{{font-family:Georgia,serif;color:#111;max-width:980px;margin:18px auto;padding:0 14px;background:#faf7f5}}
h1{{color:#5e070b;text-align:center;margin-bottom:2px}}
.sub{{text-align:center;color:#555;font-style:italic;margin-top:0}}
h2{{color:#5e070b;border-bottom:2px solid #5e070b;padding-bottom:4px;margin-top:26px;page-break-before:always}}
h2.first{{page-break-before:auto}}
.qr-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.qr-card{{background:#fff;border:3px double #7a0c14;border-radius:12px;padding:12px;text-align:center;break-inside:avoid;page-break-inside:avoid}}
.qr-card svg{{width:100%;max-width:190px;height:auto}}
.qr-card h4{{margin:4px 0;color:#5e070b;font-size:1.15rem}}
.k{{font-family:monospace;font-weight:700;font-size:1.02rem;letter-spacing:1px}}
.s{{font-size:.76rem;color:#333;margin-top:2px}}
.cut{{font-size:.66rem;color:#7a1c1c;border-top:1px dashed #b98a8a;margin-top:8px;padding-top:4px;text-transform:uppercase}}
.badge{{display:inline-block;background:#5e070b;color:#fff;font-size:.68rem;padding:2px 8px;border-radius:99px;margin-bottom:4px;font-weight:700;letter-spacing:.5px}}
.bar{{background:#1c0d0d;color:#f3ece4;padding:12px 16px;border-radius:10px;display:flex;justify-content:space-between;align-items:center;gap:12px}}
.bar button{{background:#a10f16;color:#fff;border:0;border-radius:8px;padding:9px 14px;font-weight:700;cursor:pointer}}
@media print{{body{{background:#fff;margin:0}}.noprint{{display:none!important}}}}
</style></head><body>
<div class="bar noprint">
  <div><b>🎄 Kit Stampa QR (Zero Spoiler)</b> · Partita <code>{data['code']}</code> · URL: <code>{base}</code></div>
  <button onclick="window.print()">🖨️ Stampa / Salva PDF</button>
</div>
<h1>L'ultimo brindisi a Villa Mezzanotte</h1>
<p class="sub">🎄 Edizione Natale di Sangue · Kit QR Code Partita {data['code']} ({data['n']} giocatori) 🩸</p>

<h2 class="first">🕯️ 1. Cartello d'Ingresso (Centro Tavola)</h2>
<div class="qr-grid">
  <div class="qr-card"><span class="badge">INGRESSO</span>{data['entry']['svg']}
    <h4>Villa Mezzanotte</h4><div class="k">{data['code']}</div>
    <div class="s">{data['entry']['sub']}</div>
    <div class="cut">✂ Centro tavola / Ingresso</div>
  </div>
</div>

<h2>🎭 2. Segnaposto Invitati ({data['n']} Ruoli)</h2>
<div class="qr-grid">{roles_html}</div>

<h2>🩸 3. Indizi da Nascondere in Casa (5 Prove)</h2>
<div class="qr-grid">{clues_html}</div>
</body></html>"""

    out_html = outdir / f"Kit-QR-{data['code']}.html"
    out_html.write_text(sheet, encoding='utf-8')
    print(f"Kit HTML creato: {out_html}")
    print(f"SVG singoli ({1 + len(data['roles']) + len(data['clues'])} file) salvati in: {svgdir}")

if __name__ == '__main__':
    main()
