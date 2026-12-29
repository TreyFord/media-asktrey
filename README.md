# media-asktrey
media page for asktrey.com

## Archived copies

Items carry an Internet Archive snapshot beside their original link (`archive`
for `link`; `video_archive`, `proof_archive`, `slides_archive` on speaking).
The page shows it as a small "Archived copy" link next to "View source".
After a new Wayback run, refresh them with:

    python3 scripts/apply_wayback.py wayback_snapshots.csv [more_rounds.csv ...]

## Press quotes

The page puts quotation marks around a press item's `quote`, so that field
holds Trey's exact words only. Paraphrases, captions and research notes go in
`note`, which the page does not display. When `quote` is empty, the page shows
a plain description based on `status`.

## Gaps and lost records

Give an item a title that states what is known ("CSI 2008 speaker"), never
"unknown". Leave out `date` when there isn't one. Explain a gap in one or two
plain sentences in `record_note`, which appears on the item page and in
`llms.txt`:

- Detail never documented: "The session title is not on record."
- No link: "A direct link to this coverage is not on file."
- Original confirmed gone: "The original show notes are no longer online."
- No public source: "Listed from Trey's own recollection. No public record has
  been found."

Say something is no longer online only after checking. When an item's main link
is a web.archive.org copy, the page adds "Source page preserved by the
Internet Archive." and labels the button "View archived copy" by itself.

## Adding items

Give each new record in `data.json` the next unused `id`, whichever list it
goes in. Item pages are addressed by it (`#/item/ID`), so never change or
reuse one. Then rebuild `llms.txt` and `feed.xml`:

    python3 scripts/build_text_files.py

The Black Hat card at `#/black-hat` is built from `black-hat.json`. When a Black
Hat session is added to `data.json`, add it there too.

## Navigation bar

The bar at the top is asktrey.com's own: the page loads `nav.css` and `nav.js`
from https://asktrey.com, so edit the menu there and it changes here too. A
short script at the end of `index.html` points the menu's relative links back
at asktrey.com.
