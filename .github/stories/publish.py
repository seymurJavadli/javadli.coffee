"""Publish due, approved Instagram Stories. Usage: publish.py publish|check|replace

Queue: stories/queue.json on main -> [{"id","at","file","approved"}]
       "at" is Baku time, e.g. "2026-12-28T10:00". "file" is a JPEG in stories/.
       A feed carousel has "files" (2-10 JPEGs) and "caption" instead of "file".
       Its optional "tags" are people tagged on the first slide: [{"username","x","y"}].
State: state.json on the stories-state branch (checked out in .state).

A Story is marked "claimed" and pushed before it is published, so a crash can
lose a Story but never post it twice.

Instagram once stored a half-downloaded image (29 Dec 2026, bottom 80% gray), so
its own copy is compared with ours after publishing. A damaged Story is marked
"broken", the rest of its series is held back, and the run fails.
Mode "replace" posts the last Story again if it is damaged, after trying to delete it.

IG_TOKEN is a system-user token from Meta's Unified login setup. It has no
expiry date, so nothing is refreshed here.
"""
import io, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

API = os.environ.get('IG_API', 'https://graph.facebook.com')
VERSION = 'v25.0'
USERNAME = 'coffeearchive.by.j'
BASES = os.environ.get('IMAGE_BASES', 'https://javadli.coffee/stories '
        'https://raw.githubusercontent.com/seymurJavadli/javadli.coffee/main/stories').split()
BAKU = ZoneInfo('Asia/Baku')
MAX_AGE = timedelta(hours=20)
MAX_TRIES = 5
POLL = float(os.environ.get('POLL_SECONDS', '5'))
QUEUE = Path('stories/queue.json')
STATE_DIR = Path('.state')
STATE = STATE_DIR / 'state.json'


class ApiError(Exception):
    pass


def call(method, path, token, **params):
    url = f'{API}/{path}'
    data = None
    if method == 'GET':
        url += '?' + urllib.parse.urlencode(params) if params else ''
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e)['error']['message']
        except Exception:
            msg = 'no details'
        raise ApiError(f'{path.split("/")[-1]}: HTTP {e.code}: {msg}'.replace(token, '***')) from None
    except (OSError, ValueError) as e:
        raise ApiError(f'{path.split("/")[-1]}: {type(e).__name__}') from None


def account(token):
    found = call('GET', f'{VERSION}/me/assigned_instagram_accounts', token,
                 fields='id,username').get('data', [])
    for a in found:
        if a.get('username') == USERNAME:
            return a['id']
    raise ApiError(f'@{USERNAME} is not connected to this token')


def git(*args):
    return subprocess.run(['git', '-C', str(STATE_DIR), '-c', 'user.name=stories-bot',
                           '-c', 'user.email=stories-bot@users.noreply.github.com', *args],
                          capture_output=True, text=True)


def save(state, message):
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    git('add', '-A')
    git('commit', '-m', message)
    for _ in range(3):
        if git('push', 'origin', 'HEAD:stories-state').returncode == 0:
            return
        time.sleep(POLL)
    sys.exit('::error::State could not be saved, stopping.')


def image_url(name):
    for base in BASES:
        url = f'{base}/{urllib.parse.quote(name)}'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=30) as r:
                if r.headers.get_content_type() == 'image/jpeg':
                    return url
        except OSError:
            pass
    raise ApiError(f'{name} is not reachable as a JPEG')


def damage(ours, theirs):
    """Share of the picture that differs between our JPEG and Instagram's copy, 0 to 1."""
    from PIL import Image
    size = (54, 96)
    a, b = (list(Image.open(io.BytesIO(d)).convert('RGB').resize(size).getdata()) for d in (ours, theirs))
    return sum(max(abs(x - y) for x, y in zip(p, q)) > 40 for p, q in zip(a, b)) / len(a)


def verify(media, name, token):
    """True if Instagram's copy is whole, False if damaged, None if it could not be compared."""
    for attempt in range(6):
        if attempt:
            time.sleep(POLL)
        try:
            url = call('GET', f'{VERSION}/{media}', token, fields='media_url').get('media_url')
            with urllib.request.urlopen(url, timeout=60) as r:
                share = damage(Path('stories', name).read_bytes(), r.read())
            print(f'{name}: {share:.0%} differs from our file')
            return share < 0.05
        except Exception as e:  # never let the comparison itself stop publishing
            why = type(e).__name__
    print(f"::warning::{name}: Instagram's copy could not be compared ({why})")
    return None


def pick(queue, items, now):
    """Next due Story. Stories with the same "at" are a series, posted in queue order.
    If one of them keeps failing, the rest of that series is held back."""
    due, held = [], set()
    for s in queue:
        at = datetime.fromisoformat(s['at']).replace(tzinfo=BAKU)
        rec = items.get(s['id'], {})
        if s.get('approved') is not True or at in held or not timedelta(0) <= now - at < MAX_AGE:
            continue
        if rec.get('status') == 'broken':
            held.add(at)
        elif rec.get('status', 'retry') == 'retry':
            if rec.get('tries', 0) >= MAX_TRIES:
                held.add(at)
            else:
                due.append((at, s))
    return min(due, key=lambda x: x[0])[1] if due else None


def ready(box, token):
    """Wait until Instagram has processed an upload."""
    for _ in range(24):
        status = call('GET', f'{VERSION}/{box}', token, fields='status_code')['status_code']
        if status != 'IN_PROGRESS':
            break
        time.sleep(POLL)
    if status != 'FINISHED':
        raise ApiError(f'container status {status}')
    return box


