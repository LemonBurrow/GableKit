# GableKit web edition

A static page: no server and no paid service. The build needs Python 3; the text check
needs Node (tested with 26).
Drawing runs in the visitor's browser with Pyodide from the jsDelivr CDN.

## Publish

1. Edit files in `web/`. Never edit `docs/` by hand.
2. Run the check and the build:

   ```sh
   node web/check.mjs
   python3 web/build.py
   ```

3. Commit `web/` and `docs/` on `main`, then `git push`. GitHub Pages publishes
   `docs/` in a few minutes at <https://lemonburrow.github.io/GableKit/>.

First time only: repository **Settings > Pages > Build and deployment**, choose
**Deploy from a branch**, branch `main`, folder `/docs`, **Save**.

Try it locally before pushing (any static server works):

```sh
python3 -m http.server 8000 --directory docs
```

## itch.io

`python3 web/build.py --itch gablekit-itch.zip` writes the browser upload from the
same source. Upload it as an HTML project and tick "This file will be played in
the browser". Do not commit the ZIP.

## Files

- `index.html`: page template. `@HOST@`, `@SCRIPT@` and `@CONNECT@` are filled in per host.
- `i18n.js`: interface text in nine languages. Every key needs all nine.
- `words.js`: words people type, mapped to the generator's vocabulary.
- `app.js`, `engine.js`, `style.css`: page logic, Python worker, styles.
- `core-0.2.1.zip`: the released generator and its web adapter. Do not repack it.

The public gallery is a separate site and is not deployed from here.
The MIT License does not cover this folder or `docs/`. See `LICENSES.txt`.
