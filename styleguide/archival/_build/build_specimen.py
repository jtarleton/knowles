"""Build the Knowles Archival specimen.

Every card is rendered from PROJECTS by one function, so the Default and
Archival copies of a project are the same markup by construction.

  python3 -I build_specimen.py local   -> /root/knowles/styleguide/archival/index.html
  python3 -I build_specimen.py bundle  -> scratchpad/archival-artifact.html (CSS inlined)
"""
import html
import pathlib
import re
import sys

KN = pathlib.Path("/root/knowles")
SB = pathlib.Path("/root/scrapbook")
OUT_DIR = KN / "styleguide" / "archival"
SCRATCH = pathlib.Path(__file__).parent
e = html.escape

DIAGRAM = """<svg class="hh-diagram" viewBox="0 0 240 262" role="img" aria-labelledby="{id}-t {id}-d">
<title id="{id}-t">How HeaderHound fetches a URL safely</title>
<desc id="{id}-d">Five steps. The URL must be http or https on port 80 or 443. Every address the host resolves to must be public. The request is pinned to the address that was checked. Only the headers are read. A redirect goes back through the same checks, five times at most.</desc>
<defs><marker id="{id}-a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4 0 8z" fill="currentColor"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.2">
<rect x="6" y="6" width="156" height="34" rx="2"/><rect x="6" y="62" width="156" height="34" rx="2"/>
<rect x="6" y="118" width="156" height="34" rx="2"/><rect x="6" y="174" width="156" height="34" rx="2"/>
<rect x="6" y="222" width="156" height="34" rx="2"/>
<path d="M84 40v19M84 96v19M84 152v19M84 208v11" marker-end="url(#{id}-a)"/>
<path d="M162 191h20V79h-17" stroke-dasharray="3 3" marker-end="url(#{id}-a)"/>
</g>
<g fill="currentColor" font-size="12.5" text-anchor="middle">
<text x="84" y="27">URL to audit</text>
<text x="84" y="83">http/https, port 80 or 443</text>
<text x="84" y="139">every resolved IP public</text>
<text x="84" y="195">request pinned to that IP</text>
<text x="84" y="243">read headers, skip body</text>
</g>
<g fill="currentColor" font-size="11" text-anchor="middle">
<text x="214" y="128">3xx,</text><text x="214" y="142">max 5</text>
</g>
</svg>"""

GRADES = """<div class="hh-scale" role="group" aria-label="HeaderHound grade bands">
<span><b>A+</b> 95%</span><span><b>A</b> 85%</span><span><b>B</b> 75%</span>
<span><b>C</b> 65%</span><span><b>D</b> 50%</span><span><b>F</b> below</span>
</div>"""

PROJECTS = [
    dict(
        key="hh",
        title="HeaderHound",
        kicker="Drupal module · Security",
        url="https://www.drupal.org/project/header_hound",
        link_label="View on drupal.org",
        composition="contact",
        accent="seal",
        placeholder="Screenshot needed: a HeaderHound report page from jamestarleton.com/security-headers",
        media_caption="Report page. Placeholder until a real capture is made.",
        body="<p>Fetches a URL and grades its HTTP security headers from A+ to F. It explains each of the ten headers it checks and flags headers that give away server or CMS versions. A public checker page lets anyone run an audit and share the report.</p>",
        details=[
            ("diagram", "Request guard, drawn from the module README.", "Each redirect gets the same check, five at most."),
            ("grades", "Grade bands, from SecurityHeadersAuditor.php.", "A+ starts at 95%."),
        ],
        meta=[("Released", "1.0.0-alpha1, 15 Nov 2026"), ("Role", "Author and maintainer"), ("Runs on", "Drupal 10.3 to 12, PHP 8.2+")],
        badges=["Drupal", "PHP", "HTTP headers", "Security"],
    ),
    dict(
        key="kn",
        title="Knowles",
        kicker="Drupal theme",
        url="https://www.drupal.org/project/knowles",
        link_label="View on drupal.org",
        composition="plate",
        placeholder="Screenshot needed: the Knowles style guide, dark scheme",
        media_caption="Style guide, dark scheme. Placeholder.",
        body="<p>A warm, old-world blog theme on Pico CSS 2, with dark-wood and parchment color schemes or the visitor's OS setting, brass accents, and Fraunces and Lora type. Colors, fonts, logo, search and footer are theme settings.</p>",
        meta=[("Released", "1.0.0, 10 Oct 2026"), ("Role", "Author and maintainer"), ("Built with", "Pico CSS 2.1.1, Fraunces, Lora")],
        badges=["Drupal", "Theming", "Pico CSS"],
    ),
    dict(
        key="lh",
        title="Long Haul",
        kicker="Drupal module + Go service",
        url="https://www.drupal.org/project/longhaul",
        link_label="View on drupal.org",
        composition="dossier",
        accent="map",
        body=(
            "<p>Moves slow jobs out of PHP. Database dumps, imports and search reindexes run in a small Go worker. "
            "Drupal only starts, polls and cancels them, so no request has to outlast a timeout.</p>"
            "<pre><code>POST /jobs              202, or 409 if busy\n"
            "GET  /jobs/{id}         state, bytes\n"
            "POST /jobs/{id}/cancel  stop the job</code></pre>"
        ),
        meta=[("First published", "1 Nov 2026, main branch"), ("Role", "Author and maintainer"), ("Built with", "PHP, Go 1.22+ standard library")],
        badges=["Drupal", "Go", "Background jobs"],
    ),
    dict(
        key="sb",
        title="Scrapbook",
        kicker="Drupal module · Components",
        url="https://www.drupal.org/project/scrapbook",
        link_label="View on drupal.org",
        composition="dossier",
        body="<p>Theme-agnostic single directory components: a showcase card and a responsive grid. Every selector has zero specificity and every themeable value is a custom property, so a theme can restyle them without <code>!important</code>.</p>",
        meta=[("Status", "1.0.x development branch, no release yet"), ("Role", "Author and maintainer"), ("Requires", "Drupal 10.3+")],
        badges=["Drupal", "SDC", "CSS"],
    ),
]


