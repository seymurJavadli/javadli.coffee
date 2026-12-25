"""Publish due, approved Instagram Stories. Usage: publish.py publish|check

Queue: stories/queue.json on main -> [{"id","at","file","approved"}]
       "at" is Baku time, e.g. "2026-12-28T10:00". "file" is a JPEG in stories/.
State: state.json on the stories-state branch (checked out in .state).

A Story is marked "claimed" and pushed before it is published, so a crash can
lose a Story but never post it twice.

The Instagram token lasts 60 days. It is refreshed weekly and the new one is
kept on the state branch, encrypted with the original IG_TOKEN secret.
"""
import json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

API = os.environ.get('IG_API', 'https://graph.instagram.com')
VERSION = 'v25.0'
BASES = os.environ.get('IMAGE_BASES', 'https://javadli.coffee/stories '
        'https://raw.githubusercontent.com/seymurJavadli/javadli.coffee/main/stories').split()
BAKU = ZoneInfo('Asia/Baku')
MAX_AGE = timedelta(hours=20)
MAX_TRIES = 5
POLL = float(os.environ.get('POLL_SECONDS', '5'))
QUEUE = Path('stories/queue.json')
STATE_DIR = Path('.state')
STATE = STATE_DIR / 'state.json'
TOKEN_FILE = STATE_DIR / 'token.enc'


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


def openssl(args, data, secret):
    r = subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-iter', '600000', '-a', '-A',
                        '-pass', 'env:K', *args], input=data, capture_output=True,
                       env={**os.environ, 'K': secret})
    return r.stdout if r.returncode == 0 else None


def load_token(secret, state):
    """The refreshed token if it belongs to the current secret, else the secret."""
    if TOKEN_FILE.exists():
        raw = openssl(['-d'], TOKEN_FILE.read_bytes(), secret)
        if raw and raw.startswith(b'tok:'):
            token = raw[4:].decode()
            print(f'::add-mask::{token}')
            return token
        state.pop('token_refreshed', None)  # the secret was replaced
    return secret


def refresh(secret, token, state, now):
    last = state.get('token_refreshed')
    if last and now - datetime.fromisoformat(last) < timedelta(days=7):
        return token
    try:
        new = call('GET', 'refresh_access_token', token,
                   grant_type='ig_refresh_token', access_token=token)['access_token']
    except (ApiError, KeyError) as e:
        # Normal for a token younger than 24 hours. Tried again on the next run.
        print(f'::warning::Token not refreshed: {e}')
        return token
    print(f'::add-mask::{new}')
    enc = openssl(['-salt'], b'tok:' + new.encode(), secret)
    if enc:
        TOKEN_FILE.write_bytes(enc)
        state['token_refreshed'] = now.isoformat(timespec='seconds')
        save(state, 'Refresh token')
    return new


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


def pick(queue, items, now):
    due = []
    for s in queue:
        at = datetime.fromisoformat(s['at']).replace(tzinfo=BAKU)
        rec = items.get(s['id'], {})
        if s.get('approved') is not True or not timedelta(0) <= now - at < MAX_AGE:
            continue
        if rec.get('status', 'retry') == 'retry' and rec.get('tries', 0) < MAX_TRIES:
            due.append((at, s))
    return min(due, key=lambda x: x[0])[1] if due else None


def publish(story, token, state, now):
    items = state.setdefault('items', {})
    rec = items.setdefault(story['id'], {'tries': 0})
    rec.update(status='claimed', tries=rec['tries'] + 1, claimed=now.isoformat(timespec='seconds'))
    save(state, f"Claim {story['id']}")
    try:
        user = call('GET', f'{VERSION}/me', token, fields='user_id')['user_id']
        box = call('POST', f'{VERSION}/{user}/media', token,
                   media_type='STORIES', image_url=image_url(story['file']))['id']
        for _ in range(24):
            status = call('GET', f'{VERSION}/{box}', token, fields='status_code')['status_code']
            if status != 'IN_PROGRESS':
                break
            time.sleep(POLL)
        if status != 'FINISHED':
            raise ApiError(f'container status {status}')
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


def main():
    mode = sys.argv[1]
    secret = os.environ.get('IG_TOKEN', '').strip()
    if not secret:
        if mode == 'check':
            sys.exit('::error::IG_TOKEN secret is missing.')
        print('IG_TOKEN secret is not set yet, nothing to do.')
        return
    now = datetime.now(timezone.utc)
    state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
    token = load_token(secret, state)
    if mode == 'check':
        try:
            me = call('GET', f'{VERSION}/me', token, fields='username,account_type')
        except ApiError as e:
            sys.exit(f'::error::{e}')
        print(f"::notice::Connected: @{me.get('username')} ({me.get('account_type')})")
        return
    token = refresh(secret, token, state, now)
    story = pick(json.loads(QUEUE.read_text(encoding='utf-8')), state.get('items', {}), now)
    if story:
        publish(story, token, state, now)
    else:
        print('Nothing due.')


if __name__ == '__main__':
    main()
