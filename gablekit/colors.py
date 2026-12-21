"""Material colors at 48 light levels."""

def ramp(stops):
    colors = [bytes.fromhex(c) for c in stops.split()]
    def shade(n):
        t = n * (len(colors)-1) / 47
        i = min(len(colors)-2, int(t))
        return '#' + bytes(round(a+(b-a)*(t-i)) for a,b in zip(colors[i], colors[i+1])).hex()
    return tuple(shade(i) for i in range(48))


# Colored occlusion, body pigment, diffuse light and a material-specific glint.
RAMPS = {
    'chestnut': ramp('351e29 673436 9c5250 c77567 ec9e84 ffc8a2 ffead2'),
    'terracotta': ramp('40202b 743831 a4553e d37e52 efa370 ffd098 fff0c8'),
    'slate': ramp('1e2031 37384e 4b5b73 627e96 89a8b4 bdd1ce f0ead6'),
    'oak': ramp('281921 55312a 80482d a8653b ce9155 f1bf7a ffe4a7'),
    'lime': ramp('593835 916150 c69275 ebc39b ffdfb9 fff0d6 fff9e9'),
    'ashlar': ramp('422b30 77504a a97b68 cfa18b eac3a6 fce2c5 fff6e0'),
    'honey': ramp('46232b 89401d c76b24 f4a234 ffd766 fff1a6 ffffea'),
    'brass': ramp('281921 572d1d 955020 d9842f ffbb42 ffe787 fff6c5'),
    'foliage': ramp('201c21 343018 4b521c 748123 a2a932 ccd450 f8e784'),
    'petal': ramp('501c30 8c243d c33752 eb5868 ff8c87 ffc1a6 fff3da'),
    'verdigris': ramp('192029 233c3d 2f605a 4d8980 78b19c aed4ac e8f0cd'),
}

WORLD_RAMPS = {
    'lacquer': ramp('220f1a 571724 932721 c44129 e26737 ffad68 ffe4ae'),
    'tile': ramp('0f1722 1c2a38 2a424c 45626b 709293 a4c3ba dfe9d5'),
    'adobe': ramp('472133 874038 be6540 da8a50 eeaf68 ffd393 fff3c9'),
    'alloy': ramp('111322 242d44 44516a 72839a a6b8c7 dbe4e6 fff9e5'),
    'ion': ramp('0b1328 102c49 075578 0d93ae 3ee2e6 9afff4 f7ffff'),
}
RAMPS.update(WORLD_RAMPS)
