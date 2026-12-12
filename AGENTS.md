# Publishing an essay

When preparing a new essay for this blog, include its illustration in the same change.

1. Read the final article. Pick a concrete detail that expresses its central idea. Sketch a composition specific to this piece, such as the looping belt and two reels in `assets/art/still-tinkering.svg`.
2. For `content/posts/<name>.md`, draw an original `assets/art/<name>.svg`. Match the Markdown filename even if the public URL differs. Keep existing bespoke artwork when editing an essay unless asked to change it.
3. Use a 560 × 350 viewBox, strong silhouettes, ink blue, warm paper, vermilion and restrained halftone or hatching. Make the idea legible at thumbnail size. Keep the SVG self-contained, with no scripts, external references or private material. The cover is decorative and the title remains real text.
4. Run `python3 scripts/check-cover.py <name>` with Hugo, Python Playwright and Chromium available. Inspect the resulting phone and desktop screenshots in both themes. Check the article, the latest essay on the homepage when applicable and a small thumbnail. Fix any clipping, weak contrast or distracting detail. If using other tools, make the same checks and report any unverified views.
5. When publication is authorised, include the Markdown and SVG together. Verify the live article and its artwork after the existing GitHub Pages deployment. Keep test posts, previews and source notes out of the commit.

## Automatic covers

A direct post or sync without artwork still gets an illustration during the Hugo build.
`layouts/partials/generated-cover.html` scores the essay against `data/cover_motifs.yaml` and renders `assets/illustration.svg.tmpl`. The filename determines the palette, angle and placement. The build makes no external calls for artwork and writes no generated files into source control.

A matching SVG in `assets/art/` always takes priority. Use the automatic design as a safety net when publishing directly. Create bespoke artwork when preparing an essay here.