def card(p, uid, heading_level=3):
    """Render one scrapbook:card as the proposed twig would."""
    pid = f"{uid}-{p['key']}"
    attrs = f' data-sbk-composition="{p["composition"]}"'
    if p.get("accent"):
        attrs += f' data-sbk-accent="{p["accent"]}"'
    h = f"h{heading_level}"
    out = [f'<div class="sbk-card sbk-card--default"{attrs}>', '<div class="sbk-card__frame">']
    out.append('<div class="sbk-card__header">')
    out.append(f'<{h} class="sbk-card__title" id="{pid}-title">{e(p["title"])}</{h}>')
    out.append(f'<p class="sbk-card__kicker">{e(p["kicker"])}</p>')
    out.append(
        f'<a class="sbk-card__link" href="{p["url"]}">{e(p["link_label"])}'
        f'<span class="sbk-card__visually-hidden">: {e(p["title"])}</span>'
        f'<span class="sbk-card__link-icon" aria-hidden="true">→</span></a>'
    )
    out.append("</div>")
    if p.get("placeholder"):
        out.append(
            '<div class="sbk-card__media"><figure>'
            f'<div class="sbk-placeholder" role="img" aria-label="Placeholder image. {e(p["placeholder"])}">'
            f'<span class="sbk-placeholder__tag">Placeholder</span><span>{e(p["placeholder"])}</span></div>'
            f'<figcaption>{e(p["media_caption"])}</figcaption></figure></div>'
        )
    out.append(f'<div class="sbk-card__body">{p["body"]}</div>')
    if p.get("details"):
        out.append('<div class="sbk-card__details">')
        for i, (kind, cap, note) in enumerate(p["details"]):
            art = DIAGRAM.format(id=f"{pid}-d{i}") if kind == "diagram" else GRADES
            out.append(
                f'<figure class="sbk-detail">{art}<figcaption class="sbk-detail__caption">{e(cap)}'
                f'<span class="sbk-detail__note">{e(note)}</span></figcaption></figure>'
            )
        out.append("</div>")
    out.append('<dl class="sbk-card__meta">')
    for k, v in p["meta"]:
        out.append(f'<div class="sbk-card__meta-item"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>')
    out.append("</dl>")
    out.append('<div class="sbk-card__footer"><div class="sbk-card__badges">')
    out.extend(f'<span class="sbk-card__badge">{e(b)}</span>' for b in p["badges"])
    out.append("</div></div>")
    out.append("</div></div>")
    return "\n".join(out)


def collection(uid, mode, projects, title, columns=2, switch=False, head=True, title_level=3):
    hid = f"{uid}-h"
    s = [f'<section class="sbk-collection" data-sbk-presentation="{mode}" aria-labelledby="{hid}">']
    if head:
        s.append('<div class="sbk-collection__head"><div>')
        s.append(f'<h{title_level} class="sbk-collection__title" id="{hid}">{e(title)}</h{title_level}>')
        s.append(f'<p class="sbk-collection__dateline">{len(projects)} projects · Drupal, PHP and Go</p></div>')
        if switch:
            s.append(
                f'<div class="sbk-presentation" role="radiogroup" aria-labelledby="{uid}-pl" hidden>'
                f'<span class="sbk-presentation__legend" id="{uid}-pl">Presentation</span>'
                '<span class="sbk-presentation__options">'
                f'<input class="sbk-presentation__input" type="radio" name="{uid}-p" id="{uid}-p-d" value="default" checked>'
                f'<label class="sbk-presentation__label" for="{uid}-p-d">Default</label>'
                f'<input class="sbk-presentation__input" type="radio" name="{uid}-p" id="{uid}-p-a" value="archival">'
                f'<label class="sbk-presentation__label" for="{uid}-p-a">Archival</label>'
                "</span></div>"
            )
        s.append("</div>")
    else:
        s[0] = s[0].replace(f' aria-labelledby="{hid}"', f' aria-label="{e(title)}"')
    s.append(f'<div class="sbk-grid sbk-grid--default sbk-grid--columns-{columns}">')
    s.extend(card(p, uid, title_level + 1) for p in projects)
    s.append("</div></section>")
    return "\n".join(s)


