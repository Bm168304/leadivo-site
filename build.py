# Builds the Leadivo site pages (Hebrew, RTL) from the texts below. Run: python3 build.py
import html, os, re

UPDATED = '20.12.2026'
EMAIL = 'info@leadivo.co.il'
MISSING = '<mark>[להשלים]</mark>'

CSS = """
:root{--ink:#1F2A22;--muted:#56604F;--bg:#F7F3EC;--card:#fff;--line:#E6DFD2;--sage:#3F6B4E;--cta:#E2703A}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 "Heebo","Assistant",system-ui,-apple-system,"Segoe UI",Arial,sans-serif}
a{color:var(--sage);font-weight:600}a:focus-visible,button:focus-visible{outline:3px solid var(--cta);outline-offset:2px}
.skip{position:absolute;right:-999px}.skip:focus{right:12px;top:12px;background:#fff;padding:8px 12px;z-index:9}
header{display:flex;justify-content:center;padding:28px 16px 8px}header img{height:34px;width:auto}
main{max-width:760px;margin:0 auto;padding:8px 20px 48px}
h1{font-size:2rem;line-height:1.25;margin:.6em 0 .2em}h2{font-size:1.45rem;margin:1.6em 0 .4em}h3{font-size:1.15rem;margin:1.4em 0 .3em}
.updated{color:var(--muted);margin:0 0 1.4em}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;margin:1em 0;font-size:.95rem}
th,td{text-align:right;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}th{background:#F1ECE3}
mark{background:#FBEFCF;padding:0 4px;border-radius:4px}
nav.docs{display:flex;flex-wrap:wrap;gap:10px 18px;justify-content:center;margin:2.5em 0 0;padding-top:1.5em;border-top:1px solid var(--line);font-size:.95rem}
.hero{text-align:center;padding:24px 0 8px}.hero p{color:var(--muted);font-size:1.1rem;max-width:560px;margin:0 auto}
.btn{display:inline-block;margin-top:18px;background:var(--sage);color:#fff;text-decoration:none;padding:12px 22px;border-radius:999px}
footer{text-align:center;color:var(--muted);font-size:.9rem;padding:0 16px 32px}
@media (prefers-color-scheme:dark){:root{--ink:#F1EEE6;--muted:#AEB5A8;--bg:#151B17;--card:#1E2620;--line:#2F3A32;--sage:#8DB89A}th{background:#26302A}mark{background:#3B3120}}
"""

def md(text):
    """Tiny markdown: ## / ###, '- ' lists, '| a | b |' tables, paragraphs, [להשלים…] marks, emails as links."""
    out, lines, i = [], text.strip().split('\n'), 0
    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r'\[להשלים[^\]]*\]', MISSING, s)
        s = s.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
        s = re.sub(r'\(/(privacy|terms|accessibility|lead-privacy|delete-data)\)', r'(<a href="/\1/">leadivo.co.il/\1</a>)', s)
        return s
    while i < len(lines):
        l = lines[i].strip()
        if not l: i += 1; continue
        if l.startswith('### '): out.append(f'<h3>{inline(l[4:])}</h3>'); i += 1; continue
        if l.startswith('## '): out.append(f'<h2>{inline(l[3:])}</h2>'); i += 1; continue
        if l.startswith('- '):
            items = []
            while i < len(lines) and lines[i].strip().startswith('- '):
                items.append(f'<li>{inline(lines[i].strip()[2:])}</li>'); i += 1
            out.append('<ul>' + ''.join(items) + '</ul>'); continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(set(c) <= set('-: ') for c in cells): rows.append(cells)
                i += 1
            head = '<tr>' + ''.join(f'<th scope="col">{inline(c)}</th>' for c in rows[0]) + '</tr>'
            body = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
            out.append(f'<table><thead>{head}</thead><tbody>{body}</tbody></table>'); continue
        out.append(f'<p>{inline(l)}</p>'); i += 1
    return '\n'.join(out)

def page(path, title, body, desc):
    nav = '<nav class="docs" aria-label="מסמכים"><a href="/">דף הבית</a><a href="/terms/">תנאי שימוש</a><a href="/privacy/">מדיניות פרטיות</a><a href="/accessibility/">הצהרת נגישות</a><a href="/delete-data/">מחיקת מידע</a><a href="mailto:%s">צור קשר</a></nav>' % EMAIL
    doc = f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="icon" href="/favicon.png"><style>{CSS}</style></head>
<body><a class="skip" href="#main">דילוג לתוכן</a>
<header><a href="/" aria-label="Leadivo – דף הבית"><img src="/logo.png" alt="Leadivo"></a></header>
<main id="main">{body}{nav}</main>
<footer>© 2026 Leadivo · לידיבו שיווק</footer></body></html>
'''
    full = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(doc)

def legal(path, title, desc, text):
    page(path, f'{title} – Leadivo', f'<h1>{title}</h1><p class="updated">עדכון אחרון: {UPDATED}</p>' + md(text), desc)

TERMS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texts/terms.md'), encoding='utf-8').read()
PRIVACY = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texts/privacy.md'), encoding='utf-8').read()
ACCESS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texts/accessibility.md'), encoding='utf-8').read()
DELETE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texts/delete-data.md'), encoding='utf-8').read()
LEADS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texts/lead-privacy.md'), encoding='utf-8').read()

legal('terms/index.html', 'תנאי שימוש', 'תנאי השימוש באפליקציית Leadivo', TERMS)
legal('privacy/index.html', 'מדיניות פרטיות', 'מדיניות הפרטיות של אפליקציית Leadivo', PRIVACY)
legal('accessibility/index.html', 'הצהרת נגישות', 'הצהרת הנגישות של אפליקציית Leadivo', ACCESS)
legal('delete-data/index.html', 'מחיקת החשבון והמידע', 'איך מוחקים את החשבון ואת המידע ב־Leadivo', DELETE)
legal('lead-privacy/index.html', 'פרטיות בטופס השארת פרטים', 'מה קורה לפרטים שהשארתם בטופס של עסק שמפרסם עם Leadivo', LEADS)
page('index.html', 'Leadivo – שיווק ברשתות לעסקים קטנים', '''
<section class="hero"><h1>שיווק ברשתות, בלי להיות משווקים</h1>
<p>Leadivo מציעה רעיונות לסרטונים לפי העסק שלכם, עוזרת לערוך ולפרסם באינסטגרם ובפייסבוק, ומרכזת את הלידים במקום אחד.</p>
<a class="btn" href="mailto:%s">רוצים לשמוע עוד? כתבו לנו</a></section>''' % EMAIL, 'Leadivo – רעיונות לתוכן, עריכה, פרסום ולידים לעסקים קטנים')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '404.html'), 'w', encoding='utf-8').write('<!DOCTYPE html><html lang="he" dir="rtl"><meta charset="utf-8"><title>הדף לא נמצא – Leadivo</title><meta http-equiv="refresh" content="0;url=/"><a href="/">לדף הבית</a></html>')
print('built')
