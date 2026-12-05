"""Builds the single-file app: src/index.html + fonts + Bible text -> index.html.

Usage: python3 build/build.py <data-dir> <fonts-dir>
  data-dir holds bsb.json, web.json, kjv.json (from parse_bibles.py and redletter_bsb.py)
  fonts-dir holds the @fontsource woff2 files (OFL 1.1)
"""
import base64, gzip, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_FILES = [  # (family, weight, style, file)
    ("Orbitron", 500, "normal", "orbitron-latin-500-normal.woff2"),
    ("Orbitron", 700, "normal", "orbitron-latin-700-normal.woff2"),
    ("Exo 2", 400, "normal", "exo-2-latin-400-normal.woff2"),
    ("Exo 2", 600, "normal", "exo-2-latin-600-normal.woff2"),
    ("Exo 2", 800, "italic", "exo-2-latin-800-italic.woff2"),
]
VERSIONS = {"BSB": "bsb.json", "WEB": "web.json", "KJV": "kjv.json"}

def font_css(fonts_dir):
    rules = []
    for family, weight, style, name in FONT_FILES:
        data = base64.b64encode((fonts_dir / name).read_bytes()).decode()
        rules.append(f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: {style}; font-display: swap; src: url(data:font/woff2;base64,{data}) format("woff2"); }}')
    return "\n  ".join(rules)

def data_js(data_dir):
    packed = {}
    for version_id, name in VERSIONS.items():
        raw = (data_dir / name).read_bytes()
        json.loads(raw)  # must be valid JSON before it ships
        packed[version_id] = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()
    return json.dumps(packed)

def main():
    data_dir, fonts_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    page = (ROOT / "src" / "index.html").read_text()
    for marker in ("/*@FONTS@*/", "/*@DATA@*/{}"):
        assert page.count(marker) == 1, marker
    page = page.replace("/*@FONTS@*/", font_css(fonts_dir)).replace("/*@DATA@*/{}", data_js(data_dir))
    (ROOT / "index.html").write_text(page)
    print("index.html", round(len(page) / 1e6, 2), "MB")

if __name__ == "__main__":
    main()
