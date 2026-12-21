# JSON and Python guide

## In-memory API

```python
import json
from gablekit import generate, plan, replay

png, design = generate("herbalist", 7, lot=(5, 4), door=2)
assert replay(json.loads(json.dumps(design))) == png
geometry = plan("bookshop", 19, world="oasis")
alternate_png, alternate = generate(None, 13, recipe=design["recipe"])
```

The functions use no file I/O. They return PNG bytes and plain JSON-compatible values. Invalid or unsupported inputs raise ValueError. The integer seed ranges from 0 to 2^63 − 1. The default lot is 5 by 4 cells with the door in column 2. Width ranges from 3 to 8 cells and depth from 3 to 6. Door columns start at zero and exclude both corners. The default column is width divided by two, rounded down.

One cell spans 128 pixels. Coordinates start at the upper left. A lot of W by H cells uses a (128W + 96) by (128H + 192) RGBA canvas. The pivot is the bottom-left footprint corner at (48, 144 + 128H). The doorway shares its baseline and is centered in the selected column. Transparent margins allow roof and step projections. Draw at 1x to inspect. The image provides a static facade. Movement, collision and lighting in a host application remain up to that application.

## Custom recipes

Start with [reading-room.json](recipes/reading-room.json). Use a short lowercase ASCII name with optional digits and hyphens. The name is descriptive only. Select one or two floors, a garden, vented, stepped or pavilion roof and one to three materials from terracotta, chestnut and slate. Supply zero, one or two bays. Empty sides retain their structural walls. The layout places those work areas on opposite sides of the entrance. Wide sides gain additional framed windows.

| Bay field | Choices |
| --- | --- |
| opening | bottles, glass, fire, rack, library, casement |
| canopy | herbs, trellis, hood, lintel, shade |
| front | plants, planter, anvil, tools, folio, stack, chair, desk |

In the timber world a garden roof has a glazed gable. The vented roof spans the workshop in one piece. A stepped roof includes a projecting loft. It gains a lower wing only where an outer bay can sit behind the main wall, separated from the door by another framed opening. The pavilion has a short high ridge and a hipped window bay. The return in the foundation and the flashed roof joint share the same post. On all straight frontages the ridge is centered, with equal hip runs and matching eaves. An off-center chimney, entrance or dormer may limit both hips equally. Light still comes from the upper left. The renderer resolves the roof planes, valley and covering detail from the roof dimensions, pitch and fixture positions.

### Street frontage

Wall windows use slim bars and recessed glass. Rooms share warm light at different intensities. A narrow reflection can catch the upper edge of the glass. Some rooms show a plant or books behind the glass. Adjacent rooms leave space between these displays. A door carries hinges, a handle and either an inset light or a solid braced leaf. A fire bay uses the solid door. Contents stay on fixed shelving or furniture. The hearth layers refractory brick, coals, flame and iron in depth. These finishes follow the selected components, including custom recipes.

Pair a casement with a chair or writing desk to furnish an indoor reading bay. Bookshelves line the rear wall. The chair or desk stands on wood floorboards behind the glass, curtains and continuous sill. In this combination the visible feet rest 11 pixels above the sill. The plan keeps its exterior foot anchor for compatibility. Other openings still place furniture outside. Spare middle windows can show the ends of shelves.

Vented roofs support a single floor. A fire and hood must appear together in just one bay under a single-floor vented roof, with an anvil or tools in front. The plan rejects unknown fields and unsupported combinations. Shape, material choice, surface detail and fittings use separate deterministic streams. Geometry is resolved before drawing. New combinations of existing modules need only a recipe.

## Make a world and a new business

Start with two ordinary JSON files. Save the first as `my-world.json` and the second as `my-shop.json`. All fields shown are required. The optional form and covering fields are described below. Names are short public identifiers, never personal information.

```json
{
  "name":"lagoon", "roof":"vault", "height":210,
  "wall":"earth", "door":"arch", "windows":"glass", "ornament":"pearls",
  "cover":"verdigris", "body":"petal", "base":"tile", "trim":"honey"
}
```

```json
{
  "name":"crystal-shop", "roof":"pavilion", "floors":1, "materials":["slate"],
  "bays":[
    {"opening":"display", "canopy":"lintel", "front":"clear",
     "art":{"sill":[["box",-24,0,48,6,"brass"],["diamond",-17,6,34,62,"ion"]]}},
    {"opening":"glass", "canopy":"shade", "front":"plants"}
  ]
}
```

