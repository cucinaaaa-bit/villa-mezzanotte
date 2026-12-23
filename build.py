#!/usr/bin/env python3
"""Assembla src/app.html + engine.js + qrcode.js in un unico index.html (pronto per GitHub Pages)."""
import pathlib
root = pathlib.Path(__file__).resolve().parent
src = root / 'src'
html = (src / 'app.html').read_text(encoding='utf-8')
html = html.replace('/*QRLIB*/', (src / 'qrcode.js').read_text(encoding='utf-8'))
html = html.replace('/*ENGINE*/', (src / 'engine.js').read_text(encoding='utf-8'))
out = root / 'docs'
out.mkdir(exist_ok=True)
(out / 'index.html').write_text(html, encoding='utf-8')
(out / '.nojekyll').write_text('', encoding='utf-8')
(root / 'index.html').write_text(html, encoding='utf-8')
(root / '.nojekyll').write_text('', encoding='utf-8')
jsqr = (src / 'jsQR.js').read_text(encoding='utf-8')  # lettore QR di riserva, caricato solo quando serve
for d in (root, out):
    (d / 'jsQR.js').write_text(jsqr, encoding='utf-8')
print('OK ->', root / 'index.html', 'and', out / 'index.html', len(html), 'bytes')
