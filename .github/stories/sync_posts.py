"""Mirror the Instagram feed into posts/posts.js. Usage: sync_posts.py sync|check

Every feed post that is not written by hand in script.js gets a tile: its first
slide as the picture, its title and score from posts/prepared.json when an entry
there matches the caption, otherwise from the caption itself. The list is rebuilt
on every run, so an edited caption or a deleted post is followed too.

"check" reads Instagram and prints the result, without writing anything.
"""
import io, json, os, re, sys, urllib.request
from pathlib import Path

from PIL import Image, ImageOps

from publish import VERSION, ApiError, account, call

OUT = Path('posts/posts.js')
PREPARED = Path('posts/prepared.json')
IMAGES = Path('posts')
SIZE = (720, 900)  # same as the hand-made covers
FIELDS = ('id,caption,media_type,media_url,thumbnail_url,permalink,timestamp,'
          'children{media_type,media_url,thumbnail_url}')


def feed(token):
    """All feed posts, newest first. Stories are not part of this list."""
    user, found, after = account(token), [], {}
    while True:
        page = call('GET', f'{VERSION}/{user}/media', token, fields=FIELDS, limit=50, **after)
        found += page.get('data', [])
        if not page.get('paging', {}).get('next'):
            return found
        after = {'after': page['paging']['cursors']['after']}


def shortcode(url):
    m = re.search(r'instagram\.com/(?:[\w.]+/)?(?:p|reel|tv)/([\w-]+)', url or '')
    return m.group(1) if m else None


def picture(media):
    first = (media.get('children', {}).get('data') or [media])[0]
    return first.get('thumbnail_url') or (first.get('media_url') if first.get('media_type') != 'VIDEO' else None)


def title(text):
    """First sentence of the first line that is not just hashtags."""
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            line = re.match(r'.+?[.!?…]+(?=\s|$)|.+', line).group()
            return line if len(line) <= 90 else line[:90].rsplit(' ', 1)[0] + '…'
    return ''


def tile(media, code, prepared):
    caption = media.get('caption') or ''
    base = {'url': f'https://www.instagram.com/p/{code}/', 'cover': f'./{IMAGES}/{code}.webp'}
    for p in prepared:
        if p['match'].casefold() in caption.casefold():
            return base | {k: v for k, v in p.items() if k != 'match'}
    # Captions are Azerbaijani, a line with only a dash, then English.
    az, *en = re.split(r'^\s*[—–-]+\s*$', caption, maxsplit=1, flags=re.M)
    az = title(az) or 'Yeni paylaşım.'
    en = title(en[0]) if en else ''
    en = en or (az if az != 'Yeni paylaşım.' else 'New post.')
    score = re.search(r'\b(10|\d)([.,]\d)?\s*/\s*10\b', caption)
    if score:
        base['score'] = score.group(1) + (score.group(2) or '.0').replace(',', '.')
    return base | {'az': {'headline': az, 'alt': f'Instagram paylaşımının üz qabığı: {az}'},
                   'en': {'headline': en, 'alt': f'Cover of the Instagram post: {en}'}}


def main():
    write = sys.argv[1] == 'sync'
    token = os.environ.get('IG_TOKEN', '').strip()
    if not token:
        sys.exit('::error::IG_TOKEN secret is missing.')
    by_hand = {shortcode(u) for u in re.findall(r"url: '([^']+)'", Path('script.js').read_text(encoding='utf-8'))}
    prepared = json.loads(PREPARED.read_text(encoding='utf-8'))
    try:
        found = feed(token)
    except (ApiError, KeyError) as e:
        sys.exit(f'::error::{e}')
    if not found:
        sys.exit('::error::Instagram returned no posts, leaving the site as it is.')
    tiles = []
    for media in found:
        code = shortcode(media.get('permalink'))
        if not code or code in by_hand:
            continue
        file = IMAGES / f'{code}.webp'
        if not file.exists():
            source = picture(media)
            if not source:
                print(f'::warning::{code} has no picture yet, skipped.')
                continue
            with urllib.request.urlopen(source, timeout=60) as r:
                image = Image.open(io.BytesIO(r.read())).convert('RGB')
            if write:
                ImageOps.fit(image, SIZE, Image.Resampling.LANCZOS).save(file, 'WEBP', quality=82, method=6)
        tiles.append(tile(media, code, prepared))
    print(f'::notice::{len(found)} posts on Instagram, {len(tiles)} added automatically: '
          + ' | '.join(f"{t['url']} {t['az']['headline']} {t.get('score', '')}" for t in tiles))
    if not write:
        return
    OUT.write_text('/* Avtomatik yaranır (.github/stories/sync_posts.py), əl ilə dəyişmə. */\n'
                   'window.instagramPosts = ' + json.dumps(tiles, ensure_ascii=False, indent=2) + ';\n',
                   encoding='utf-8')
    keep = {Path(t['cover']).name for t in tiles}
    for old in IMAGES.glob('*.webp'):
        if old.name not in keep:
            old.unlink()


if __name__ == '__main__':
    main()
