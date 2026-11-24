#!/usr/bin/env python3
"""Generate project pages, category pages, the Work page and homepage cards from projects.json.

Run from anywhere:  python3 scripts/build.py
Edit scripts/projects.json (titles, summaries, durations, tools) and re-run.
Case-study images live in assets/case/<case>/<case>-NN.webp (see scripts/slice.sh).
A project is only published once its card or cover image exists, so half-imported
projects never show up as broken cards.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "scripts" / "projects.json").read_text())
CATS = DATA["categories"]


def exists(rel):
    return bool(rel) and (ROOT / rel).exists()


def card_img(p):
    return p["card"] if exists(p.get("card")) else p.get("cover")


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '  <link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600'
         '&family=Oswald:wght@400;500;700&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">')

ARROW = ('<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4 12L12 4m0 0H5.5M12 4v6.5" '
         'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
BACK = ('<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M13 8H3m0 0l4.5-4.5M3 8l4.5 4.5" '
        'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

e = html.escape


def head(title, desc, prefix):
    return f"""<!doctype html>
<html lang="en" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="theme-color" content="#0a0a12">
  <link rel="icon" href="{prefix}assets/img/favicon.svg" type="image/svg+xml">
  {FONTS}
  <link rel="stylesheet" href="{prefix}css/style.css">
  <script>document.documentElement.classList.remove('no-js')</script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <div class="top-bar" aria-hidden="true"></div>
"""


def nav(prefix, current=None):
    def link(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<li><a href="{prefix}{href}"{cur}>{label}</a></li>'
    return f"""  <nav class="nav" aria-label="Primary">
    <a class="nav__logo grad-text" href="{prefix}index.html" aria-label="Swetha S J — home">SJ</a>
    <button class="nav__toggle" aria-expanded="false" aria-controls="nav-links" aria-label="Menu"><span></span></button>
    <ul class="nav__links" id="nav-links">
      {link("work.html", "Work", "work")}
      {link("index.html#projects", "Projects", "projects")}
      {link("index.html#process", "Process", "process")}
      {link("index.html#experience", "Experience", "experience")}
      {link("index.html#about", "About", "about")}
    </ul>
    <a class="btn btn--grad" href="{prefix}index.html#contact">Let’s Talk</a>
  </nav>
"""


def foot(prefix):
    return f"""  <footer class="footer">Swetha S J — Product Designer. Physical Products × Digital Experiences.</footer>
  <script src="{prefix}js/main.js" defer></script>
</body>
</html>
"""


def card(p, prefix):
    return f"""<a class="project-card reveal" href="{prefix}projects/{p['slug']}.html" data-category="{p['category']}">
            <div class="project-card__media"><img src="{prefix}{card_img(p)}" alt="{e(p['title'])}" loading="lazy" width="1000" height="666"></div>
            <div class="project-card__body">
              <div class="project-card__head">
                <h3 class="project-card__title">{e(p['title'])}</h3>
                <span class="project-card__arrow">{ARROW}</span>
              </div>
              <p class="project-card__tag">{e(CATS[p['category']]['name'])}</p>
              <p class="project-card__desc">{e(p['summary'])}</p>
            </div>
          </a>"""


def cover(p, prefix):
    return f"""<a class="cover reveal" href="{prefix}projects/{p['slug']}.html">
            <span class="cover__img"><img src="{prefix}{p['cover']}" alt="{e(p['title'])}" loading="lazy" width="299" height="500"></span>
            <span class="cover__text">{e(p['summary'])}</span>
          </a>"""


def case_images(p):
    folder = p.get("case", p["slug"])
    return sorted((ROOT / "assets" / "case" / folder).glob(f"{folder}-*.webp"))


ALL = DATA["projects"]
def ready(p):
    has_image = exists(p.get("card")) or exists(p.get("cover"))
    # older homepage projects may show a placeholder page; new ones wait for their case study
    return has_image and (p.get("home") or bool(case_images(p)))


PROJECTS = [p for p in ALL if ready(p)]
SKIPPED = [p["title"] for p in ALL if p not in PROJECTS]


def image_size(path):
    """Read width/height from a WebP header (VP8, VP8L or VP8X)."""
    b = path.read_bytes()[:30]
    kind = b[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8L":
        bits = int.from_bytes(b[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def project_page(i, p):
    prefix = "../"
    cat = CATS[p["category"]]
    meta = [cat["name"]]
    if p.get("duration"):
        meta.append(p["duration"])
    meta += p.get("tools", [])
    chips = "\n        ".join(f'<span class="chip">{e(m)}</span>' for m in meta)

    imgs = case_images(p)
    if imgs:
        tags = []
        for n, img in enumerate(imgs):
            w, h = image_size(img)
            rel = img.relative_to(ROOT).as_posix()
            load = 'fetchpriority="high"' if n == 0 else 'loading="lazy" decoding="async"'
            alt = f'{p["title"]} case study' if n == 0 else ""
            tags.append(f'<img src="{prefix}{rel}" width="{w}" height="{h}" alt="{e(alt)}" {load}>')
        narrow = " case__frame--narrow" if p.get("narrow") else ""
        body = (f'<section class="case" aria-label="{e(p["title"])} case study">\n'
                f'      <div class="case__frame{narrow}">\n        ' + "\n        ".join(tags) +
                "\n      </div>\n    </section>")
    else:
        body = (f'<section class="case case--pending" aria-label="{e(p["title"])}">\n'
                f'      <div class="case__frame case__frame--narrow"><img src="{prefix}{card_img(p)}" alt="{e(p["title"])}"></div>\n'
                f'    </section>\n'
                f'    <p class="case-note">The full case study for this project is on its way.</p>')

    prev_p = PROJECTS[i - 1]
    next_p = PROJECTS[(i + 1) % len(PROJECTS)]
    out = head(f"{p['title']} — Swetha S J", p["summary"], prefix)
    out += nav(prefix)
    out += f"""
  <main id="main">
    <header class="page-head">
      <div class="container">
        <a class="page-head__back" href="{prefix}{cat['page']}.html">{BACK} {e(cat['name'])}</a>
        <h1 class="page-head__title">{e(p['title'])}</h1>
        <p class="page-head__lead">{e(p['summary'])}</p>
        <div class="page-head__meta">
        {chips}
        </div>
      </div>
    </header>

    {body}

    <div class="container">
      <nav class="case-nav" aria-label="More projects">
        <a href="{prev_p['slug']}.html"><span class="label">Previous</span><p class="name">{e(prev_p['title'])}</p></a>
        <a class="next" href="{next_p['slug']}.html"><span class="label">Next</span><p class="name">{e(next_p['title'])}</p></a>
      </nav>
    </div>
  </main>