HH, KNP, LH, SBP = PROJECTS


def page(stylesheets_html):
    side_default = collection("sd", "default", [HH], "HeaderHound in Default", columns=1, head=False)
    side_arch = collection("sa", "archival", [HH], "HeaderHound in Archival", columns=1, head=False)
    rhythm = collection("rh", "default", PROJECTS, "Selected work", columns=2, switch=True, title_level=3)
    narrow_hh = collection("nh", "archival", [HH], "HeaderHound, narrow", columns=1, head=False)
    narrow_lh = collection("nl", "archival", [LH], "Long Haul, narrow", columns=1, head=False)
    narrow_kn = collection("nk", "archival", [KNP], "Knowles, narrow", columns=1, head=False)
    tpl = (SCRATCH / "specimen_template.html").read_text()
    return (
        tpl.replace("{{STYLES}}", stylesheets_html)
        .replace("{{SIDE_DEFAULT}}", side_default)
        .replace("{{SIDE_ARCHIVAL}}", side_arch)
        .replace("{{RHYTHM}}", rhythm)
        .replace("{{NARROW_HH}}", narrow_hh)
        .replace("{{NARROW_LH}}", narrow_lh)
        .replace("{{NARROW_KN}}", narrow_kn)
    )


KN_CSS = ["css/base/tokens.css", "css/base/base.css", "css/layout/layout.css", "css/components/buttons.css",
          "css/components/media.css", "css/components/cards.css", "css/components/quotes.css"]
SB_CSS = ["components/card/card.css", "components/grid/grid.css"]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT,WONK@0,9..144,300..900,0..100,0..1;1,9..144,300..900,0..100,0..1&family=Lora:ital,wght@0,400..700;1,400..700&display=swap">')

if sys.argv[1] == "local":
    links = [FONTS, '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/jtarleton/pico-reloaded@v3.0.0-alpha.1/css/pico.conditional.min.css" integrity="sha384-mNIFZ36RJZsKtUzdrNnFOkeSqPbeqrkQi3YCjZCv5c4fIUdUDKxMTWJDgFdAGKrS" crossorigin="anonymous">']
    links += [f'<link rel="stylesheet" href="../../{c}">' for c in KN_CSS]
    links += [f'<link rel="stylesheet" href="../../../scrapbook/{c}">' for c in SB_CSS]
    links += ['<link rel="stylesheet" href="scrapbook-archival.css">', '<link rel="stylesheet" href="knowles-scrapbook.css">']
    doc = page("\n  ".join(links))
    (OUT_DIR / "index.html").write_text(doc)
    print("wrote", OUT_DIR / "index.html")
else:
    parts = [("Pico CSS 2.1.1 (pico.conditional.min.css, SRI-verified)", (SCRATCH / "dl-pico" / "pico.conditional.min.css").read_text())]
    parts += [(f"Knowles 1.0.0: {c}", (KN / c).read_text()) for c in KN_CSS]
    parts += [(f"Scrapbook 1.0.x: {c}", (SB / c).read_text()) for c in SB_CSS]
    parts += [("PROPOSAL scrapbook-archival.css", (OUT_DIR / "scrapbook-archival.css").read_text()),
              ("PROPOSAL knowles-scrapbook.css", (OUT_DIR / "knowles-scrapbook.css").read_text())]
    styles = FONTS + "\n" + "\n".join(f"<style>/* {n} */\n{c}\n</style>" for n, c in parts)
    doc = page(styles)
    # The artifact host supplies doctype/html/head/body.
    doc = re.sub(r"<!DOCTYPE html>\s*", "", doc, flags=re.I)
    doc = re.sub(r"</?(html|head|body)\b[^>]*>", "", doc)
    doc = doc.replace("<!--ARTIFACT-THEME-->", """<script>
  // In the viewer: no explicit theme means follow the OS, which Knowles calls "auto".
  (function () { var r = document.documentElement; var t = r.getAttribute('data-theme'); if (t !== 'light' && t !== 'dark') r.setAttribute('data-theme', 'auto'); })();
</script>""")
    out = SCRATCH / "archival-artifact.html"
    out.write_text(doc)
    print("wrote", out, len(doc))
