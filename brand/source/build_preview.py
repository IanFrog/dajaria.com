"""Packs the home page into one HTML file for review: python3 build_preview.py <site folder> <output.html>"""
import sys, re, base64, pathlib
r = pathlib.Path(sys.argv[1]); s = (r/'index.html').read_text()
b = lambda f, m: f"data:{m};base64," + base64.b64encode((r/f).read_bytes()).decode()
css = (r/'styles.css').read_text().replace('assets/fonts/archivo-latin.woff2', b('assets/fonts/archivo-latin.woff2', 'font/woff2'))
s = re.sub(r'\s*<link rel="(preload|manifest|apple-touch-icon|canonical)"[^>]*>', '', s); s = re.sub(r'\s*<link rel="icon" href="favicon.ico"[^>]*>', '', s)
s = s.replace('<link rel="stylesheet" href="styles.css?v=3">', f'<style>{css}</style>')
s = s.replace('  <script src="script.js?v=3" defer></script>\n', '').replace('</body>', f"<script>{(r/'script.js').read_text()}</script>\n</body>")
s = re.sub(r'(src|srcset|href)="(assets/[^"]+\.svg)"', lambda m: f'{m[1]}="{b(m[2], "image/svg+xml")}"', s)
pathlib.Path(sys.argv[2]).write_text(s)
