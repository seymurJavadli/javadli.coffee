"""Measure recent posts of the coffee pages in trends/accounts.json. Usage: trends.py save|check

Uses Instagram's own Business Discovery API: public numbers of business and
creator accounts, read only. It never opens a feed, likes, follows or writes.

A post's "x" is its likes divided by the usual (median) likes of the same page,
so a small page with a hit is not buried under the big ones.

"check" prints which pages can be read. "save" also writes trends.json to .trends.
"""
import json, os, statistics, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from publish import VERSION, ApiError, account, call

ACCOUNTS = Path('trends/accounts.json')
OUT = Path('.trends/trends.json')
WINDOW = timedelta(days=7)
MEDIA = ('caption,like_count,comments_count,view_count,media_type,media_product_type,'
         'permalink,timestamp')


def read(user, name, token):
    fields = f'business_discovery.username({name}){{followers_count,media.limit(25){{{MEDIA}}}}}'
    return call('GET', f'{VERSION}/{user}', token, fields=fields)['business_discovery']


def posts(name, page, now):
    media = page.get('media', {}).get('data', [])
    likes = [m['like_count'] for m in media if m.get('like_count')]
    usual = statistics.median(likes) if len(likes) >= 5 else None
    for m in media:
        when = datetime.strptime(m['timestamp'], '%Y-%m-%dT%H:%M:%S%z')
        if now - when > WINDOW:
            continue
        like = m.get('like_count')
        yield {
            'page': name, 'followers': page.get('followers_count'), 'url': m.get('permalink'),
            'date': when.isoformat(), 'type': m.get('media_product_type'), 'format': m.get('media_type'),
            'likes': like, 'comments': m.get('comments_count'), 'views': m.get('view_count'),
            'x': round(like / usual, 2) if like and usual else None,
            'about': ' '.join((m.get('caption') or '').split())[:140],
        }


def main():
    save = sys.argv[1] == 'save'
    token = os.environ.get('IG_TOKEN', '').strip()
    if not token:
        sys.exit('::error::IG_TOKEN secret is missing.')
    now = datetime.now(timezone.utc)
    user, found, failed, read_ok = account(token), [], [], 0
    for name in json.loads(ACCOUNTS.read_text(encoding='utf-8')):
        try:
            page = read(user, name, token)
        except (ApiError, KeyError) as e:
            failed.append(name)
            print(f'no  {name}: {e}')
            continue
        read_ok += 1
        fresh = list(posts(name, page, now))
        found += fresh
        print(f'ok  {name}: {page.get("followers_count")} followers, {len(fresh)} posts this week')
        time.sleep(1)
    print(f'::notice::{read_ok} pages read, {len(failed)} not readable, {len(found)} posts in the last 7 days')
    if not read_ok:
        sys.exit('::error::No page could be read.')
    if save:
        found.sort(key=lambda p: (p['x'] or 0), reverse=True)
        OUT.write_text(json.dumps({'measured': now.isoformat(), 'days': WINDOW.days, 'pages_read': read_ok,
                                   'not_readable': failed, 'posts': found}, ensure_ascii=False, indent=1) + '\n',
                       encoding='utf-8')


if __name__ == '__main__':
    main()
