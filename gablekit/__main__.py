"""Make a transparent building PNG and its replayable design."""
import argparse
import json
from pathlib import Path
from . import __version__, generate, replay
from .design import RECIPES, WORLDS, COVERINGS, FORMS


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--version',action='version',version=__version__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--use',choices=sorted(RECIPES))
    mode.add_argument('--recipe',type=Path,help='Custom recipe JSON')
    mode.add_argument('--design',type=Path,help='Replay a previously generated design')
    style=p.add_mutually_exclusive_group()
    style.add_argument('--world',choices=WORLDS)
    style.add_argument('--world-file',type=Path,help='Custom architectural world JSON')
    p.add_argument('--form',choices=FORMS)
    p.add_argument('--covering',choices=COVERINGS)
    p.add_argument('--seed',type=int)
    p.add_argument('--lot',type=int,nargs=2,metavar=('WIDTH','DEPTH'))
    p.add_argument('--door',type=int,help='Zero-based column on the south edge')
    p.add_argument('--out',type=Path,required=True,help='New output directory')
    a=p.parse_args()
    try:
        if a.world_file:
            a.world=json.loads(a.world_file.read_text(encoding='utf-8'))
            if not isinstance(a.world,dict):p.error('Expected a world object')
        if a.design:
            if any(v is not None for v in (a.seed,a.lot,a.door,a.world,a.covering,a.form)):
                p.error('Cannot override a replayed design')
            design=json.loads(a.design.read_text(encoding='utf-8'))
            data=replay(design)
        else:
            if a.seed is None:p.error('Supply --seed when creating a design')
            recipe=json.loads(a.recipe.read_text(encoding='utf-8')) if a.recipe else None
            data,design=generate(a.use,a.seed,lot=a.lot or (5,4),door=a.door,recipe=recipe,covering=a.covering,form=a.form,world='timber' if a.world is None else a.world)
        a.out.mkdir(parents=True,exist_ok=False)
        if isinstance(design.get('world'),dict):
            (a.out/'world.json').write_text(json.dumps(design['world'],indent=2,sort_keys=True)+'\n',encoding='utf-8')
        (a.out/'building.png').write_bytes(data)
        (a.out/'design.json').write_text(json.dumps(design,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    except (ValueError,OSError) as exc:
        p.error(str(exc))


if __name__=='__main__':main()