def container(story, token):
    """Upload a Story or a feed carousel to Instagram without publishing it."""
    user = account(token)
    media = f'{VERSION}/{user}/media'
    if 'files' in story:
        slides = []
        for i, name in enumerate(story['files']):
            tags = {'user_tags': json.dumps(story['tags'])} if i == 0 and story.get('tags') else {}
            slides.append(ready(call('POST', media, token, is_carousel_item='true',
                                     image_url=image_url(name), **tags)['id'], token))
        box = call('POST', media, token, media_type='CAROUSEL', children=','.join(slides),
                   caption=story['caption'])['id']
    else:
        box = call('POST', media, token, media_type='STORIES', image_url=image_url(story['file']))['id']
    return user, ready(box, token)


def publish(story, token, state, now):
    items = state.setdefault('items', {})
    rec = items.setdefault(story['id'], {'tries': 0})
    rec.update(status='claimed', tries=rec['tries'] + 1, claimed=now.isoformat(timespec='seconds'))
    save(state, f"Claim {story['id']}")
    try:
        user, box = container(story, token)
    except (ApiError, KeyError) as e:
        rec.update(status='retry', error=str(e))  # nothing was posted, safe to retry
        save(state, f"Retry {story['id']}")
        sys.exit(f"::error::{story['id']}: {e}")
    try:
        media = call('POST', f'{VERSION}/{user}/media_publish', token, creation_id=box)['id']
    except (ApiError, KeyError) as e:
        rec.update(status='unknown', error=str(e))  # may have been posted, never retried
        save(state, f"Unknown {story['id']}")
        sys.exit(f"::error::{story['id']}: {e}")
    rec.pop('error', None)
    rec.update(status='published', media_id=media)
    save(state, f"Published {story['id']}")
    print(f"Published {story['id']}")
    if 'file' in story and verify(media, story['file'], token) is False:
        rec['status'] = 'broken'
        save(state, f"Broken {story['id']}")
        sys.exit(f"::error::{story['id']} was published, but Instagram's copy is damaged.")


def clear_broken(queue, state, token):
    """Delete the last published Story if Instagram's copy is damaged, so it can be posted again."""
    items = state.get('items', {})
    done = [q for q in queue if 'file' in q and items.get(q['id'], {}).get('status') in ('published', 'broken')]
    if not done:
        return
    q = max(done, key=lambda q: items[q['id']]['claimed'])
    rec = items[q['id']]
    if verify(rec['media_id'], q['file'], token) is not False:
        sys.exit(f"::error::{q['id']} is not damaged or could not be compared, nothing deleted.")
    try:
        gone = call('DELETE', f"{VERSION}/{rec['media_id']}", token).get('success') is True
    except ApiError as e:  # the token has no delete permission: Seymur deletes the old one by hand
        gone = False
        print(f'::warning::{e}')
    print(f"::notice::Damaged {q['id']} {'deleted' if gone else 'NOT deleted, delete it in the app'}")
    rec['damaged_media_id'] = rec.pop('media_id')
    rec['status'] = 'retry'
    save(state, f"Replace damaged {q['id']}")


def main():
    mode = sys.argv[1]
    token = os.environ.get('IG_TOKEN', '').strip()
    if not token:
        if mode == 'check':
            sys.exit('::error::IG_TOKEN secret is missing.')
        print('IG_TOKEN secret is not set yet, nothing to do.')
        return
    if mode == 'check':
        # Rehearsal: every waiting Story is uploaded, none is published.
        state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
        queue = json.loads(QUEUE.read_text(encoding='utf-8'))
        files = {q['id']: q['file'] for q in queue if 'file' in q}
        waiting = [q for q in queue
                   if q.get('approved') is True and q['id'] not in state.get('items', {})]
        try:
            user = account(token)
            try:  # what is live on the account right now, information only
                live = call('GET', f'{VERSION}/{user}/stories', token,
                            fields='id,timestamp,permalink,username').get('data', [])
                print(f'::notice::Live now: {len(live)} ' + ' | '.join(
                    f"{m['id']} {m.get('username')} {m.get('timestamp')} {m.get('permalink')}" for m in live))
            except ApiError as e:
                print(f'::notice::Live list unavailable: {e}')
            for name, rec in list(state.get('items', {}).items())[-4:]:
                if rec.get('media_id'):
                    try:
                        m = call('GET', f"{VERSION}/{rec['media_id']}", token,
                                 fields='id,username,timestamp,permalink,media_product_type')
                        print(f'::notice::Posted {name}: {json.dumps(m)}')
                        if name in files and verify(rec['media_id'], files[name], token) is False:
                            print(f"::warning::{name}: Instagram's copy is damaged")
                    except ApiError as e:
                        print(f'::notice::Posted {name}, not found now: {e}')
            for q in waiting[:12]:
                container(q, token)
                print(f"::notice::Ready: {q['id']} at {q['at']}")
        except (ApiError, KeyError) as e:
            sys.exit(f'::error::{e}')
        print(f'::notice::Connected: @{USERNAME}, {len(waiting)} waiting')
        return
    now = datetime.now(timezone.utc)
    state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
    queue = json.loads(QUEUE.read_text(encoding='utf-8'))
    if mode == 'replace':
        clear_broken(queue, state, token)
    story = pick(queue, state.get('items', {}), now)
    if not story:
        print('Nothing due.')
        return
    slot = story['at']
    while story and story['at'] == slot:  # one series per run
        publish(story, token, state, now)
        story = pick(queue, state['items'], now)


if __name__ == '__main__':
    main()
