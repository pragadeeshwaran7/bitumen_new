# Swetha S J — Portfolio

Static site built from the "Swe's Portfolio" Figma file. No framework, no build step needed to host it.

## Preview locally
    python3 -m http.server 8765      # then open http://localhost:8765

## Deploy
Upload everything **except `design-source/` and `scripts/`** to any static host
(Netlify drop, Vercel, GitHub Pages, Cloudflare Pages).

## Editing projects
Project titles, summaries, durations and tools live in `scripts/projects.json`.
After editing, regenerate the project pages, `work.html` and the homepage cards:

    python3 scripts/build.py

## Adding / updating a case study
Export the Figma frame as PNG, then slice it into web images:

    scripts/slice.sh path/to/export.png assets/case/<name> <name>
    python3 scripts/build.py

(`<name>` must match the project's `case` value in projects.json — or its slug if `case` isn't set.)

## Still to fill in
- `index.html`: real email address and LinkedIn URL (search for `TODO`)
- `assets/Swetha-SJ-Resume.pdf`: add the resume file