```sh
python3 -m gablekit --world-file my-world.json --recipe my-shop.json --seed 7 --out crystal
python3 -m gablekit --world-file crystal/world.json --use smithy --seed 19 --out forge-in-lagoon
python3 -m gablekit --world timber --recipe my-shop.json --seed 1 --out timber-crystal
python3 -m gablekit --design crystal/design.json --out copy
```

```python
import json
from pathlib import Path
from gablekit import generate, replay

world = json.loads(Path("worlds/coral.json").read_text())
shop = json.loads(Path("recipes/music-shop.json").read_text())
png, design = generate(None, 7, world=world, recipe=shop)
assert replay(json.loads(json.dumps(design))) == png
second, _ = generate("bookshop", 7, world=design["world"])
```

The CLI exports the reusable custom world as `world.json`. The complete design embeds the world and the recipe. Replay works without either input file. Choose one of `--world` and `--world-file` when creating a building. Neither can override a design. The generator accepts structured data only. It does not interpret scripts, URLs, file references inside JSON or natural-language prompts.

| World field | Choices |
| --- | --- |
| roof | vault, spire, swept, terrace, module |
| height | 100–300 integer pixels above the plate, limited by available canvas headroom |
| wall | posts, earth, panels |
| door | lattice, arch, lock |
| windows | lattice, arch, glass |
| ornament | pearls, leaves, fins, none |
| cover, body, base, trim | any material below |

Choose a material for each surface or individual prop from `oak`, `chestnut`, `terracotta`, `slate`, `lime`, `ashlar`, `honey`, `brass`, `foliage`, `petal`, `verdigris`, `lacquer`, `tile`, `adobe`, `alloy` and `ion`. Each material includes a shaded color ramp. The world's roof controls the silhouette. The recipe retains the building program, including floors and hearth constraints.

For a new item choose `opening: display`, `front: clear` and either a lintel or shade. Add an `art` object with one or both anchors. Each has 1–48 shapes in back-to-front order. Each shape is `[shape, left, bottom, width, height, material]`. Use `box`, `oval`, `peak` or `diamond`. Coordinates are integer pixel offsets from the bay center, positive upwards. The full shape must fit from −32 to +32 horizontally and from zero to 80 above the sill or 48 above the street. Width and height are at least 2. Start on the anchor at zero. Higher shapes must touch an earlier shape at a painted pixel. Shared edges and layered details are allowed. Duplicate parts, unsupported shapes and extensions toward the door are rejected. This is a two-dimensional contact check.

## Choose a body and a roof independently

The 0.2.1 renderer writes 0.2.1 for outpost libraries and reading bays, and keeps other new plans at 0.2.0. Saved 0.2.0 plans retain their original terminals. The renderer still reads 0.1.0 designs with their original roof finish and facade. The seed streams are stable across versions. Rendering an old plan and generating a new plan are different operations.

| Option | Values |
| --- | --- |
| form | auto, jetty, veranda, arcade, pods, reef, treehouse |
| covering | auto, planks, thatch, shell, leaves, tiles |

A custom world may include both fields. A recipe may specify form. An explicit form argument takes priority, followed by the recipe and then the world. Explicit auto uses the world default. Conflicting covering declarations are rejected. Use the same keyword names in generate and plan. A replay cannot override any of these options.

Auto selects long boards over the timber frame, bound reeds over the open veranda, an earth terrace above the arcade and a metal deck over separated service pods. Vaults default to fluted shells over rounded side rooms. Spires use folded leaves over branching supports. The flat options retain terrace edges and equipment housings when you select a different facing. Tiles require an explicit choice in new designs. The cover field controls pigment independently. Height and headroom constrain the structure. A material name such as tile does not request tile courses.

For a building with no storefront use an empty bays array. With one bay the seed chooses its side. Blank spans retain supports and no display furniture. The shell records the resolved form, section extents, floor levels and bearing points. The door stays in the selected south column.

```sh
python3 -m gablekit --use smithy --form pods --covering planks --seed 7 --out workshop
python3 -m gablekit --world east-asian --use bookshop --covering tiles --seed 7 --out tiled-books
python3 -m gablekit --world-file worlds/fairy.json --recipe recipes/observatory.json --form arcade --covering shell --seed 19 --out glade
```
