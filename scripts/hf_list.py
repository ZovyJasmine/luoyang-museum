# -*- coding: utf-8 -*-
import json, urllib.request
u = 'https://hf-mirror.com/api/models/Xenova/clip-vit-base-patch32'
r = json.loads(urllib.request.urlopen(u, timeout=30).read().decode('utf-8'))
print('modelId:', r.get('modelId'))
for s in r.get('siblings', []):
    print('  ', s['rfilename'])