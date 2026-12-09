#!/usr/bin/env python3
"""Converts a Markdown report to HTML + PDF with images embedded.

Usage: md2pdf.py report.md
Images referenced with relative paths (e.g. ../Screenshots/01.png) are inlined as
base64 so the HTML is self-contained, then LibreOffice renders the PDF next to it.
"""
import base64
import mimetypes
import os
import re
import subprocess
import sys

import markdown
from PIL import Image

CSS = """
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45;
       color: #222; max-width: 960px; margin: auto; }
h1 { font-size: 20pt; color: #1f3a5f; border-bottom: 3px solid #1f3a5f; padding-bottom: 4px; }
h2 { font-size: 15pt; color: #1f3a5f; border-bottom: 1px solid #c8d3e0; margin-top: 22px; }
h3 { font-size: 12pt; color: #2c4f7c; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; background: #f2f4f7; }
pre { background: #f2f4f7; border: 1px solid #d8dde5; padding: 8px; font-size: 8.5pt;
      white-space: pre-wrap; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9.5pt; }
th, td { border: 1px solid #b9c3d0; padding: 4px 6px; text-align: left; vertical-align: top; }
th { background: #e6ecf3; }
img { max-width: 100%; border: 1px solid #999; }
p.caption, em.caption { font-size: 9pt; color: #555; }
"""


def inline_images(html, base_dir):
    def repl(m):
        src = m.group(2)
        path = os.path.normpath(os.path.join(base_dir, src.replace('%20', ' ')))
        if not os.path.isfile(path):
            print(f'WARNING missing image {path}', file=sys.stderr)
            return m.group(0)
        mime = mimetypes.guess_type(path)[0] or 'image/png'
        data = base64.b64encode(open(path, 'rb').read()).decode()
        # LibreOffice ignores CSS max-width, so give every image an explicit width that fits
        # an A4 page: full text width, or narrower for tall images so they fit the height
        w, h = Image.open(path).size
        width = min(620, int(820 * w / h))
        return f'{m.group(1)}data:{mime};base64,{data}{m.group(3)} width="{width}"'
    return re.sub(r'(<img[^>]*src=")([^"]+)(")', repl, html)


def main():
    md_path = os.path.abspath(sys.argv[1])
    base = os.path.dirname(md_path)
    body = markdown.markdown(open(md_path, encoding='utf-8').read(),
                             extensions=['tables', 'fenced_code', 'toc', 'sane_lists'])
    title = re.search(r'<h1[^>]*>(.*?)</h1>', body)
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>'
            f'{re.sub("<[^>]+>", "", title.group(1)) if title else "Report"}</title>'
            f'<style>{CSS}</style></head><body>{inline_images(body, base)}</body></html>')
    html_path = os.path.splitext(md_path)[0] + '.html'
    open(html_path, 'w', encoding='utf-8').write(html)
    # LibreOffice writes into a local temp dir first (vboxsf does not like its lock files)
    tmp = os.path.expanduser('~/.evidence_rec/pdf')
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf:writer_web_pdf_Export',
                    '--outdir', tmp, html_path], check=True, capture_output=True)
    pdf = os.path.join(tmp, os.path.basename(os.path.splitext(md_path)[0]) + '.pdf')
    out = os.path.splitext(md_path)[0] + '.pdf'
    with open(pdf, 'rb') as src, open(out, 'wb') as dst:
        dst.write(src.read())
    print(f'wrote {html_path}\nwrote {out}')


if __name__ == '__main__':
    main()
