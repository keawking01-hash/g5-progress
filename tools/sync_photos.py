# Pull approved Gate 5 OA photos from the LINE bot (read-only endpoints) -> photos/ + g5_photos.js
# Run by .github/workflows/g5-photos.yml. Only photos in the bot's G5Approved sheet (from the approved daily PDF) are served.
import base64, io, json, os, sys, urllib.request
from PIL import Image
URL = os.environ['BOT_URL'].strip()
def get(q):
    with urllib.request.urlopen(URL + ('&' if '?' in URL else '?') + q, timeout=120) as r: t = r.read().decode('utf-8')  # follows the googleusercontent redirect
    try: d = json.loads(t)
    except ValueError: print('endpoint not live yet (non-JSON reply) - nothing to do'); sys.exit(0)
    if isinstance(d, dict) and d.get('error'): raise SystemExit(f'bot error for {q}: {d["error"]}')  # bot errors come back as HTTP 200
    return d
rows = get('f=g5_photos')['rows']
rows.sort(key=lambda r: (r['date'], r['kind'], r['timestamp'], r['fileId']))
out, cnt, new = [], {}, 0
os.makedirs('photos', exist_ok=True)
for r in rows:
    k = (r['date'], r['kind']); cnt[k] = cnt.get(k, 0) + 1
    base = f"photos/{r['date']}_{r['kind']}_{cnt[k]:02d}"
    sig, stamp = r['fileId'][-8:], base + '.id'  # sig detects replacement when a day is re-approved
    if not (os.path.exists(base + '.jpg') and os.path.exists(stamp) and open(stamp).read() == sig):
        im = Image.open(io.BytesIO(base64.b64decode(get('f=g5_photo&id=' + r['fileId'])['b64']))).convert('RGB')  # re-encode drops EXIF/GPS
        a = im.copy(); a.thumbnail((1280, 1280)); a.save(base + '.jpg', quality=80, optimize=True)
        t = im.copy(); t.thumbnail((360, 360)); t.save(base + '_t.jpg', quality=72, optimize=True)
        open(stamp, 'w').write(sig); new += 1
    out.append([r['date'], r['kind'], r['timestamp'], r.get('location') or '', r.get('activity') or '', base])
keep = {p[5].split('/', 1)[1] for p in out}
for f in os.listdir('photos'):  # drop photos no longer approved
    if f.rsplit('.', 1)[0].removesuffix('_t') not in keep: os.remove('photos/' + f)
js = 'window.G5_PHOTOS=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'
if not os.path.exists('g5_photos.js') or open('g5_photos.js', encoding='utf-8').read() != js:
    open('g5_photos.js', 'w', encoding='utf-8').write(js)
print(f'{len(out)} approved photos, {new} downloaded')
