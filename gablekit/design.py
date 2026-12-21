"""Integer facade layout. All points are local pixels, positive Y down."""
from copy import deepcopy
import hashlib
import json
import random
import re

from .structure import assemble, check_structure

WORLDS = ('timber', 'east-asian', 'oasis', 'outpost')
VERSION = '0.2.1'
SECTIONS = '0.2.0'
LEGACY = '0.1.0'
FORMS = ('auto','jetty','veranda','arcade','pods','reef','treehouse')
COVERINGS = ('auto','planks','thatch','shell','leaves','tiles')
CELL = 128
PAD = (48, 144)
RECIPES = {
    'herbalist': dict(roof='garden', floors=1, materials=['terracotta','chestnut'], bays=[
        dict(opening='bottles', canopy='herbs', front='planter'),
        dict(opening='glass', canopy='trellis', front='plants')]),
    'smithy': dict(roof='vented', floors=1, materials=['slate','chestnut'], bays=[
        dict(opening='fire', canopy='hood', front='anvil'),
        dict(opening='rack', canopy='lintel', front='tools')]),
    'bookshop': dict(roof='stepped', floors=2, materials=['chestnut','slate'], bays=[
        dict(opening='library', canopy='shade', front='folio'),
        dict(opening='library', canopy='lintel', front='stack')]),
}
OPTIONS = {
    'opening': ('bottles','glass','fire','rack','library','casement'),
    'canopy': ('herbs','trellis','hood','lintel','shade'),
    'front': ('plants','planter','anvil','tools','folio','stack','chair','desk'),
}


def check_recipe(recipe):
    if isinstance(recipe,dict) and 'form' in recipe:
        recipe=dict(recipe)
        if recipe.pop('form') not in FORMS:raise ValueError('Unknown building form')
    if not isinstance(recipe,dict) or set(recipe)!={'name','roof','floors','materials','bays'}:
        raise ValueError('Expected name, roof, floors, materials and bays')
    if not isinstance(recipe['name'],str) or not re.fullmatch('[a-z][a-z0-9-]{0,39}',recipe['name']):
        raise ValueError('Recipe names use lowercase ASCII letters, digits and hyphens')
    if type(recipe['floors'])!=int or recipe['floors'] not in (1,2):
        raise ValueError('Choose one or two floors')
    if recipe['roof'] not in ('garden','vented','stepped','pavilion'):
        raise ValueError('Unknown roof structure')
    if recipe['roof']=='vented' and recipe['floors']!=1:
        raise ValueError('Exhaust flues require a single floor')
    materials=recipe['materials']
    if not isinstance(materials,list) or not 1<=len(materials)<=3 or any(
            k not in ('terracotta','chestnut','slate') for k in materials):
        raise ValueError('Choose one to three supported roof materials')
    bays=recipe['bays']
    if not isinstance(bays,list) or len(bays)>2:
        raise ValueError('Provide zero, one or two bay modules')
    for bay in bays:
        if isinstance(bay,dict) and bay.get('opening')=='display':
            from .custom import display
            display(bay)
            continue
        if not isinstance(bay,dict) or set(bay)!=set(OPTIONS) or any(
                bay[k] not in values for k,values in OPTIONS.items()):
            raise ValueError('Unsupported bay module or fitting')
        if (bay['opening']=='fire')!=(bay['canopy']=='hood'):
            raise ValueError('The hearth and exhaust hood must be paired')
        if bay['opening']=='fire' and (recipe['roof']!='vented' or recipe['floors']!=1
                                       or bay['front'] not in ('anvil','tools')):
            raise ValueError('A hearth needs a single floor, vented roof and metal work space')
    if sum(b['opening']=='fire' for b in bays)>1:
        raise ValueError('Only one exhaust stack is supported')


