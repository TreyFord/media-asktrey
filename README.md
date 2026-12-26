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

## Adding items

Give each new record in `data.json` the next unused `id`, whichever list it
goes in. Item pages are addressed by it (`#/item/ID`), so never change or
reuse one. Then rebuild `llms.txt` and `feed.xml`:

    python3 scripts/build_text_files.py

The Black Hat card at `#/black-hat` is built from `black-hat.json`. When a Black
Hat session is added to `data.json`, add it there too.
