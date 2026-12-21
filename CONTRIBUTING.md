# Contributing to GableKit

By submitting a contribution, you agree to license it under the project's
[MIT License](LICENSE). Only submit work you have the right to license this
way. Keep private files, personal details and third-party artwork out of
examples and reports.

## Report a rendering problem

Include the smallest recipe or preset that shows the problem, the seed,
world, lot, door column and any overrides. Give your GableKit, Python and
Pillow versions. Describe what you expected and what appeared. A cropped
detail can help locate a loose roof joint or a blocked doorway.

## Change the renderer

Keep file access in the CLI. Plan geometry before drawing, preserve seed
streams and use the existing anchors for new fittings. For a new shop,
try a recipe first. Include a focused regression test with a fix.

Run `python3 -m unittest discover -s tests -v` from the extracted root with
Pillow available. Check a three-cell frontage and both extreme legal door
positions on a wider lot. Inspect the alpha edges at native size, replay
the design and call out changes to saved designs, pixels or dependencies
in your pull request.
