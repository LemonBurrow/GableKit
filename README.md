# GableKit

**Pixel buildings for a street of your own** · Lemon Burrow · 0.2.1

Choose a shop, a world and a seed. GableKit draws a south-facing building
as a transparent PNG and saves the design so you can draw it again offline.
Use the images commercially without attribution. The [code is MIT licensed](LICENSE).

**[Try it in your browser](https://lemonburrow.github.io/GableKit/)**, free and
with no sign-in. Type a world and a use, pick one of three buildings and save
the PNG. The page speaks English, 한국어, 日本語, 繁體中文, 简体中文, Português,
Deutsch, Français and Español. Its source and license notes are in
[web](web/README.md).

## One bookshop, four worlds

The same seed (7), lot (5 × 4) and door column (2) run through all four
buildings. Follow the roofline from the timber loft to the outpost pods.
Open any PNG at full size or use its design to reproduce it.

| Timber | East Asian |
| :---: | :---: |
| ![Timber bookshop with a stepped roof](gallery/timber-bookshop/building.png) | ![Bookshop with sweeping eaves](gallery/east-asian-bookshop/building.png) |
| [PNG](gallery/timber-bookshop/building.png) · [Design](gallery/timber-bookshop/design.json) | [PNG](gallery/east-asian-bookshop/building.png) · [Design](gallery/east-asian-bookshop/design.json) |
| **Oasis** | **Outpost** |
| ![Bookshop with a roof terrace and arcade](gallery/oasis-bookshop/building.png) | ![Bookshop with separated metal pods](gallery/outpost-bookshop/building.png) |
| [PNG](gallery/oasis-bookshop/building.png) · [Design](gallery/oasis-bookshop/design.json) | [PNG](gallery/outpost-bookshop/building.png) · [Design](gallery/outpost-bookshop/design.json) |

## Get your first building

**Just want the art?** Download the ZIP and unzip it. Open
`gallery/timber-bookshop/building.png` and drop it onto a colored background
to see the transparent edges. All six gallery folders include a ready-to-use
736 × 704 PNG. No Python setup is needed to use them.

**Want to make your own?** On GitHub, choose **Code → Download ZIP**.
Extract it and open a terminal in the folder containing this README and
`requirements.txt`. Use Python 3.10 or newer. On macOS or Linux, run these
commands once to set up a local environment with Pillow.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

In Windows PowerShell, use `py -3 -m venv .venv`, then
`.\.venv\Scripts\Activate.ps1`. Use `python` in place of `python3` below
and run the same pip command. Setup may need internet access. Drawing runs locally.

```sh
python3 -m gablekit --use bookshop --seed 7 --out my-books
```

Open **my-books/building.png**. Keep **my-books/design.json** beside it.
Each command needs a fresh output folder. If you see “File exists”, change
the name after `--out`. Try changing just the world, then replay the first design.

```sh
python3 -m gablekit --use bookshop --seed 7 --world oasis --out terrace
python3 -m gablekit --design my-books/design.json --out second-copy
python3 -m gablekit --use smithy --seed 19 --lot 6 3 --door 1 --out forge
python3 -m gablekit --help
```

## Two music shops from one recipe

| Coral kingdom | Fairy grove |
| :---: | :---: |
| ![Music shop beneath a ribbed shell](gallery/coral-music-shop/building.png) | ![Music shop beneath folded leaves](gallery/fairy-music-shop/building.png) |
| [PNG](gallery/coral-music-shop/building.png) · [Design](gallery/coral-music-shop/design.json) | [PNG](gallery/fairy-music-shop/building.png) · [Design](gallery/fairy-music-shop/design.json) |

A **recipe** describes the shop and its displays. A **world** supplies the
architecture and finishes. Try the [music shop](recipes/music-shop.json)
in [coral](worlds/coral.json) and [fairy](worlds/fairy.json) with seed 7.

```sh
python3 -m gablekit --recipe recipes/music-shop.json --world-file worlds/coral.json --seed 7 --out coral
python3 -m gablekit --recipe recipes/music-shop.json --world-file worlds/fairy.json --seed 7 --out grove
```

Custom worlds also produce `world.json`. Reuse it with `--world-file`.
For a first edit, copy [reading-room.json](recipes/reading-room.json) to
`study.json` in the root folder. Change the materials list to `["slate"]`
and run the following command.

```sh
python3 -m gablekit --recipe study.json --seed 7 --out study
```

See the [JSON and Python guide](GUIDE.md) for supported fields, display
shapes, pixel coordinates and the in-memory API. Try the
[observatory](recipes/observatory.json) for another custom display.

## Controls and limits

| Option | What to pass |
| --- | --- |
| New building | Pick one of `--use herbalist`, `--use smithy`, `--use bookshop` or `--recipe FILE`. Supply `--seed` from 0 to 9223372036854775807. |
| Architecture | Choose `--world timber` (default), `east-asian`, `oasis`, `outpost` or use `--world-file FILE` instead. |
| Footprint | `--lot WIDTH DEPTH` accepts 3–8 by 3–6 cells. Door columns start at zero. Exclude both corners. The default is width divided by two, rounded down. |
| Body | `--form` accepts auto, jetty, veranda, arcade, pods, reef or treehouse. |
| Roof surface | `--covering` accepts auto, planks, thatch, shell, leaves or tiles. |
| Replay | Use `--design FILE` with only `--out DIR`. The design embeds the inputs. Edit the original recipe to change the layout. |

GableKit draws a single static view. It supplies no interiors, movement or
collision system. JSON accepts supported building parts and shapes only.
Keep the renderer, Python and Pillow versions with your design for exact
pixel comparisons. A 0.2.0 design version is normal for most 0.2.1 output.

[Image permissions and credits](NOTICES.md) · [Contributing and tests](CONTRIBUTING.md)