def _layout(use,seed,*,lot=(5,4),door=None,recipe=None,legacy=False):
    """Choose a named use or supply a complete recipe with use=None."""
    if type(seed)!=int or not 0<=seed<2**63:
        raise ValueError('Seed must be a nonnegative 63-bit integer')
    if recipe is None:
        if not isinstance(use,str) or use not in RECIPES:
            raise ValueError('Unknown building use')
        recipe=dict(RECIPES[use],name=use)
    elif use is not None:
        raise ValueError('Choose either a use or a recipe')
    check_recipe(recipe)
    recipe=deepcopy(recipe)
    if (not isinstance(lot,(tuple,list)) or len(lot)!=2 or any(type(n)!=int for n in lot)
            or not (3<=lot[0]<=8 and 3<=lot[1]<=6)):
        raise ValueError('Lot must span 3..8 by 3..6 cells')
    w,h=lot
    if door is None:door=w//2
    if type(door)!=int or not 1<=door<w-1:
        raise ValueError('Door must be an inset column on the south edge')
    seeds={key:int.from_bytes(hashlib.sha256(f'{LEGACY}/{seed}/{key}'.encode()).digest()[:8],'big')
           for key in ('structure','color','finish','fittings')}
    shape=random.Random(seeds['structure'])
    color=random.Random(seeds['color'])
    l,pad=PAD
    r=l+w*CELL-1
    b=pad+h*CELL-1
    dx=l+door*CELL+64
    header=b-201
    eave=header-(103 if recipe['floors']==2 else 37)-shape.randrange(9)
    # A second storey needs more of the shallow lot's headroom for the roof.
    reserve=31 if recipe['floors']==2 else 72
    top=max(reserve,b-555)+shape.randrange(19)
    # Each side gets an independently framed span. An extra post is allowed
    # only if both new openings keep their working width.
    ends=[(l+10,dx-69),(dx+69,r-14)]
    patterns=list(recipe['bays'])
    while len(patterns)<2:
        patterns.append(dict(opening='blank',canopy='lintel',front='clear'))
    if shape.getrandbits(1):patterns.reverse()
    bays=[]
    for side,(a,z) in enumerate(ends):
        n=max(1,(z-a+shape.randint(14,59))//158)
        joints=[a]+[a+round((z-a)*j/n)+shape.randint(-8,8) for j in range(1,n)]+[z]
        for j,(u,v) in enumerate(zip(joints,joints[1:])):
            module=patterns[side]
            if j!=(n-1 if side else 0) and module['opening']!='blank':
                module=dict(opening='glass',canopy='lintel',front='clear')
            x=(u+v)//2
            bays.append(dict(module,posts=[u,v],socket=[x,header],radius=(v-u)//2-13,
                             sill=b-56,foot=[x,b],upper=[x,eave+18] if recipe['floors']==2 else None))
    fire=next((q for q in bays if q['opening']=='fire'),None)
    primary=fire or shape.choice([bays[0],bays[-1]])
    roof=dict(structure=recipe['roof'],top=top,eave=eave,header=header,
              material=color.choice(recipe['materials']),tone=color.randint(-9,9),
              pitch=shape.randint(37,56),wing=primary['posts'],ridge=primary['socket'][0],
              course=shape.randint(21,29))
    # Reserve disjoint roof attachments before drawing the sloping surfaces.
    crown=roof['structure']
    if crown=='garden':
        fixtures=[dict(type='glasshouse',at=[roof['ridge'],eave-22],radius=min(88,primary['radius']+2))]
        other=max(bays,key=lambda q:abs(q['socket'][0]-roof['ridge']))
        fixtures.append(dict(type='skylight',at=[other['socket'][0],(top+eave)//2],radius=min(63,other['radius'])))
    elif crown=='pavilion':
        fixtures=[dict(type='lantern',at=[dx,eave-7],radius=92 if w>3 else 71)]
    elif crown=='stepped':
        fixtures=[dict(type='loft',at=[dx,eave-5],radius=80 if w>3 else 65)]
        for q in bays:
            x=q['socket'][0]
            if abs(x-dx)>179 and (q is primary or shape.getrandbits(1)):
                fixtures.append(dict(type='skylight',at=[x,(top+eave)//2],radius=min(49,q['radius'])))
    else:
        other=max(bays,key=lambda q:abs(q['socket'][0]-roof['ridge']))
        fixtures=[dict(type='louvers',at=[other['socket'][0],(top+eave)//2+18],radius=min(87,other['radius']))]
        if fire or legacy:
            fixtures.insert(0,dict(type='flue',at=[roof['ridge'],top],radius=51))
    for f in fixtures:
        if f['type'] in ('loft','glasshouse'):
            # Leave room for the projecting ridge cap above the sloped face.
            depth=f['at'][1]-77-round(f['radius']*.74)-18
            roof['pitch']=min(roof['pitch'],depth)
    roof['fixtures']=fixtures
    return dict(version=LEGACY,seed=seed,streams=seeds,recipe=deepcopy(recipe),lot=[w,h],
                door=door,door_px=[dx,b+1],pivot_px=[l,b+1],canvas=[w*CELL+96,h*CELL+192],
                facade=[l,eave,r,b],clearance=[dx-62,b-190,dx+62,b+1],roof=roof,bays=bays)


def plan(use,seed,*,lot=(5,4),door=None,recipe=None,world='timber',covering=None,form=None):
    d=_section(use,seed,lot=lot,door=door,recipe=recipe,world=world)
    if isinstance(world,dict):
        if covering is not None and 'covering' in world and world['covering']!=covering:
            raise ValueError('Conflicting roof covering choices')
        if covering is None:covering=world.get('covering','auto')
        roof_form=world['roof']
    else:
        roof_form={'timber':'pitch','east-asian':'swept','oasis':'terrace','outpost':'module'}[world]
    if covering is None:covering='auto'
    if covering not in COVERINGS:raise ValueError('Unknown roof covering')
    if form is None:form=d['recipe'].get('form',world.get('form','auto') if isinstance(world,dict) else 'auto')
    if form not in FORMS:raise ValueError('Unknown building form')
    d['form']=form
    from .bodies import arrange
    arrange(d,form)
    # Only outpost book fittings changed. Keep every other saved plan identical.
    books=world=='outpost' and any(
        q['opening']=='library' or
        (q['opening']=='casement' and q['front'] in ('chair','desk'))
        for q in d['bays'])
    d['version']=VERSION if books else SECTIONS
    d['covering']=covering
    d['roof']['covering']=({'pitch':'planks','swept':'thatch','vault':'shell','spire':'leaves',
                            'terrace':'earth','module':'alloy'}[roof_form] if covering=='auto' else covering)
    if world=='east-asian' and d['roof']['covering']=='thatch':
        d['roof']['material']='oak'
    return d


def _section(use,seed,*,lot,door,recipe,world):
    """Lay out the facade, then intersect the roof and its supported fittings."""
    if isinstance(world,dict):
        from .custom import check_world
        check_world(world)
        world=deepcopy(world)
    elif world not in WORLDS:
        raise ValueError('Unknown building world')
    layout=_layout(use,seed,lot=lot,door=door,recipe=recipe)
    if world!='timber':
        from .worlds import construct
        result=construct(layout,world)
        if isinstance(world,dict):
            result['world_sha256']=hashlib.sha256(json.dumps(world,sort_keys=True).encode()).hexdigest()
        return result
    result=assemble(layout)
    check_structure(result)
    return result


def validate(design):
    """Reject edits to generated sockets, streams or dimensions, including bools."""
    if not isinstance(design,dict):
        raise ValueError('Expected a design object')
    try:
        if design.get('version') in (SECTIONS,VERSION):
            expected=plan(None,design['seed'],lot=design['lot'],door=design['door'],
                          recipe=design['recipe'],world=design.get('world','timber'),
                          covering=design['covering'],form=design['form'])
            if design['version']==SECTIONS:
                expected['version']=SECTIONS
            if json.dumps(design,sort_keys=True)!=json.dumps(expected,sort_keys=True):
                raise ValueError('Design differs from generated plan')
            return
        if ('form' in design['recipe'] or len(design['recipe']['bays'])!=2 or
                isinstance(design.get('world'),dict) and 'form' in design['world']):
            raise ValueError('Unsupported legacy layout')
        if 'world' in design:
            if isinstance(design['world'],dict) and 'covering' in design['world']:
                raise ValueError('Legacy worlds have no covering choice')
            expected=_section(None,design['seed'],lot=design['lot'],door=design['door'],
                          recipe=design['recipe'],world=design['world'])
            if json.dumps(design,sort_keys=True)!=json.dumps(expected,sort_keys=True):
                raise ValueError('World design does not match its inputs')
            return
        if 'shell' in design:
            check_structure(design)
        # Pre-section designs must match their original complete layout. They
        # acquire a checked roof on replay without mutating the supplied JSON.
        expected=_layout(None,design['seed'],lot=design['lot'],door=design['door'],
                         recipe=design['recipe'],legacy='shell' not in design)
        if 'shell' in design:assemble(expected)
    except (KeyError,TypeError,IndexError,ArithmeticError) as exc:
        raise ValueError('Incomplete design') from exc
    if json.dumps(design,sort_keys=True)!=json.dumps(expected,sort_keys=True):
        raise ValueError('Design does not match this version, recipe, seed and lot')
