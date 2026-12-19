#!/usr/bin/env python3
"""content-triage apply-run.py, build 2026-12-19.2. ASD-STE100.

The model gives one JSON file of triage results. This script writes the files:
the Seen Ledger, the Cursors, the Short Read files, the day file, the Markdown
digest (with the Carry-forward and the Tracks), the Settings List entries and
the usage log. The model writes only the outputs. No digest HTML (AB, 2026-11-22).

Usage:
  apply-run.py prep   DATA                     input for the collect scripts (compact JSON)
  apply-run.py apply  DATA results.json [--date YYYY-MM-DD]
  apply-run.py render DATA [--date YYYY-MM-DD] write the digest again from the day file
  apply-run.py usage  DATA                     month forecast from state/usage.jsonl
  apply-run.py tracks DATA                     Tracks: tips not used yet, open settings (for `status`)
  apply-run.py setting DATA C-ID applied MAC | rejected   change the status in settings-list.md
Each file goes to <name>.tmp, then a rename. Python 3.8 or later, no packages.
"""
import json, os, re, sys, glob, datetime as dt

BUILD = '2026-12-19.2'
DEFAULTS = {
    'digest_read_minutes': 10, 'catch_up': 'no', 'proposal_expiry_days': 30,
    'max_carry_lines': 20, 'max_open_points': '', 'first_run_max_items_per_source': 10,
    'first_run_max_inbox_items': 50, 'max_posts_per_x_profile': 20,
    'x_post_read_usd': 0.005, 'x_owned_read_usd': 0.001, 'x_user_read_usd': 0.010,
    'yt_quota_units_per_day': 10000, 'track_tip_batch': 5,
}
# Tracks (ADR 0012): what an item is about, beside its bucket. Keep them narrow.
TRACKS = {'learning': 'Learn better with Claude', 'efficiency': 'Claude performance and tokens'}
SETTINGS_FILE = 'settings-list.md'

def die(m):
    sys.stderr.write('apply-run: ' + m + '\n'); sys.exit(1)

def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'w', encoding='utf-8') as f: f.write(s)
    os.replace(p + '.tmp', p)

def read(p, default=None):
    if not os.path.exists(p): return default
    with open(p, encoding='utf-8') as f: return f.read()

def config(D):
    c = dict(DEFAULTS)
    for line in (read(f'{D}/config.md', '') or '').splitlines():
        m = re.match(r'^\s*-\s*([a-z_]+)\s*=\s*(.*?)\s*$', line)
        if m: c[m.group(1)] = m.group(2)
    for k, v in DEFAULTS.items():
        if isinstance(v, (int, float)):
            try: c[k] = type(v)(c[k])
            except (TypeError, ValueError): c[k] = v
    return c

def ledger(D):
    return [json.loads(l) for l in (read(f'{D}/state/seen.jsonl', '') or '').splitlines() if l.strip()]

def save_ledger(D, L):
    write(f'{D}/state/seen.jsonl', ''.join(json.dumps(o, ensure_ascii=False) + '\n' for o in L))

def sources(D):
    rows = []
    for line in (read(f'{D}/sources.md', '') or '').splitlines():
        cells = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(cells) >= 5 and cells[1] in ('youtube', 'x') and cells[4] == 'yes':
            rows.append({'name': cells[0], 'platform': cells[1], 'link': cells[2]})
    return rows

def idate(pid):
    m = re.match(r'^[LSRD]-(\d{4})(\d\d)(\d\d)-\d+$', pid or '')
    return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None

def add_note(o, text):
    o['note'] = (o.get('note') + ' | ' if o.get('note') else '') + text

def prep(D):
    c, L = config(D), ledger(D)
    cur = json.loads(read(f'{D}/state/cursors.json', '{}') or '{}')
    lists, ycur, profiles = {}, {}, []
    for s in sources(D):
        k = f"{s['platform']}:{s['link']}"
        if s['platform'] == 'youtube':
            lists[s['name']] = s['link'].rstrip('/') + '/videos'
            ycur[s['name']] = (cur.get(k) or {}).get('cursor')
        else:
            profiles.append({'h': s['link'].rstrip('/').split('/')[-1], 'cursor': (cur.get(k) or {}).get('cursor')})
    lists['watch-later'] = 'https://www.youtube.com/playlist?list=WL'
    recent = (dt.date.today() - dt.timedelta(days=60)).isoformat()
    bm_seen = [o['id'][2:] for o in L if o['id'].startswith('x:') and o.get('from') == 'inbox']
    print(json.dumps({
        'yt': {'lists': lists, 'cursors': ycur, 'seen': sorted(o['id'][3:] for o in L if o['id'].startswith('yt:') and (o.get('from') == 'inbox' or o.get('first_seen', '') >= recent)),
               'firstMax': c['first_run_max_items_per_source']},
        'x': {'profiles': profiles, 'maxPosts': c['max_posts_per_x_profile'],
              'bookmarks': {'seen': sorted(bm_seen)[-400:],
                            'max': 0 if 'inbox:x-bookmarks' in cur else c['first_run_max_inbox_items']}},
    }, separators=(',', ':')))

