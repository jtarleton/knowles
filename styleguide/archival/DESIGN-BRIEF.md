# Archival presentation: design brief and specification

Status: design record, written 2026-11-28 before any code shipped. Nothing in
this folder is loaded by the theme. What shipped is Scrapbook 1.0.0
(`components/card/archival.css`) and Knowles 1.1.0
(`css/components/scrapbook.css`, `css/components/presentation-switch.css`).
Where this brief and those files disagree, the shipped files win. The two CSS
files here are the proposal the specimen page was built against.

Files in this folder:

| File | What it is | Intended home |
|---|---|---|
| `index.html` | Specimen. Loads the real Knowles 1.0.0 and Scrapbook 1.0.x CSS plus the two proposals. `?presentation=archival` and `?scheme=light` are preview helpers. | stays a style-guide page |
| `scrapbook-archival.css` | Generic Archival layer, all `:where()`, neutral fallbacks | `scrapbook/components/card/card.css` (§1) and a new `scrapbook/components/collection/collection.css` |
| `knowles-scrapbook.css` | Knowles skin for Scrapbook, plus a theme-wide print fix | `knowles/css/components/scrapbook.css` and `knowles/css/base/print.css` |

The specimen is generated from one project list by
`_build/build_specimen.py` (`python3 -I _build/build_specimen.py local`;
the `bundle` mode also needs Pico 2.1.1 downloaded beside it), so the
Default and Archival cards are identical markup by construction. The page
also checks this at runtime.

## 0. Inputs and gaps

- **Strategy document:** not found on this host. Project selection, order and
  copy come from the module READMEs, info files and `composer.lock`. Reconcile
  them with the strategy before the build.
- **Live content:** the prod portfolio data was not read, because DB access was
  blocked in this session. The current `views.view.portfolio` lists `page`
  nodes with `field_subtitle`, `field_image` and `field_tags`. It doesn't use
  Scrapbook yet.
- **Screenshots:** the HeaderHound and Knowles primary images are labelled
  placeholders.

## 1. Art direction

A working archive in an old-world study. Knowles provides the room (espresso
leather, parchment, brass, Fraunces and Lora). Archival lays each project on
the desk as a catalogued document. The kind of document depends on the
evidence the project actually has. Ornament is rationed. The page should look
like a senior engineer's well-kept files, dated, attributed and sourced, and
not like a box of souvenirs.

**Recommendation: a restrained catalogue.** Its ornament is built from the
facts a reviewer would check anyway: releases, roles, runtimes and real
diagrams. The restraint shows judgment. Default remains the plain view for
quick scanning.

## 2. Knowles audit: findings that need action

1. **Focus contrast on paper.** `.pico :focus-visible` uses `--kn-accent`
   (brass `#c5a059`), which is 2.16:1 on `--kn-parchment`. That is below the
   3:1 in WCAG 1.4.11, and it already affects `.card--note`. Archival
   redeclares `--kn-accent: var(--kn-brass-ink)` (5.59:1) on paper. Knowles
   should do the same inside its own parchment scheme block (§2b).
2. **No print styles.** The dark scheme prints pale bone text. Add
   `css/base/print.css` with the token reset in `knowles-scrapbook.css` §6.
3. **Motion.** `.card--linked` lifts on hover with no `prefers-reduced-motion`
   guard.
4. **No Scrapbook bridge.** Under Knowles, `scrapbook:card` falls back to its
   white `#fff` card with `#0b57d0` links on the espresso page.
5. **Map art.** `styleguide/img/map.svg` is style-guide sample art with
   invented place names, and the theme does not ship it. Archival uses a new
   map fragment with no names.
6. **Pico specificity.** Pico element rules (`.pico label:not(.option)`
   0,2,1; `.pico dt/dd/p`; `.pico :is(h1..h6)` colours) beat Scrapbook's
   zero-specificity rules. The Knowles skin has to redeclare the `--kn-*`
   and `--pico-*` variables on Archival cards and restyle the switch label at
   0,3,0. See `knowles-scrapbook.css` §2 to §4.

Measured contrast on parchment `#f4f0ea`: lampblack 14.29, lampblack-muted
5.32 (4.78 on parchment-deep), brass-ink 5.59 (5.02 on deep), brass-ink-deep
8.00, oxblood-ink 9.82. Muted ink on vellum is 4.19, so no small text goes
on vellum.

