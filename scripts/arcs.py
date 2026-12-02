#!/usr/bin/env python3
"""Narrative arcs for a three-chapter line scroll.

These are story skeletons, not visual styles. Ads arcs that end on a call to
action are intentionally absent: the scroll stays a line that arrives somewhere.
Usage:
  python3 scripts/arcs.py --suggest 'a city across the years'
"""
from __future__ import annotations
import argparse, copy, json, re

ARCS = [
    {
        'id': 'three_act', 'order': 0, 'name': 'Three acts',
        'line': 'The same line completes one change, and the ending returns to the opening object or feeling',
        'fits': [],
        'roles': ['Cause', 'Turn', 'Echo'],
        'emphasis': ['sage', 'orange', 'ink'],
        'motions': ['draw', 'pop', 'still'],
    },
    {
        'id': 'timeline', 'order': 1, 'name': 'Timeline',
        'line': 'The same line is time moving forward. It does not jump backward',
        'fits': ['history', 'change', 'origin', 'years', 'lifetime', 'past', 'future', 'growth'],
        'roles': ['Start', 'Along the way', 'Now'],
        'emphasis': ['ink', 'sage', 'orange'],
        'motions': ['draw', 'sway', 'still'],
    },
    {
        'id': 'man_in_hole', 'order': 2, 'name': 'Fall and climb',
        'line': 'The line sinks first, then rises higher than where it started',
        'fits': ['failure', 'loss', 'lost', 'stuck', 'return', 'heal', 'fall'],
        'roles': ['Steady', 'The fall', 'Climbing out'],
        'emphasis': ['sage', 'ink', 'orange'],
        'motions': ['sway', 'draw', 'pop'],
    },
    {
        'id': 'myth_buster', 'order': 3, 'name': 'Myth',
        'line': 'The line passes through something that looks true, then turns toward the real cause',
        'fits': ['myth', 'actually', 'truth', 'rumor', 'mistake'],
        'roles': ['People think', 'Not so', 'Therefore'],
        'emphasis': ['rose', 'ink', 'orange'],
        'motions': ['still', 'draw', 'pop'],
    },
    {
        'id': 'how_it_works', 'order': 4, 'name': 'How it happens',
        'line': 'The line passes through the steps in real order. It does not give the ending first',
        'fits': ['how', 'why', 'steps', 'method', 'make'],
        'roles': ['First sight', 'The middle step', 'So this is why'],
        'emphasis': ['orange', 'sage', 'ink'],
        'motions': ['pop', 'draw', 'still'],
    },
    {
        'id': 'story_spine', 'order': 5, 'name': 'Story spine',
        'line': 'The line leaves a repeated day once, then returns to a day that has changed',
        'fits': ['every day', 'until', 'once', 'suddenly', 'after that'],
        'roles': ['Every day', 'Until one day', 'After that'],
        'emphasis': ['sage', 'orange', 'rose'],
        'motions': ['sway', 'pop', 'still'],
    },
]


def resolve_arc(token):
    key = str(token).strip().lower()
    for item in ARCS:
        if key == item['id'] or key == item['name'].lower():
            return copy.deepcopy(item)
    names = ', '.join(f"{item['name']}({item['id']})" for item in ARCS)
    raise ValueError(f'Unknown arc: {token}. Choose one of: {names}')


def motions_for(spec, motion='calm'):
    """Last beat stays still. Adjacent beats do not share a family."""
    seq = list(spec['motions'])
    if motion == 'punchy' and seq and seq[0] == 'draw':
        seq[0] = 'pop'
    if motion == 'calm' and seq and seq[0] == 'pop':
        seq[0] = 'draw'
    if seq:
        seq[-1] = 'still'
    families = ['draw', 'pop', 'sway']
    for index in range(1, max(0, len(seq) - 1)):
        if seq[index] == seq[index - 1]:
            seq[index] = next(name for name in families if name != seq[index - 1])
    if len(seq) >= 2 and seq[-1] == seq[-2]:
        blocked = {seq[-1]}
        if len(seq) >= 3:
            blocked.add(seq[-3])
        seq[-2] = next(name for name in families if name not in blocked)
    return seq


def term_in(term, text):
    return re.search(r'\b' + re.escape(term) + r'\b', text, re.IGNORECASE) is not None


def _score(text, spec):
    hits = [term for term in spec['fits'] if term_in(term, text)]
    return sum(len(term) for term in hits), hits


def suggest_arc(topic, motion='calm'):
    text = topic.strip()
    if not text:
        raise ValueError('Theme cannot be empty')
    ranked = []
    for spec in ARCS:
        score, hits = _score(text, spec)
        ranked.append((score, spec['order'], spec, hits))
    ranked.sort(key=lambda row: (-row[0], row[1]))
    if ranked[0][0] == 0:
        best = resolve_arc('three_act')
        because = 'The theme has no tighter skeleton, so use three acts'
    else:
        best = copy.deepcopy(ranked[0][2])
        because = 'The theme contains "' + '", "'.join(ranked[0][3][:3]) + '"'
    alternate = next(spec for spec in ARCS if spec['id'] != best['id'])
    arc = {
        'id': best['id'],
        'name': best['name'],
        'line': best['line'],
        'roles': list(best['roles']),
        'emphasis': list(best['emphasis']),
        'motions': motions_for(best, motion),
        'because': because,
    }
    return {
        'topic': text,
        'arc': arc,
        'alternate': {'id': alternate['id'], 'name': alternate['name'], 'line': alternate['line']},
    }


def main():
    parser = argparse.ArgumentParser(description='Suggest a narrative arc for a scroll')
    parser.add_argument('--suggest', metavar='THEME')
    parser.add_argument('--motion', choices=['calm', 'punchy'], default='calm', help='Motion amount from the chosen palette')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    if args.suggest:
        result = suggest_arc(args.suggest, args.motion)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return
        arc = result['arc']
        print(f"Theme: {result['topic']}")
        print(f"Arc: {arc['name']} {arc['id']} · recommended")
        print(f"Why: {arc['because']}")
        print(f"What the line means: {arc['line']}")
        print('Chapters: ' + ' → '.join(arc['roles']))
        print('Hero colors: ' + ' → '.join(arc['emphasis']))
        print('Hero motions: ' + ' → '.join(arc['motions']))
        alt = result['alternate']
        print(f"Or switch to: {alt['name']} {alt['id']} ({alt['line']})")
        return
    if not args.list:
        parser.error('pass --suggest THEME or --list')
    for spec in ARCS:
        print(f"{spec['name']} ({spec['id']}) · {spec['line']}")


if __name__ == '__main__':
    main()
