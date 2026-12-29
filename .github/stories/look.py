"""Read only: download Instagram's own copy of the live Stories and test that each image is whole."""
import io, os, subprocess, sys, urllib.request
sys.argv = ['x', 'check']; sys.path.insert(0, '.github/stories')
import publish as p
from PIL import Image
t = os.environ['IG_TOKEN'].strip()
os.makedirs('out', exist_ok=True)
for m in p.call('GET', f'{p.VERSION}/{p.account(t)}/stories', t, fields='id,timestamp,media_type,media_url').get('data', []):
    r = urllib.request.urlopen(m['media_url'], timeout=60); d = r.read()
    open(f"out/{m['id']}.jpg", 'wb').write(d)
    try:
        i = Image.open(io.BytesIO(d)); i.load(); i = i.convert('RGB'); ok = 'decodes'
        px = list(i.resize((108, 192), 0).getdata()); g = sum(q == (128, 128, 128) for q in px) / len(px)
    except Exception as e:
        ok, g = repr(e), -1
    print('::notice::LOOK', m['id'], m['timestamp'], m['media_type'], len(d), r.headers.get('Content-Length'), d[-2:].hex(), i.size, ok, f'gray={g:.2f}')