## 3. Motif hierarchy

| Tier | Motifs | Rule |
|---|---|---|
| Recurring | parchment sheet and grain, catalogue label (small-caps kicker with a ruled lead-in, Fraunces title), ruled metadata, outlined catalogue tags | every Archival item |
| Structural | mount with brass corners, leather folder with tab, ticket-stub metadata, small prints with field notes | only when the composition's content exists |
| Occasional | wax seal, map fragment, masthead double rule and dateline | editor opt-in, at most one each per page |
| Excluded | gears and clockwork, visa stamps, postmarks, "admit one", serials, receipts, signatures, quotations, clippings, rotated text, script fonts, torn edges over content | n/a |

Passport and transit ephemera are reduced to **ticket proportions only**:
ruled metadata cells with real labels (Released, Role, Runs on, Built with,
Status). There are no serial numbers, stamps or issuing marks.

Field notes use Knowles' existing "hand-inked" voice (Fraunces italic,
`"SOFT" 100, "WONK" 1`) at 1rem or larger, with at most about 12 words. No
script font is added.

## 4. Compositions

| Composition | Content it needs | Layout (wide, then narrow) | Portfolio items |
|---|---|---|---|
| `plate` | one real image | Mount on top, then a label strip inset 0.75rem with meta as a ruled row of cells. At narrow widths the label goes full width. | Knowles, Westbound |
| `dossier` | text, optional code excerpt | Sheet on a leather folder with a tab. At 34rem or wider the stub is a side column (13rem max) with a dotted tear line. Below that the stub sits above the text. | Long Haul, Scrapbook, Stagecoach, Magic HTML Mail |
| `contact` | image plus two or more real details | At 40rem or wider: print (2fr) with details (1fr) beside it, then the label, with meta on the right. Below that: print, details 2-up, then the label. It spans two grid cells when the collection is 50rem or wider and the grid isn't 1 column. | HeaderHound |

Selection: an explicit `composition` field wins. Otherwise use `contact` if
there is an image and two or more details, `plate` if there is an image, and
`dossier` if not. Keep it to roughly one contact sheet per four items.

Variation is by position only (`:nth-child(3n+1 | 3n+2 | 3n)`): tilt -0.9,
0.7 or -0.4deg; shift about 0.45rem; folder dye hunter, oxblood or tobacco.
Only the folder (`::before`) turns. Sheets, images and text never rotate.
Nothing overlaps text. The only overlaps are photo corners on the image's
outer 1rem and a seal on the sheet's edge, beside reserved footer padding.

## 5. Markup contract (Scrapbook)

One DOM serves both presentations. Archival is one attribute on the
collection.

```html
<section class="sbk-collection" data-sbk-presentation="default" aria-labelledby="…">
  <div class="sbk-collection__head">
    <div><h2 class="sbk-collection__title">Selected work</h2>
         <p class="sbk-collection__dateline">4 projects · …</p></div>
    <div class="sbk-presentation" role="radiogroup" aria-labelledby="L" hidden>
      <span class="sbk-presentation__legend" id="L">Presentation</span>
      <span class="sbk-presentation__options">
        <input class="sbk-presentation__input" type="radio" name="p" id="pd" value="default" checked>
        <label class="sbk-presentation__label" for="pd">Default</label>
        <input class="sbk-presentation__input" type="radio" name="p" id="pa" value="archival">
        <label class="sbk-presentation__label" for="pa">Archival</label>
      </span>
    </div>
  </div>
  <div class="sbk-grid sbk-grid--columns-2">
    <div class="sbk-card sbk-card--default" data-sbk-composition="contact" data-sbk-accent="seal">
      <div class="sbk-card__frame">
        <div class="sbk-card__header">
          <h3 class="sbk-card__title">…</h3>
          <p class="sbk-card__kicker">…</p>          <!-- after h3 in DOM, shown above -->
          <a class="sbk-card__link" href="…">…</a>
        </div>
        <div class="sbk-card__media"><figure>…<figcaption>…</figcaption></figure></div>
        <div class="sbk-card__body">…</div>
        <div class="sbk-card__details">
          <figure class="sbk-detail">…<figcaption class="sbk-detail__caption">…
            <span class="sbk-detail__note">…</span></figcaption></figure>
        </div>
        <dl class="sbk-card__meta">
          <div class="sbk-card__meta-item"><dt>Released</dt><dd>…</dd></div>
        </dl>
        <div class="sbk-card__footer">…badges…</div>
      </div>
    </div>
  </div>
</section>
```

