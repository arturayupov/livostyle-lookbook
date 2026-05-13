"""Batch render Livostyle lookbook videos from product selection."""
import os, json, subprocess, time
from pathlib import Path

sel = json.load(open('src/selection.json'))
Path('videos').mkdir(exist_ok=True)

manifest = []
ok = fail = 0
t0 = time.time()
for i, p in enumerate(sel, 1):
    out = f'videos/{p["handle"]}.mp4'
    if Path(out).exists() and Path(out).stat().st_size > 100000:
        manifest.append({'handle': p['handle'], 'title': p['title'],
                         'price': p['price']['min_usd'], 'url': p['url'],
                         'video': out, 'cached': True})
        ok += 1
        continue
    # Escape title for shell-safe drawtext
    title = p['title'].replace("'", '').replace(':', ' ').replace(',', ' ').replace('\\', '')[:50]
    price = int(p['price']['min_usd'])
    img = p['featured_image_url']
    try:
        r = subprocess.run(['bash', 'src/render_one.sh', img, title, str(price), out],
                           capture_output=True, text=True, timeout=20)
        if r.returncode == 0 and Path(out).exists():
            manifest.append({'handle': p['handle'], 'title': p['title'],
                             'price': p['price']['min_usd'], 'url': p['url'],
                             'video': out, 'product_type': p.get('product_type'),
                             'rating': p.get('reviews',{}).get('rating'),
                             'image': p['featured_image_url']})
            ok += 1
        else:
            fail += 1
            print(f'  ✗ {p["handle"]}: {r.stderr[-150:]}')
    except subprocess.TimeoutExpired:
        fail += 1
        print(f'  ✗ {p["handle"]}: timeout')
    if i % 5 == 0 or i == len(sel):
        elapsed = int(time.time() - t0)
        print(f'  {i}/{len(sel)} — {ok} ok, {fail} fail, {elapsed}s', flush=True)
    # Checkpoint
    if i % 10 == 0:
        json.dump(manifest, open('videos/manifest.json','w'), indent=2)
    if time.time() - t0 > 38: break

json.dump(manifest, open('videos/manifest.json','w'), indent=2)
print(f'\nFinal: {ok} ok, {fail} fail, {int(time.time()-t0)}s')