DOT = ' · '
DAY_KEYS = ['learn', 'skill', 'mindset', 'revisit']
LINE_KEYS = ['weak_Learn', 'weak_Skill', 'weak_Mindset', 'jobhunt', 'more', 'skip', 'problems', 'action']

def new_day(date):
    d = {'date': date, 'runs': 0, 'items': [], 'sources_read': 0, 'sources_active': 0,
         'top_pick': None, 'usage': [], 'decide': [], 'settings': []}
    for k in DAY_KEYS + LINE_KEYS: d[k] = []
    return d

def api_estimate(u, c):
    """The cost of the run with the official APIs (AB, 2026-11-22). Prices are in config.md."""
    g = lambda k: int(u.get(k) or 0)
    yt_units = g('yt_channel_lists') + -(-g('yt_new_videos') // 50)
    x_post = g('x_profile_posts') + g('x_thread_posts') + g('x_post_pages')
    usd = x_post * c['x_post_read_usd'] + g('x_bookmark_posts') * c['x_owned_read_usd'] + g('x_user_lookups') * c['x_user_read_usd']
    return {'yt_units': yt_units, 'yt_no_api': g('yt_watch_later_lists') + g('transcripts'),
            'x_post_reads': x_post, 'x_owned_reads': g('x_bookmark_posts'), 'x_user_reads': g('x_user_lookups'),
            'usd': round(usd, 4)}

def apply(D, res, date):
    c, L = config(D), ledger(D)
    byk = {o['id']: o for o in L}
    used = {o.get(f) for o in L for f in ('proposal', 'paired', 'read') if o.get(f)}
    kind = res.get('kind', 'run')
    today = dt.date.fromisoformat(date)
    log = []
    if kind == 'run':  # run.md Step 2: expire old proposals
        for o in L:
            for f, s in (('proposal', 'status'), ('paired', 'paired_status')):
                d = idate(o.get(f))
                if d and o.get(s) == 'open' and (today - d).days > c['proposal_expiry_days']:
                    o[s] = 'expired'; log.append('expired ' + o[f])
    need = {'id', 'url', 'title', 'source', 'platform', 'from', 'bucket', 'fit', 'status'}
    for o in res.get('items', []):
        miss = need - set(o)
        if miss: die(f"item {o.get('id')}: missing {sorted(miss)}")
        if not re.match(r'^(yt|x):[\w-]+$', o['id']): die(f"bad key {o['id']}: only X and YouTube keys")
        if o['id'] in byk: die(f"{o['id']} is already in the Seen Ledger")
        if o.get('track') not in (None, *TRACKS): die(f"item {o['id']}: bad track {o.get('track')!r}")
        for f in ('proposal', 'paired', 'read'):
            if o.get(f) and o[f] in used: die(f'{o[f]} is used already')
            if o.get(f): used.add(o[f])
        for k, v in (('first_seen', date), ('flags', []), ('note', ''), ('proposal', None), ('read', None), ('goal', None)):
            o.setdefault(k, v)
        L.append(o); byk[o['id']] = o
    allowed = {'status', 'proposal', 'paired', 'paired_status', 'read', 'flags', 'refs', 'track'}
    for u in res.get('updates', []):
        o = byk.get(u.get('id')) or die(f"update: {u.get('id')} is not in the Seen Ledger")
        bad = set(u.get('set', {})) - allowed
        if bad: die(f"update {o['id']}: cannot change {sorted(bad)}")
        if u.get('set', {}).get('track', None) not in (None, *TRACKS): die(f"update {o['id']}: bad track")
        for f in ('proposal', 'paired', 'read'):
            v = u.get('set', {}).get(f)
            if v and v != o.get(f) and v in used: die(f'{v} is used already')
            if v: used.add(v)
        o.update(u.get('set', {}))
        if u.get('note'): add_note(o, u['note'])
    for r in res.get('reads', []):
        if os.path.exists(f"{D}/reads/{r['file']}"): die(f"reads/{r['file']} exists")
    sl = read(f'{D}/{SETTINGS_FILE}', '') or ''
    for s in res.get('settings', []):  # setting test (triage.md section 7): a C- entry, not an S- Proposal
        if not re.match(r'^C-\d{8}-\d+$', s.get('id', '')): die(f"bad setting id {s.get('id')}")
        if re.search(r'^## ' + re.escape(s['id']) + r'\b', sl, flags=re.M): die(f"{s['id']} is in {SETTINGS_FILE} already")
        if not s.get('text', '').startswith('## ' + s['id'] + ':'): die(f"{s['id']}: text must start with '## {s['id']}: <title>'")
    save_ledger(D, L)
    if res.get('settings'):
        add = ''.join(s['text'].rstrip('\n') + '\n\n' for s in res['settings'])
        if not sl: sl = '# Settings List\n\n'
        m = re.search(r'^## Candidates', sl, flags=re.M)
        sl = sl[:m.start()] + add + sl[m.start():] if m else sl.rstrip('\n') + '\n\n' + add
        write(f'{D}/{SETTINGS_FILE}', sl.rstrip('\n') + '\n')
    for r in res.get('reads', []):
        write(f"{D}/reads/{r['file']}", r['text'].rstrip('\n') + '\n')
    for rv in res.get('revisit_files', []):
        p = f'{D}/reads/{rv}'; t = read(p) or die(f'{p} not found')
        t = re.sub(r'^revisit_count:\s*(\d+)', lambda m: f'revisit_count: {int(m.group(1)) + 1}', t, flags=re.M)
        write(p, re.sub(r'^last_revisit:.*$', f'last_revisit: {date}', t, flags=re.M))
    if kind == 'run':
        cp = f'{D}/state/cursors.json'; cur = json.loads(read(cp, '{}') or '{}')
        for k, v in res.get('cursors', {}).items():
            e = cur.setdefault(k, {'cursor': None, 'last_ok': None, 'fails': 0})
            if v.get('ok'):
                if v.get('cursor'): e['cursor'] = v['cursor']
                e['last_ok'] = date; e['fails'] = 0
            else:
                e['fails'] = int(e.get('fails', 0)) + 1
        cur['_last_run'] = date
        if res.get('revisit_files'): cur['_last_revisit'] = date
        cur['_run_items'] = (cur.get('_run_items', []) + [len(res.get('items', []))])[-2:]
        write(cp, json.dumps(cur, indent=2, ensure_ascii=False) + '\n')
    apply_day(D, c, L, res, date, kind, log)

def apply_day(D, c, L, res, date, kind, log):
    dp = f'{D}/state/days/{date}.json'
    day = json.loads(read(dp) or 'null') or new_day(date)
    if kind == 'run':
        day['runs'] += 1
        day['sources_read'] = max(day['sources_read'], int(res.get('sources_read', 0)))
        day['sources_active'] = int(res.get('sources_active', day['sources_active']))
    day['items'] += [o['id'] for o in res.get('items', [])]
    for k in DAY_KEYS: day[k] += res.get('outputs', {}).get(k, [])
    lines = res.get('lines', {})
    for b in ('Learn', 'Skill', 'Mindset'): day['weak_' + b] += lines.get('weak', {}).get(b, [])
    for k in ('jobhunt', 'more', 'skip'): day[k] += lines.get(k, [])
    day['problems'] += res.get('problems', []); day['action'] += res.get('action', [])
    day.setdefault('settings', []).extend(DOT.join([s['id'], s.get('title') or s['text'].split(':', 1)[1].strip().splitlines()[0]])
                                          for s in res.get('settings', []))
    for t in res.get('decide', []):
        day['decide'].append(f"D-{date.replace('-', '')}-{len(day['decide']) + 1}: {t}")
    if res.get('top_pick'): day['top_pick'] = res['top_pick']
    if res.get('usage'):
        u = dict(res['usage']); u['kind'] = kind; u['api'] = api_estimate(u, c); day['usage'].append(u)
        up = f'{D}/state/usage.jsonl'
        write(up, (read(up, '') or '') + json.dumps({'date': date, 'kind': kind, 'browser_scripts': u.get('browser_scripts'),
                                                       'tokens': u.get('tokens'), **u['api']}) + '\n')
    mop = str(c.get('max_open_points') or '').strip()
    if kind == 'run' and mop.isdigit():  # run.md Step 7.5: Run Block when too many points are open
        pts = len(open_proposals(L)) + len(open_decide(D, date)) + len(day['decide'])
        q = read(f'{D}/queue.md', '') or ''
        if pts > int(mop) and 'RUN BLOCK' not in q:
            write(f'{D}/queue.md', f'## RUN BLOCK\nSet by the run of {date}: {pts} open points (max_open_points = {mop}). '
                  'Next step: a final digest. Remove this section to run again.\n\n' + q)
            day['action'].append(f'{pts} open points: the run set a RUN BLOCK in queue.md. Next step: a final digest.')
            log.append('RUN BLOCK set')
    write(dp, json.dumps(day, indent=1, ensure_ascii=False) + '\n')
    render(D, date)
    print(f"applied {kind}: {len(res.get('items', []))} new items, {len(res.get('updates', []))} updates; "
          f"digest digests/{date}.md" + ('; ' + '; '.join(log) if log else ''))

def open_proposals(L):
    out = []
    for o in L:
        for f, s in (('proposal', 'status'), ('paired', 'paired_status')):
            if o.get(f) and o.get(s) == 'open':
                other = (o.get('paired') if f == 'proposal' else o.get('proposal')) if o.get('paired') else None
                out.append({'id': o[f], 'o': o, 'date': idate(o[f]), 'other': other})
    return sorted(out, key=lambda x: (x['date'] or dt.date.min, x['id']))

def open_decide(D, date):
    answers = (read(f'{D}/queue.md', '') or '') + (read(f'{D}/digests/final-digest.md', '') or '')
    out = []
    for p in sorted(glob.glob(f'{D}/state/days/*.json')):
        d = os.path.basename(p)[:-5]
        if d >= date: continue
        for t in json.loads(read(p)).get('decide', []):
            if t.split(':', 1)[0] not in answers: out.append((d, t))
    return out

def find_block(D, pid):
    for p in sorted(glob.glob(f'{D}/digests/????-??-??.md')):
        m = re.search(r'^### ' + re.escape(pid) + r'\b.*?(?=^### |^## |^\*\*Weak Fit|\Z)', read(p) or '', flags=re.M | re.S)
        if m: return os.path.basename(p)[:-3], m.group(0).rstrip()
    return None, None

def forecast(D):
    days = {}
    for l in (read(f'{D}/state/usage.jsonl', '') or '').splitlines():
        if not l.strip(): continue
        u = json.loads(l); d = days.setdefault(u['date'], {'x': 0, 'usd': 0.0, 'yt': 0})
        d['x'] += u['x_post_reads'] + u['x_owned_reads'] + u['x_user_reads']; d['usd'] += u['usd']; d['yt'] += u['yt_units']
    last = sorted(days)[-30:]; n = len(last) or 1
    return {'days': len(last), 'x_reads': round(sum(days[d]['x'] for d in last) / n * 30),
            'usd': round(sum(days[d]['usd'] for d in last) / n * 30, 2), 'yt_units': round(sum(days[d]['yt'] for d in last) / n * 30)}

def render(D, date):
    c, L = config(D), ledger(D)
    day = json.loads(read(f'{D}/state/days/{date}.json') or 'null') or new_day(date)
    byk = {o['id']: o for o in L}
    today = dt.date.fromisoformat(date)
    catch = str(c['catch_up']).lower() == 'yes'
    cnt = {b: 0 for b in ('Learn', 'Skill', 'Mindset', 'Jobhunt', 'Skip')}
    for k in day['items']:
        b = (byk.get(k) or {}).get('bucket')
        if b in cnt: cnt[b] += 1
    us = day.get('usage', [])
    tok = sum(int(u.get('tokens') or 0) for u in us)
    scripts = sum(int(u.get('browser_scripts') or 0) for u in us)
    head = DOT.join([f"{len(day['items'])} new items"] + [f'{b} {n}' for b, n in cnt.items()]
                    + [f"from {day['sources_read']}/{day['sources_active']} sources", f"{day['runs']} runs today",
                       f'{scripts} browser scripts'] + ([f'tokens {tok}'] if tok else []))
    S = [f'# Digest {date}', '', head + ('; Catch-up Mode' if catch else ''), '']
    def sec(title, body):
        if body: S.extend([f'## {title}', *body, ''])
    def age(d): return (today - d).days if d else '?'
    sec('Action needed', [f'- {a}' for a in day['action']])
    tp = day.get('top_pick')
    if tp: sec('Top pick', [DOT.join([tp['title'], tp['link'], tp['bucket'], 'fits: ' + tp.get('goal', '')]), tp.get('why', '')])
    sec('Tracks', tracks_body(c, L, day, byk))
    ops = open_proposals(L)
    sec('Open proposals', ['- ' + DOT.join([p['id'], p['o']['title'], p['o']['url'], f"{age(p['date'])} days"]
                                           + ([f"paired with {p['other']}"] if p['other'] else [])) for p in ops]
        + (['', 'Reply in a chat: `approve <ID>`, `reject <ID> [reason]`.'] if ops else []))
    carry = []  # Carry-forward: one digest a day holds all open points (AB, 2026-11-22)
    old = [p for p in ops if p['date'] and p['date'] < today]
    if old:
        carry.append('**Proposals**')
        for p in old:
            d, blk = find_block(D, p['id'])
            carry.append(f"{blk}\n_(from digest {d}, {age(p['date'])} days)_\n" if blk else
                         '- ' + DOT.join([p['id'], p['o']['title'], p['o']['url'], f"{age(p['date'])} days (full text not found)"]))
    dec = open_decide(D, date)
    if dec:
        carry += ['**Decisions for you**'] + ['- Decide ' + DOT.join([t, f'from digest {d}', f'{age(dt.date.fromisoformat(d))} days']) for d, t in dec]
    mj = sorted([o for o in L if o.get('status') in ('more', 'jobhunt') and o.get('first_seen', date) < date
                 and 'promote queued' not in (o.get('note') or '')], key=lambda o: (o.get('first_seen'), o['id']))
    if mj:
        ml = ['- ' + DOT.join(['More' if o['status'] == 'more' else 'Jobhunt', o['title'], o['url'],
                               f"{age(dt.date.fromisoformat(o['first_seen']))} days", f"`promote {o['id']}`"]) for o in mj]
        k = c['max_carry_lines']
        carry += ['', '**More and Jobhunt, not decided**'] + ml[:k]
        if len(ml) > k: carry += [f'<details><summary>And {len(ml) - k} more</summary>', '', *ml[k:], '', '</details>']
    sec('Still open from earlier digests', carry)
    render_body(D, c, day, S, sec, catch)
    if us:
        a = {k: sum(u['api'][k] for u in us) for k in us[0]['api']}
        f = forecast(D); X = ' × '
        sec('Usage', [
            f"- This day: {scripts} browser scripts, {sum(int(u.get('pages') or 0) for u in us)} pages, "
            + (f'{tok} tokens.' if tok else 'tokens not measured.'),
            f"- With the APIs: YouTube Data API {a['yt_units']} units (free; quota {c['yt_quota_units_per_day']} a day). "
            f"{a['yt_no_api']} reads have no API (Watch later; transcripts of other people's videos).",
            f"- With the APIs: X {a['x_post_reads']} post reads{X}${c['x_post_read_usd']} + {a['x_owned_reads']} bookmark reads{X}"
            f"${c['x_owned_read_usd']} + {a['x_user_reads']} user reads{X}${c['x_user_read_usd']} = ${a['usd']:.2f}.",
            f"- Month forecast ({f['days']} days with runs{X}30): X {f['x_reads']} reads, ${f['usd']:.2f}; YouTube {f['yt_units']} units.",
        ])
    S.extend(['## Problems', *((list(day['problems']) + [f'- Decide {t}' for t in day['decide']]) or ['None.']), ''])
    write(f'{D}/digests/{date}.md', '\n'.join(S).rstrip() + '\n')

def tips(L, track):
    """A Weak Fit item with a Track is a tip. A tip is out of the count when its note has
    'tip used in S-' or 'tip left out: <reason>'. The status stays 'weak', so promote still works."""
    return [o for o in L if o.get('track') == track and o.get('status') == 'weak'
            and not any(m in (o.get('note') or '') for m in ('tip used in ', 'tip left out: '))]

def tracks_body(c, L, day, byk):
    out = []
    for k, title in TRACKS.items():
        new = [byk[i] for i in day['items'] if (byk.get(i) or {}).get('track') == k]
        n = len(tips(L, k))
        if not new and not n: continue
        out.append(f'**{title}** (`{k}`)')
        out += ['- ' + DOT.join([o.get('proposal') or o.get('read') or o['id'], o['title'], o['url'], o.get('bucket') or 'backlog'])
                for o in new]
        out.append(f"- Tips: {n} of {c['track_tip_batch']} (not used yet)")
    if day.get('settings'):
        out += ['**New settings** (Settings List)'] + ['- ' + s for s in day['settings']]
    return out

def open_settings(D):
    sl = read(f'{D}/{SETTINGS_FILE}', '') or ''
    out = []
    for m in re.finditer(r'^## (C-\d{8}-\d+): (.*)$', sl, flags=re.M):
        st = re.search(r'^- \*\*Status:\*\*\s*(\w+)', sl[m.end():].split('\n## ', 1)[0], flags=re.M)
        if st and st.group(1) == 'proposed': out.append(m.group(1) + DOT + m.group(2))
    return out

def setting(D, cid, status, mac):
    p = f'{D}/{SETTINGS_FILE}'; sl = read(p) or die(f'{SETTINGS_FILE} not found')
    m = re.search(r'^## ' + re.escape(cid) + r':.*$', sl, flags=re.M) or die(f'{cid} not in {SETTINGS_FILE}')
    end = sl.find('\n## ', m.end()); end = len(sl) if end < 0 else end
    block = sl[m.end():end]
    today = dt.date.today().isoformat()
    new = f'applied on {mac}, {today} (AB said so)' if status == 'applied' else f'rejected, {today} (AB said so)'
    if not re.search(r'^- \*\*Status:\*\*', block, flags=re.M): die(f'{cid} has no Status line')
    block = re.sub(r'^- \*\*Status:\*\*.*$', f'- **Status:** {new}', block, count=1, flags=re.M)
    write(p, sl[:m.end()] + block + sl[end:]); print(f'{cid}: {new}')

def render_body(D, c, day, S, sec, catch):
    start = len(S)
    def body(fold):
        for name, k in (('Learn', 'learn'), ('Skill bucket', 'skill'), ('Mindset', 'mindset')):
            w = day['weak_' + {'learn': 'Learn', 'skill': 'Skill', 'mindset': 'Mindset'}[k]]
            b = [o.rstrip() + '\n' for o in day[k]]
            if w: b += ([f'**Weak Fit:** {len(w)}', '<details><summary>Show</summary>', '', *w, '', '</details>'] if fold else ['**Weak Fit:**', *w])
            sec(name, b)
        sec('Jobhunt', day['jobhunt']); sec('Revisit', day['revisit']); sec('More (not expanded)', day['more'])
        if day['skip']:
            S.extend([f"## Skip ({len(day['skip'])})", '<details><summary>Show the skipped items</summary>', '', *day['skip'], '', '</details>', ''])
    body(False)
    vis = re.sub(r'<details>.*?</details>', '', '\n'.join(S), flags=re.S)
    if not catch and len(re.sub(r'https?://\S+', '', vis).split()) > 230 * c['digest_read_minutes']:
        del S[start:]; body(True)  # run.md Step 7.6: fold the Weak Fit lines

def main():
    a = sys.argv[1:]
    if len(a) < 2: die(__doc__)
    cmd, D = a[0], a[1].rstrip('/')
    date = a[a.index('--date') + 1] if '--date' in a else dt.date.today().isoformat()
    if not os.path.exists(f'{D}/config.md'): die(f'{D} is not the Data Folder (no config.md)')
    if cmd == 'prep': prep(D)
    elif cmd == 'apply': apply(D, json.loads(read(a[2])), date)
    elif cmd == 'render': render(D, date)
    elif cmd == 'usage': print(json.dumps(forecast(D)))
    elif cmd == 'tracks':
        c, L = config(D), ledger(D)
        print(json.dumps({'tips': {k: len(tips(L, k)) for k in TRACKS}, 'batch': c['track_tip_batch'],
                          'open_settings': open_settings(D)}, ensure_ascii=False))
    elif cmd == 'setting':
        if len(a) < 4 or a[3] not in ('applied', 'rejected') or (a[3] == 'applied' and len(a) < 5): die(__doc__)
        setting(D, a[2], a[3], a[4] if a[3] == 'applied' else '')
    else: die(__doc__)

if __name__ == '__main__':
    main()