### New `scrapbook:card` props and slots (backwards compatible)

| Name | Type | Notes |
|---|---|---|
| `kicker` | string | Category line. Plain text. |
| `meta` | array of `{label, value}` | Rendered as a `dl`. Labels are the editor's, so they must be real facts. |
| `details` | slot | Secondary `figure.sbk-detail` items. They show in Default too, as a plain figure row. |
| `composition` | enum `plate`, `dossier`, `contact`, `auto` | Default `auto` (rule in §4). Ignored by Default. |
| `accent` | enum `none`, `seal`, `map` | Default `none`. Ignored by Default. |
| `media_caption` | string | Caption under the primary image. |

The `sbk-card__frame` wrapper is `display: contents` in Default, so Default
layout is unchanged. The existing `variant` prop stays `default`. Archival is
a collection-level presentation, not a card variant, because the switch has
to flip every card at once without re-rendering.

### New `scrapbook:collection` component

Props: `title`, `heading_level`, `dateline`, `presentations` (bool, offer
the switch), `default_presentation` (`default`). Slot: `items` (a grid).
JS (about 1KB, `once()`): un-hide the switch, set `data-sbk-presentation`
on change, and remember the choice in `localStorage` (`sbk-presentation`,
wrapped in try/catch). Without JS the switch stays hidden and the page is
Default. Server output is always Default, so page cache is unaffected. A
stored Archival choice applies after first paint. If that flash proves
noticeable, move the read into a tiny inline script in `<head>`.

## 6. Custom properties

Generic (Scrapbook, neutral fallbacks):

| Property | Fallback | Knowles value |
|---|---|---|
| `--sbk-arch-paper` / `-paper-deep` | `#fbfaf7` / `#f1eee7` | `--kn-parchment` / `--kn-parchment-deep` |
| `--sbk-arch-texture` | `none` | `--kn-grain-paper` |
| `--sbk-arch-edge` | `#d6d0c4` | `--kn-vellum` |
| `--sbk-arch-ink` / `-heading` / `-ink-muted` | `#1f1d1b` / same / `#5a554e` | lampblack / `#1a1715` / lampblack-muted |
| `--sbk-arch-accent-ink` / `-note-ink` / `-focus` | `#5b4a2a` | brass-ink / brass-ink-deep / brass-ink |
| `--sbk-arch-rule` / `-rule-strong` | `#cfc8bb` / `#8f8676` | brass-ink at 35% / 65% |
| `--sbk-arch-mount`, `-mount-shadow`, `-mat` | `#f1eee7`, white inset, `0.85rem` | `#f8f4ec`, the `.frame--map` double hairline |
| `--sbk-arch-corner`, `-corner-size` | `#7d7466`, `1.1rem` | `.frame--cornered` brass gradient |
| `--sbk-arch-print` | `#fff` | `#fffdf8` |
| `--sbk-arch-backing`, `-backing-texture` | `#d9d2c3`, `none` | leather dyes by position; map SVG with `accent=map` |
| `--sbk-arch-stub` | `rgb(0 0 0 / .03)` | brass at 8% |
| `--sbk-arch-seal-image`, `-seal-size` | `none`, `3.25rem` | oxblood seal SVG (knowles_jt may use its J) |
| `--sbk-arch-shadow`, `-shadow-raised` | soft neutral | `.card--note` shadow |
| `--sbk-arch-font-display` / `-label` / `-note` | `inherit` | Fraunces, all three |
| `--sbk-arch-pad`, `-label-inset`, `-tab-height`, `-measure`, `-grid-gap` | `1.25rem`, `0.75rem`, `0.8rem`, `62ch`, `2.5rem 2rem` | unchanged |
| `--sbk-arch-tilt`, `-shift-x`, `-shift-y` | set by position | unchanged |
| `--sbk-presentation-*` (border, bg, color, active-bg, active-color, focus, radius, legend-color) | greys | `--kn-rule-strong`, `--kn-surface-sunken`, `--kn-accent`, `--kn-accent-on` |

