"""Render the maintained participant Markdown into the existing site's guide style."""
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
lines=(ROOT/'SQL_REFERENCE.md').read_text().splitlines();out=[];code=False;section=False;in_list=False
for line in lines:
 if line.startswith('```'):
  if in_list:out.append('</ul>');in_list=False
  if code:out.append('</code></pre>');code=False
  else:out.append('<pre><code>');code=True
  continue
 if code:out.append(escape(line)+'\n');continue
 if line.startswith('- '):
  if not in_list:out.append('<ul>');in_list=True
  out.append('<li>'+escape(line[2:])+'</li>');continue
 if in_list:out.append('</ul>');in_list=False
 if line.startswith('# '):out.append('<h1>'+escape(line[2:])+'</h1>')
 elif line.startswith('## '):
  if section:out.append('</section>')
  out.append('<section class="panel"><h2>'+escape(line[3:])+'</h2>');section=True
 elif line:out.append('<p>'+escape(line)+'</p>')
if in_list:out.append('</ul>')
if section:out.append('</section>')
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Field guide · CSC101:Investigation</title><link rel="stylesheet" href="/style.css"></head><body><main><nav><a href="/">Home</a><a href="/investigation">Case map</a><a href="/leaderboard">Leaderboard</a></nav>'''+''.join(out)+'</main></body></html>'
(ROOT/'static/reference.html').write_text(html)
