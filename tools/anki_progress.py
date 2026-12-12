#!/usr/bin/env python3
"""Build a Step 1 Anki progress file that the tracker site can import.

READ-ONLY: this script only reads card data that was already exported from Anki
(for example, pages of card info saved from the AnkiMCP connector). It never
talks to Anki and never changes, suspends or unsuspends anything.

Usage:
    python3 tools/anki_progress.py data.json cards1.json [cards2.json ...] -o step1-anki-progress.json

Each cards file can be a JSON array, a JSON object that holds a list (under
"cards", "results", "items" or "data"), or JSON Lines. Each card record needs:
  - tags:      a list of tags, or one space-separated string
  - suspended: true/false, or queue == -1
  - seen:      whether the card has ever been studied. This comes from type/ctype
               (0 = new) when present, otherwise from queue (0 = new) or an
               is_new / new flag.
Field names are matched loosely (tags/Tags/note_tags, queue/Queue, type/ctype/cardType...).
Run with --inspect to print the fields of the first record without writing anything.
"""
import argparse, json, sys, datetime

def load_records(path):
    txt = open(path, encoding='utf-8').read().strip()
    try:
        obj = json.loads(txt)
    except json.JSONDecodeError:
        return [json.loads(l) for l in txt.splitlines() if l.strip()]
    if isinstance(obj, dict):
        for k in ('cards', 'results', 'items', 'data', 'result'):
            if isinstance(obj.get(k), list):
                return obj[k]
        if isinstance(obj.get('cards'), dict):
            return list(obj['cards'].values())
        return [obj]
    return obj

def pick(rec, *names):
    for n in names:
        for k in (n, n.lower(), n[0].upper() + n[1:]):
            if k in rec:
                return rec[k]
    return None

def card_info(rec):
    tags = pick(rec, 'tags', 'noteTags', 'note_tags')
    if tags is None and isinstance(rec.get('note'), dict):
        tags = rec['note'].get('tags')
    if isinstance(tags, str):
        tags = tags.split()
    tags = tags or []
    queue = pick(rec, 'queue')
    ctype = pick(rec, 'type', 'ctype', 'cardType', 'card_type')
    susp = pick(rec, 'suspended', 'isSuspended', 'is_suspended')
    if susp is None:
        susp = (queue == -1)
    if isinstance(ctype, (int, float)):
        seen = ctype != 0
    else:
        new = pick(rec, 'isNew', 'is_new', 'new')
        if new is not None:
            seen = not bool(new)
        elif isinstance(queue, (int, float)):
            seen = queue not in (0,)   # a suspended card (queue -1) of unknown type counts as seen
        else:
            seen = bool(pick(rec, 'reps', 'reviews'))
    return tags, bool(susp), bool(seen)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('data_json')
    ap.add_argument('cards', nargs='+')
    ap.add_argument('-o', '--out', default='step1-anki-progress.json')
    ap.add_argument('--inspect', action='store_true')
    a = ap.parse_args()

    recs = []
    for p in a.cards:
        recs += load_records(p)
    if a.inspect:
        print(len(recs), 'records; first record fields:', sorted(recs[0].keys()) if recs else None)
        print(json.dumps(recs[0], indent=1)[:1500] if recs else '')
        return

    D = json.load(open(a.data_json, encoding='utf-8'))
    strip = lambda q: (q or '').strip('"').replace('tag:', '', 1)
    videos = {}
    for res in D['res'].values():
        for r in res['rows']:
            if r[1] in ('v', 'e') and r[6]:
                videos[strip(r[6])] = {'total': 0, 'active': 0}
    chapters = {}
    for r in D['fa']['rows']:
        if r[1] == 'v' and r[5]:
            chapters.setdefault('::'.join(strip(r[5]).split('::')[:3]), {'seen': 0, 'total': 0})

    targets = set(videos) | set(chapters)
    for rec in recs:
        tags, susp, seen = card_info(rec)
        hit = set()
        for t in tags:
            parts = t.split('::')
            for i in range(1, len(parts) + 1):
                pre = '::'.join(parts[:i])
                if pre in targets:
                    hit.add(pre)
        for h in hit:   # each card counts once per video / chapter, even if tagged twice
            if h in videos:
                videos[h]['total'] += 1
                if not susp:
                    videos[h]['active'] += 1
            if h in chapters:
                chapters[h]['total'] += 1
                if seen:
                    chapters[h]['seen'] += 1

    out = {
        'format': 'step1-anki-progress', 'version': 1,
        'generated': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        'deck': 'AnKing Step 1 v12', 'cards_read': len(recs),
        'chapters': chapters,
        'videos': {k: v for k, v in videos.items() if v['total']},
    }
    json.dump(out, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    matched = sum(1 for v in videos.values() if v['total'])
    print(f"Read {len(recs)} cards. {matched}/{len(videos)} video tags and "
          f"{sum(1 for c in chapters.values() if c['total'])}/{len(chapters)} First Aid chapters matched. Wrote {a.out}")
    if len(recs) and not matched:
        print('WARNING: no tags matched. Run with --inspect to check the field names.', file=sys.stderr)

if __name__ == '__main__':
    main()