## 7. Behaviour

**Desktop (2-column grid, collection 50rem or wider):** the contact sheet
spans both columns. Plates and dossiers alternate in position order. Cards
align to the top, so sheets keep their natural height.

**Narrow (card under 30rem, `@container sbk-card`):** tilt goes to 0, shift to
0.25rem, padding to 1rem, mat to 0.5rem, corners to 0.8rem, the seal moves
inside the sheet, and every area stacks in DOM order. Titles use
`overflow-wrap: anywhere` and `text-wrap: balance`. Cards are
`overflow: visible`, so focus rings are never clipped. Nothing is
absolutely positioned over text, so 200% text zoom reflows. The specimen
showed no horizontal overflow at a 485px headless viewport, the smallest
Chrome allows.

**Reduced motion:** Archival animates only the sheet shadow (hover and
focus-within), and only under `prefers-reduced-motion: no-preference`. The
Default hover lift is already gated in Scrapbook.

**Forced colours:** folders and corners are hidden, and sheets get a 1px
`CanvasText` border.

**Print (both modes):** the switch is hidden, cards avoid page breaks, and
each link prints its URL after the label. Archival drops folders, grain,
shadows, tilt and the seal, keeps the ruled labels and mounts as black 1px
lines, and corners print black. Knowles needs its print token reset, or body
text prints near-white.

## 8. Accessibility rules

- Reading and focus order: heading, then kicker (shown above the heading with
  `order: -1`; it's non-interactive), link, image, body, details, meta,
  badges. Plate shows the image above the heading. Only non-focusable content
  moves.
- The card link carries the visible label, the title for screen readers, and
  a 44px minimum height in Archival.
- Decoration is all pseudo-elements with `content: ""` and
  `pointer-events: none`, so nothing decorative reaches the accessibility
  tree. Informative figures carry alt text or `<title>`/`<desc>`, and
  placeholders say they are placeholders.
- The switch is native radios in a labelled `radiogroup`, 44px tall, with a
  visible focus ring on the label. The legend is "Presentation", which keeps
  it distinct from filters and status. It sits in the collection header, apart
  from any filter controls.

## 9. Content integrity

- Both presentations render the same DOM, so the projects, order, text and
  destinations are identical. The specimen verifies this.
- Meta labels and values are editor-entered facts. No invented serials,
  stamps, receipts, endorsements or provenance.
- The seal is a plain lozenge (no letters, no star) and carries no meaning.
  The map has no place names and appears only on folder edges.
- Asset register: paper and leather grain (Knowles tokens.css, GPL); map
  fragment and seal (new, Knowles art, GPL, to ship in `images/`); HeaderHound
  diagram (new, drawn from the README, which it must track); grade bands
  (`SecurityHeadersAuditor.php`: A+ 95, A 85, B 75, C 65, D 50, F below);
  screenshots (placeholders, own UI, so no permission needed); Fraunces and
  Lora (OFL 1.1).

## 10. Build order

1. Knowles: focus fix on parchment, `print.css`, reduced-motion guard. These
   stand alone.
2. Scrapbook: card props, `__frame`, Default additions (§1 of the CSS), with
   kernel tests for prop validation and an unchanged Default render.
3. Scrapbook: `scrapbook:collection` with the switch and the Archival CSS,
   plus a README section on the `--sbk-arch-*` properties.
4. Knowles: `knowles/scrapbook` library via `libraries-extend` on
   `core/components.scrapbook--card`, with a theme setting to offer Archival.
5. d11app: portfolio fields for kicker, meta, details, composition and accent.
   Map the view or template to `scrapbook:collection`. Capture real
   screenshots and replace the placeholders.

## 11. Acceptance checks

- Default output is byte-identical for cards that don't use the new props.
- Both presentations: same text, same `href`s, same order.
- No horizontal scroll at 320px. Archival cards work in a 20rem sidebar.
- Focus is visible on every link and switch option, with at least 3:1 on its
  surface.
- Text on paper is at least 4.5:1, using the measured pairs in §2.
- Reduced motion: no transform transitions. Forced colours: sheets outlined.
- Print preview is legible in both page schemes.
- The specimen's integrity line reads "Same text, same links".
