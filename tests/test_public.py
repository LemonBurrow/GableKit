"""Run from the root of the extracted source distribution."""
import copy
import random
from io import BytesIO
import json
from pathlib import Path
import unittest

from PIL import Image, ImageDraw
from gablekit import generate, replay, plan
from gablekit.colors import RAMPS


class PublicTest(unittest.TestCase):
    def count_material(self,image,box,material):
        colors={(*bytes.fromhex(c[1:]),255) for c in RAMPS[material]}
        crop=image.crop(box)
        return sum(n for n,c in crop.getcolors(crop.width*crop.height) if c in colors)

    def test_door_lights_are_fixed_glass_without_shelf_contents(self):
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        for use in ('smithy','bookshop','herbalist',None):
            with self.subTest(use=use):
                data,d=generate(use,7,recipe=recipe if use is None else None)
                x=d['door_px'][0];b=d['shell']['foundation']
                box=(x-20,b-142,x+21,b-97)
                with Image.open(BytesIO(data)) as image:
                    for key in ('foliage','terracotta','petal'):
                        self.assertEqual(self.count_material(image,box,key),0)
                    self.assertGreater(self.count_material(image,box,'oak'),100)

    def test_fixed_windows_leave_room_between_displays_and_share_lamp_color(self):
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        data,d=generate(None,31,lot=(6,3),door=1,recipe=recipe)
        with Image.open(BytesIO(data)) as image:
            displays=[]
            for bay in d['bays']:
                if bay['opening']!='glass':continue
                cx,t=bay['socket'];r=bay['radius'];y=bay['sill']
                for x in (cx-r//2,cx+r//2):
                    center=(x-13,t+65,x+14,y-24)
                    self.assertGreater(self.count_material(image,center,'honey'),600)
                    bottom=(x-23,y-23,x+24,y-3)
                    displays.append(any(self.count_material(image,bottom,k)>8
                                        for k in ('foliage','chestnut')))
            self.assertTrue(any(displays))
            self.assertFalse(any(a and b for a,b in zip(displays,displays[1:])))

    def test_coal_bed_is_visible_between_fire_and_foreground_anvil(self):
        for width,seed in ((3,1),(5,7)):
            data,d=generate('smithy',seed,lot=(width,4))
            fire=next(q for q in d['bays'] if q['opening']=='fire')
            x=fire['socket'][0];y=fire['sill']
            with Image.open(BytesIO(data)) as image:
                bed=(x-30,y-33,x+30,y-17)
                flames=(x-30,y-64,x+30,y-33)
                self.assertGreater(self.count_material(image,bed,'chestnut'),100)
                self.assertGreater(self.count_material(image,bed,'honey'),50)
                self.assertGreater(self.count_material(image,flames,'honey'),300)

    def test_herbs_clear_the_top_bottle_necks(self):
        for seed,width in ((1,3),(7,5)):
            data,d=generate('herbalist',seed,lot=(width,3))
            q=next(b for b in d['bays'] if b['opening']=='bottles')
            x,y=q['socket']
            a,z=x-q['radius']+9,x+q['radius']-9
            with Image.open(BytesIO(data)) as image:
                self.assertGreater(self.count_material(image,(a,y,z,y+35),'foliage'),40)
                self.assertEqual(self.count_material(image,(a,y+37,z,y+59),'foliage'),0)

    def test_joined_roof_and_overhang_at_both_door_limits(self):
        for use,lot,door in (('bookshop',(3,3),1),('bookshop',(8,6),6),('smithy',(8,6),1),
                             ('smithy',(8,3),6)):
            with self.subTest(use=use,lot=lot,door=door):
                data,d=generate(use,7,lot=lot,door=door)
                with Image.open(BytesIO(data)) as image:
                    alpha=image.getchannel('A')
                    l,e,r,b=d['facade']
                    # Both eaves extend past the posts, without clipping.
                    self.assertEqual(alpha.crop((l-10,e,r+10,e+5)).getextrema(),(255,255))
                    self.assertGreater(alpha.getbbox()[0],0)
                    self.assertLess(alpha.getbbox()[2],image.width)
                    if use=='bookshop':
                        # The high hip and recessed wing break the skyline.
                        edge=alpha.crop((l+6,0,l+7,e)).getbbox()[1]
                        middle=alpha.crop((l+105,0,r-105,e)).getbbox()[1]
                        self.assertGreater(edge,middle+20)
                    # Fill the exterior only. A transparent seam in the roof,
                    # brick return or flashing would remain zero.
                    ImageDraw.floodfill(alpha,(0,0),128)
                    self.assertGreater(alpha.crop((0,0,image.width,e+10)).getextrema()[0],0)

    def test_ventilation_does_not_invent_a_hearth(self):
        from gablekit.design import RECIPES
        recipe=dict(RECIPES['herbalist'],name='demo',roof='vented')
        d=plan(None,7,recipe=recipe)
        kinds=[f['type'] for f in d['roof']['fixtures']]
        self.assertNotIn('flue',kinds)
        self.assertIn('louvers',kinds)
        self.assertEqual(generate(None,7,recipe=recipe)[0],replay(d))

    def test_section_rejects_bad_bearings_drains_and_cuts_without_replanning(self):
        from gablekit.structure import check_structure
        def cases():
            for key,index in [('axis',2),('rim',0)]:
                d=plan('smithy',7)
                d['roof']['fixtures'][0][key][index][0 if key=='axis' else 2]+=4
                yield key,d
            d=plan('bookshop',31,lot=(6,3),door=1)
            d['shell']['blocks'][1][0][0]+=1
            yield 'step',d
            d=plan('bookshop',7)
            d['roof']['fixtures'][0]['valleys'][0][1][2]+=3
            yield 'valley',d
            d=plan('bookshop',7)
            d['shell']['gutter'][0][2]=1
            yield 'backfall',d
            d=plan('herbalist',7,lot=(8,3),door=1)
            d['shell']['posts'].pop(-2)
            yield 'post',d
        for name,bad in cases():
            with self.subTest(fault=name):
                with self.assertRaises(ValueError):check_structure(bad)
                with self.assertRaises(ValueError):replay(bad)

    def test_straight_fronts_keep_both_hips_symmetric(self):
        from gablekit.structure import check_structure,project
        room=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        for use in ('smithy','herbalist','bookshop',None):
            for seed,width,col in ((7,5,2),(19,5,2),(31,3,1),(7,8,1),(19,8,6)):
                d=plan(use,seed,lot=(width,4),door=col,recipe=room if use is None else None)
                s=d['shell']
                if 'return' in s:continue
                a,b,_,_,u,v=s['blocks'][0]
                self.assertEqual(u[0]-a[0],b[0]-v[0])
                self.assertEqual(project(s,u)[0]-a[0],b[0]-project(s,v)[0])
                u[0]+=1
                with self.assertRaises(ValueError):check_structure(d)

    def test_step_requires_a_return_in_the_wall_and_plinth(self):
        from gablekit.structure import check_structure
        for use in ('smithy','bookshop'):
            for seed in (7,19):
                self.assertEqual(len(plan(use,seed)['shell']['blocks']),1)
        d=plan('bookshop',31,lot=(6,3),door=1)
        s=d['shell']
        self.assertEqual(s['blocks'][0][1][0],s['return'][0])
        self.assertIn(s['return'][0],s['posts'])
        self.assertLess(d['bays'][-1]['foot'][1],s['foundation'])
        del s['return']
        with self.assertRaises(ValueError):check_structure(d)

    def test_hipped_dormer_closes_on_a_common_ridge(self):
        from gablekit.structure import check_structure
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        d=plan(None,7,recipe=recipe)
        rooflet=d['roof']['fixtures'][0]
        left,right=rooflet['valleys']
        self.assertEqual(left[0],right[0])
        self.assertLess(rooflet['lip'][0][1],rooflet['spine'][1])
        self.assertLess(rooflet['spine'][1],left[0][1])
        right[0][0]+=3
        with self.assertRaises(ValueError):check_structure(d)

    def test_stack_crosses_the_pitch_on_either_side(self):
        sides=set()
        for seed in (7,19):
            d=plan('smithy',seed)
            fire=next(q for q in d['bays'] if q['opening']=='fire')
            stack=next(f for f in d['roof']['fixtures'] if f['type']=='flue')
            x=fire['socket'][0]
            sides.add(x<d['door_px'][0])
            self.assertTrue(all(a[0]==x for a in stack['axis']))
            front,_,_,back,*_=stack['rim']
            self.assertLess(front[2],stack['axis'][4][2])
            self.assertLess(stack['axis'][4][2],back[2])
            self.assertGreater(stack['axis'][5][2],max(v[4][2] for v in d['shell']['blocks']))
        self.assertEqual(sides,{True,False})

    def test_roundtrip_geometry_and_seed(self):
        for use in ('herbalist','smithy','bookshop'):
            with self.subTest(use=use):
                data,design=generate(use,7)
                self.assertEqual(data,replay(json.loads(json.dumps(design))))
                self.assertNotEqual(design['roof'],plan(use,19)['roof'])
                with Image.open(BytesIO(data)) as im:
                    self.assertEqual(im.mode,'RGBA')
                    self.assertEqual(list(im.size),design['canvas'])
                    self.assertEqual({v for n,v in im.getchannel('A').getcolors()},{0,255})
                    l,t,r,b=im.getchannel('A').getbbox()
                    self.assertTrue(l>0 and t>0 and r<im.width and b<im.height)

    def test_custom_data_and_constraints(self):
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        data,d=generate(None,13,lot=(6,3),door=1,recipe=recipe)
        # A second floor and a wide glasshouse must share the shallow roof.
        small,layout=generate(None,19,lot=(4,3),door=1,recipe=dict(recipe,roof='garden'))
        with Image.open(BytesIO(small)) as im:
            self.assertGreater(im.getchannel('A').getbbox()[1],0)
        self.assertEqual(d['door_px'],[240,528])
        self.assertEqual(d['recipe'],recipe)
        self.assertTrue(data.startswith(b'\x89PNG'))
        for bad in [dict(recipe,roof='unknown'),dict(recipe,extra=True),dict(recipe,bays=recipe['bays']*2)]:
            with self.assertRaises(ValueError):plan(None,13,recipe=bad)
        for use,lot,door in [('no-such-use',(5,4),2),('smithy',(3,3),0),('bookshop',(2,4),1),
                             ('herbalist',(5,4),4),('herbalist',(5,4),True)]:
            with self.assertRaises(ValueError):plan(use,1,lot=lot,door=door)

    def test_reading_room_furniture_stays_above_a_continuous_sill(self):
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        for seed,width,column in ((1,3,1),(7,5,2),(19,8,6)):
            data,d=generate(None,seed,lot=(width,3),door=column,recipe=recipe)
            swap=copy.deepcopy(recipe)
            for bay in swap['bays']:
                bay['front']='chair' if bay['front']=='desk' else 'desk'
            changed,_=generate(None,seed,lot=(width,3),door=column,recipe=swap)
            with Image.open(BytesIO(data)) as im, Image.open(BytesIO(changed)) as other:
                for q in d['bays']:
                    if q['opening']!='casement':continue
                    x,y=q['socket'];r=q['radius'];s=q['sill']
                    # Swapping real indoor furniture changes the glass view only.
                    outside=(x-r,s-2,x+r,im.height)
                    inside=(x-r+6,y+31,x+r-6,s-6)
                    self.assertTrue(im.crop(outside).tobytes()==other.crop(outside).tobytes(),
                                    (seed,q['front'],'furniture outside the sill'))
                    self.assertNotEqual(im.crop(inside).tobytes(),other.crop(inside).tobytes())
                    for image in (im,other):
                        self.assertEqual(self.count_material(image,(x-r+3,s+3,x+r-3,s+4),'oak'),2*r-6)
                        self.assertEqual(image.getchannel('A').crop((x-r,q['foot'][1]+1,x+r,im.height)).getbbox(),None)

    def test_reading_furniture_is_reusable_and_keeps_the_door_clear(self):
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        self.assertEqual({q['front'] for q in recipe['bays']},{'chair','desk'})
        self.assertTrue(all(q['opening']=='casement' for q in recipe['bays']))
        for width,column in ((3,1),(6,4)):
            data,d=generate(None,31,lot=(width,3),door=column,recipe=recipe)
            self.assertEqual(data,replay(dict(d,recipe=dict(recipe,name='study'))))
            # A change of furniture may not paint over the entrance.
            other=copy.deepcopy(recipe)
            for q in other['bays']:q['front']='planter'
            changed,_=generate(None,31,lot=(width,3),door=column,recipe=other)
            with Image.open(BytesIO(data)) as after, Image.open(BytesIO(changed)) as before:
                box=d['clearance']
                self.assertEqual(after.crop(box).tobytes(),before.crop(box).tobytes())
                for q in d['bays']:
                    if q['front']=='clear':continue
                    a,b=q['posts']
                    # Keep the same sampling dimensions and material minima,
                    # relative to the inside floor rather than the paving.
                    y=q['sill']-11
                    box=(a,y-92,b,y)
                    self.assertNotEqual(after.crop(box).tobytes(),before.crop(box).tobytes())
                    x=q['foot'][0]
                    if q['front']=='chair':
                        self.assertGreater(self.count_material(after,(x-14,y-76,x+18,y-14),'petal'),900)
                    else:
                        self.assertGreater(self.count_material(after,(a,y-94,b,y-53),'verdigris'),200)
                        self.assertGreater(self.count_material(after,(x-20,y-67,x+12,y-41),'lime'),300)

    def test_recessed_desks_keep_the_shade_clear_of_the_window_head(self):
        from gablekit.fittings import reading_furniture
        from gablekit.relief import Relief
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        recipe.update(floors=1,roof='stepped',bays=recipe['bays'][::-1])
        green={(*bytes.fromhex(c[1:]),255) for c in RAMPS['verdigris']}
        for seed,lot,door,side in ((31,(6,6),1,'right'),(6,(5,3),3,'left')):
            with self.subTest(seed=seed,side=side):
                data,d=generate(None,seed,lot=lot,door=door,recipe=recipe)
                q=next(q for q in d['bays'] if q['front']=='desk')
                x,y=q['socket'];a,z=q['posts'];floor=q['sill']-11
                self.assertEqual(x<d['door_px'][0],side=='left')
                self.assertLess(q['foot'][1],d['shell']['foundation'])
                layer=Relief(tuple(d['canvas']),random.Random(d['streams']['fittings']),weathered=True)
                reading_furniture(layer,q)
                _,top,right,bottom=layer.mat.getbbox()
                # Only the lamp is green on the desk's right half. Sample those
                # exact pixels after glazing, excluding the rear shelves.
                shade=[(u,v) for v in range(top,floor) for u in range(x,right)
                       if layer.mat.getpixel((u,v))==layer.ids['verdigris']]
                self.assertGreater(len(shade),400)
                with Image.open(BytesIO(data)) as image:
                    visible=sum(image.getpixel(p) in green for p in shade)
                    self.assertGreater(visible,len(shade)*.7)
                    self.assertGreater(self.count_material(image,(a,floor-94,z,floor-53),'verdigris'),200)
                    self.assertGreater(self.count_material(image,(x-20,floor-67,x+12,floor-41),'lime'),300)
                self.assertGreaterEqual(top-(y+29),5)
                self.assertEqual(bottom,floor+1)
                self.assertIsNone(layer.mat.crop(d['clearance']).getbbox())

    def test_solid_furniture_has_two_connected_feet_inside_the_opening(self):
        from gablekit.fittings import reading_furniture
        from gablekit.relief import Relief
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        for width,seed in ((3,1),(5,7),(5,19)):
            d=plan(None,seed,lot=(width,4),recipe=recipe)
            for bay in d['bays']:
                if bay['opening']!='casement':continue
                x,t=bay['socket'];sill=bay['sill'];floor=sill-11
                layer=Relief(tuple(d['canvas']),random.Random(d['streams']['fittings']),weathered=True)
                reading_furniture(layer,bay)
                mask=layer.mat.point([0]+[255]*255)
                l,top,r,bottom=mask.getbbox()
                self.assertTrue(x-bay['radius']<l<r<x+bay['radius'])
                self.assertTrue(t+29<top<bottom<=sill-5)
                self.assertIsNone(mask.crop(d['clearance']).getbbox())

                def supported(pixels):
                    # Start at the seat or drawer, excluding the window, lamp stand,
                    # floor, curtain and painted shadow from the component.
                    if not pixels.getpixel((x,floor-28)):return False
                    body=pixels.copy()
                    ImageDraw.floodfill(body,(x,floor-28),128)
                    row=[body.getpixel((u,floor))==128 for u in range(l-1,r+1)]
                    return sum(on and not prev for prev,on in zip(row,row[1:]))==2 and sum(row)>=6

                self.assertTrue(supported(mask),(width,seed,bay['front']))
                floating=Image.new('L',mask.size)
                floating.paste(mask,(0,-16))
                self.assertFalse(supported(floating))
                for left,right in ((l,x),(x,r)):
                    broken=mask.copy()
                    # Leave the foot on the floor but sever its connection.
                    ImageDraw.Draw(broken).rectangle((left,floor-10,right,floor-7),fill=0)
                    self.assertFalse(supported(broken))

    def test_furnishing_the_right_window_does_not_repaint_left_exterior(self):
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        recipe['bays'][1]=dict(opening='glass',canopy='trellis',front='plants')
        data,d=generate(None,7,recipe=recipe)
        self.assertEqual(d['bays'][0]['front'],'plants')
        recipe['bays'][0]['front']='planter'
        other,_=generate(None,7,recipe=recipe)
        with Image.open(BytesIO(data)) as a, Image.open(BytesIO(other)) as b:
            zone=(0,0,d['clearance'][2],a.height)
            self.assertTrue(a.crop(zone).tobytes()==b.crop(zone).tobytes())

    def test_custom_name_has_no_visual_effect_and_color_is_independent(self):
        d=plan('herbalist',7)
        recipe=dict(d['recipe'],name='another-name')
        self.assertEqual(replay(d),generate(None,7,recipe=recipe)[0])
        variant=plan(None,7,recipe=dict(recipe,materials=['slate']))
        self.assertEqual(d['bays'],variant['bays'])
        self.assertEqual(d['roof']['fixtures'],variant['roof']['fixtures'])
        self.assertEqual(variant['roof']['material'],'slate')
        recipe=copy.deepcopy(plan('smithy',7)['recipe'])
        recipe['bays'][0]['canopy']='shade'
        with self.assertRaises(ValueError):plan(None,7,recipe=recipe)

    def test_mounts_and_working_space(self):
        for use in ('herbalist','smithy','bookshop'):
            for w in range(3,9):
                for col in range(1,w-1):
                    d=plan(use,31,lot=(w,3),door=col)
                    left,_,right,_=d['clearance']
                    for bay in d['bays']:
                        u,v=bay['posts']
                        x,y=bay['socket']
                        self.assertTrue(v<left or u>right)
                        self.assertLessEqual(u+bay['radius'],x)
                        self.assertGreaterEqual(v-bay['radius'],x)
                        self.assertEqual(y,d['roof']['header'])
                    fixtures=sorted((f['at'][0]-f['radius']-8,f['at'][0]+f['radius']+8)
                                    for f in d['roof']['fixtures'])
                    for a,b in zip(fixtures,fixtures[1:]):
                        self.assertLess(a[1],b[0])

    def test_tampered_plan_cannot_be_replayed(self):
        d=plan('smithy',31)
        for key in ('seed','version','door_px','bays','roof'):
            bad=copy.deepcopy(d)
            if key=='bays':bad[key][0]['socket'][0]=d['door_px'][0]
            elif key=='roof':bad[key]['top']=-12
            else:bad[key]=None
            with self.assertRaises(ValueError):replay(bad)


    def test_projected_structure_rejects_missing_roof_and_supports(self):
        from gablekit.structure import check_structure
        for group,key in (('roof','core'),('shell','supports')):
            design=plan('smithy',7,world='oasis')
            check_structure(design)
            design[group][key]=[]
            with self.subTest(key=key),self.assertRaises(ValueError):check_structure(design)

    def test_outpost_book_fittings_keep_the_old_edition_and_entrance(self):
        recipe=json.loads((Path(__file__).parents[1]/'recipes/reading-room.json').read_text())
        for use in ('bookshop',None):
            data,d=generate(use,7,world='outpost',recipe=None if use else recipe)
            self.assertEqual(d['version'],'0.2.1')
            old=replay(dict(d,version='0.2.0'))
            self.assertNotEqual(data,old)
            now,before=[Image.open(BytesIO(v)) for v in (data,old)]
            x,b=d['door_px']
            for box in ((x-66,b-192,x+66,b),(0,0,now.width,d['shell']['plate'])):
                self.assertEqual(now.crop(box).tobytes(),before.crop(box).tobytes())
        with self.assertRaises(ValueError):
            replay(dict(plan('herbalist',7,world='outpost'),version='0.2.1'))

    def test_world_selection_preserves_existing_layout_and_legacy_replay(self):
        from gablekit.design import _layout
        old=_layout('smithy',7,legacy=True)
        plain,d=generate('smithy',7)
        self.assertEqual((plain,d),generate('smithy',7,world='timber'))
        self.assertNotIn('world',d)
        self.assertNotEqual(plain,replay(old))
        self.assertEqual(d['version'],'0.2.0')
        self.assertEqual(d['roof']['covering'],'planks')
        self.assertEqual(replay(old),replay(json.loads(json.dumps(old))))
        for invalid in ('',None,True,'unknown'):
            with self.assertRaises(ValueError):plan('smithy',1,world=invalid)

    def test_world_sections_and_opaque_roof_joints(self):
        from gablekit.structure import check_structure
        silhouettes=set()
        for world in ('east-asian','oasis','outpost'):
            for seed,lot,door in ((7,(5,4),2),(19,(8,3),6),(31,(8,6),1),(1,(3,3),1)):
                data,d=generate('smithy',seed,lot=lot,door=door,world=world)
                self.assertEqual(data,replay(json.loads(json.dumps(d))))
                with Image.open(BytesIO(data)) as im:
                    alpha=im.getchannel('A')
                    l,t,r,b=alpha.getbbox()
                    self.assertGreater(min(l,t,im.width-r,im.height-b),0)
                    if seed==7:silhouettes.add(alpha.tobytes())
                    ImageDraw.floodfill(alpha,(0,0),128)
                    # A raised floor can have air between its supports.
                    plate=d['shell']['plate']
                    self.assertEqual(alpha.crop((0,0,im.width,plate)).histogram()[0],0)
                    self.assertTrue(all(im.getpixel(tuple(pt))[3] for pt in d['shell']['supports']))
                    x,y=d['roof']['fixtures'][0]['at']
                    self.assertEqual(im.getpixel((x,y))[3],255)
                bad=copy.deepcopy(d)
                bad['roof']['fixtures'][0]['axis'][3][0]+=1
                with self.assertRaises(ValueError):check_structure(bad)
                with self.assertRaises(ValueError):replay(bad)
                bad=copy.deepcopy(d)
                bad['world']='timber'
                with self.assertRaises(ValueError):replay(bad)
        self.assertEqual(len(silhouettes),3)

    def test_custom_world_desk_and_name_independence(self):
        recipe=json.loads((Path(__file__).resolve().parents[1]/'recipes/reading-room.json').read_text())
        for world in ('east-asian','oasis','outpost'):
            data,d=generate(None,31,lot=(6,3),door=1,recipe=recipe,world=world)
            self.assertEqual(data,generate(None,31,lot=(6,3),door=1,
                                           recipe=dict(recipe,name='study'),world=world)[0])
            desk=next(q for q in d['bays'] if q['front']=='desk')
            x,h=desk['socket'];s=desk['sill'];r=desk['radius']
            with Image.open(BytesIO(data)) as im:
                self.assertGreater(self.count_material(im,(x-r+7,h+29,x+r-7,s-10),'verdigris'),80)
                self.assertEqual(im.getchannel('A').crop((x-r,s,x+r,s+5)).getextrema(),(255,255))


class CustomDataTest(unittest.TestCase):
    def read(self,path):
        return json.loads((Path(__file__).resolve().parents[1]/path).read_text())

    def test_world_and_recipe_are_independent_and_self_contained(self):
        for name in ('coral','fairy'):
            world=self.read('worlds/'+name+'.json')
            for shop in ('music-shop','observatory'):
                recipe=self.read('recipes/'+shop+'.json')
                png,d=generate(None,7,world=world,recipe=recipe)
                recipe['bays'][0]['art'].clear()
                self.assertEqual(png,replay(json.loads(json.dumps(d))))
                self.assertEqual(world,d['world'])
                d['world']['trim']='slate'
                with self.assertRaises(ValueError):replay(d)
            self.assertEqual(plan('smithy',1,world=world)['world'],world)
        for world in ('timber','east-asian','oasis','outpost'):
            d=plan(None,19,world=world,recipe=self.read('recipes/observatory.json'))
            self.assertEqual(d['recipe']['name'],'observatory')

    def test_body_and_covering_are_orthogonal(self):
        from gablekit.design import FORMS, COVERINGS
        world=self.read('worlds/coral.json')
        recipe=self.read('recipes/music-shop.json')
        for form in FORMS[1:]:
            d=plan(None,7,recipe=recipe,world=world,form=form)
            self.assertEqual(d['shell']['form'],form)
            self.assertEqual(d['roof']['covering'],'shell')
            for kind in COVERINGS[1:]:
                other=plan(None,7,recipe=recipe,world=world,form=form,covering=kind)
                self.assertEqual(other['shell'],d['shell'])
                self.assertEqual(other['roof']['covering'],kind)
                self.assertEqual(other['door_px'],d['door_px'])
        for n in range(3):
            data,d=generate(None,1,world=dict(world,form='reef',covering='leaves'),
                            recipe=dict(recipe,bays=recipe['bays'][:n],form='pods'))
            self.assertEqual(d['shell']['form'],'pods')
            self.assertEqual(sum(q['opening']=='display' for q in d['bays']),n)
            self.assertEqual(data,replay(d))
        for kwargs in (dict(form='bad'),dict(covering='bad'),
                       dict(world=dict(world,covering='shell'),covering='tiles')):
            with self.assertRaises(ValueError):plan('bookshop',7,**kwargs)

    def test_data_boundaries(self):
        world=self.read('worlds/coral.json')
        for bad in (dict(height=True),dict(height=301),dict(cover='other'),
                    dict(prompt='ignored'),dict(door='other'),dict(windows=None)):
            with self.assertRaises(ValueError):plan('bookshop',1,world=dict(world,**bad))
        recipe=self.read('recipes/music-shop.json')
        for part in (['box',-33,0,5,7,'oak'],['box',20,0,16,10,'oak'],
                     ['oval',-4,5,8,8,'oak'],['box',1,0,4,81,'oak'],
                     ['box',True,0,7,7,'oak'],['url',0,0,3,3,'oak'],
                     ['diamond',0,0,3,3,'invalid']):
            recipe['bays'][0]['art']={'sill':[part]}
            with self.assertRaises(ValueError):plan(None,1,recipe=recipe,world=world)
        recipe['bays'][0]['art']={'street':[['box',-20,0,10,8,'oak'],['box',10,8,5,5,'brass']]}
        with self.assertRaises(ValueError):plan(None,7,recipe=recipe)

    def test_mix_and_match_world_fields(self):
        world=self.read('worlds/coral.json')
        data,d=generate('bookshop',1,world=world)
        for key,value in [('wall','posts'),('door','lock'),('windows','arch'),
                          ('base','oak'),('height',146),('ornament','none'),('roof','spire')]:
            alternate,_=generate('bookshop',1,world=dict(world,**{key:value}))
            self.assertNotEqual(data,alternate,key)


if __name__=='__main__':unittest.main()