"""
    out += foot(prefix)
    return out


def category_page(key):
    cat = CATS[key]
    items = [p for p in PROJECTS if p["category"] == key]
    featured = [p for p in items if p.get("featured") and exists(p.get("cover"))]
    others = [p for p in items if p not in featured]
    covers_html = ""
    if featured:
        covers_html = ('<div class="covers">\n          ' +
                       "\n          ".join(cover(p, "") for p in featured) + "\n        </div>")
    others_html = ""
    if others:
        others_html = f"""
    <section class="container cat-more" aria-labelledby="more-title">
      <span class="eyebrow">More {e(cat['name'])}</span>
      <h2 class="section-title" id="more-title">More things <span class="accent">I’ve worked on.</span></h2>
      <div class="project-grid">
          {"\n          ".join(card(p, "") for p in others)}
      </div>
    </section>"""
    out = head(f"{cat['name']} — Swetha S J", cat["lead"], "")
    out += nav("", "work")
    out += f"""
  <main id="main">
    <header class="page-head page-head--center">
      <div class="container">
        <a class="page-head__back" href="index.html#work">{BACK} Three worlds</a>
        <h1 class="page-head__title">{e(cat['title'])}</h1>
        <p class="page-head__lead">{e(cat['lead'])}</p>
        {covers_html}
      </div>
    </header>
{others_html}
  </main>

"""
    out += foot("")
    return out


def work_page():
    buttons = ['<button type="button" data-filter="all" aria-pressed="true">All</button>']
    buttons += [f'<button type="button" data-filter="{k}" aria-pressed="false">{e(v["name"])}</button>' for k, v in CATS.items()]
    cards = "\n          ".join(card(p, "") for p in PROJECTS)
    button_html = "\n          ".join(buttons)
    out = head("Work — Swetha S J", "Product design, UI/UX and graphic design projects by Swetha S J.", "")
    out += nav("", "work")
    out += f"""
  <main id="main">
    <header class="page-head">
      <div class="container">
        <span class="eyebrow">Work</span>
        <h1 class="section-title">Three worlds. <span class="accent">One design mind.</span></h1>
        <div class="filters" role="group" aria-label="Filter projects">
          {button_html}
        </div>
      </div>
    </header>
    <section class="container" aria-label="Projects">
      <div class="project-grid work-grid">
          {cards}
      </div>
    </section>
  </main>

"""
    out += foot("")
    return out


def update_home():
    path = ROOT / "index.html"
    src = path.read_text()
    cards = "\n          ".join(card(p, "") for p in PROJECTS if p.get("home"))
    src, n = re.subn(r"(<!-- cards:start[^>]*-->).*?(<!-- cards:end -->)",
                     lambda m: f"{m.group(1)}\n          {cards}\n          {m.group(2)}", src, flags=re.S)
    if n != 1:
        raise SystemExit("index.html: cards markers not found")
    # wheel panels open their category page
    for key, cat in CATS.items():
        src = re.sub(rf'href="(?:work\.html#{key}|{cat["page"]}\.html)"', f'href="{cat["page"]}.html"', src)
    path.write_text(src)


def main():
    (ROOT / "projects").mkdir(exist_ok=True)
    keep = set()
    for i, p in enumerate(PROJECTS):
        name = f"{p['slug']}.html"
        keep.add(name)
        (ROOT / "projects" / name).write_text(project_page(i, p))
        print(f"projects/{name}  ({len(case_images(p))} case images)")
    for stale in (ROOT / "projects").glob("*.html"):
        if stale.name not in keep:
            stale.unlink()
            print(f"removed stale projects/{stale.name}")
    for key, cat in CATS.items():
        (ROOT / f"{cat['page']}.html").write_text(category_page(key))
        print(f"{cat['page']}.html")
    (ROOT / "work.html").write_text(work_page())
    print("work.html")
    update_home()
    print("index.html updated")
    if SKIPPED:
        print("waiting for images (not published yet):", ", ".join(SKIPPED))


if __name__ == "__main__":
    main()
