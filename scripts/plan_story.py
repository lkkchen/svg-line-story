#!/usr/bin/env python3
"""Offline scaffold: one theme -> a dense, compilable story.json with TODO placeholders.

The layout comes from examples/golden (3 acts, every act already meets the
density floor: 1 hero + 3 props + 2 decoration groups + notes). Every drawn
object is a dashed TODO box at the right place with the right anchor, and every
sentence the Agent must write says TODO. validate_story.py rejects any TODO, so
the scaffold cannot be delivered as-is: draw the real objects, write the real text.
"""
import argparse, copy, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from palettes import palette_roles, resolve_palette
from arcs import motions_for, resolve_arc, suggest_arc
from motifs import KIT_MOTIFS, MOTIF_ANCHORS

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'examples/golden/story.json'

def term_in(term, text):
    return re.search(r'\b' + re.escape(term) + r'\b', text, re.IGNORECASE) is not None

PRESETS={
  'spring': {'terms':['spring','seed','flower','bloom','garden','sprout'],
    'title':'Draw the spring','subtitle':'A LINE INTO SPRING','m':['sprout','flower','boat'],'opener':'pencil',
    'heads':[['Some stories','start from a seed.'],['Wait for a flower','to open slowly.'],['Carry the spring','somewhere far.']],
    'beat':['A small seed wakes.','The waited flower opens.','Hope travels a little way.'],'ending':'May every stretch of the line find something in bloom.'},
  'forest':{'terms':['forest','woods','tree','leaf'],
    'title':'Walk into a forest','subtitle':'A LINE INTO THE WOODS','m':['leaf','tree','moon'],'opener':'hill',
    'heads':[['Follow a leaf','into the woods.'],['Meet a tree','and hear the wind.'],['When the moon rises,','the story goes on.']],
    'beat':['The line picks up a leaf.','The curve goes around a tree.','Night meets a bent moon.'],'ending':'Every leaf has its own direction.'},
  'ocean':{'terms':['ocean','sea','beach','island','wave','lighthouse'],
    'title':'Follow the line to the sea','subtitle':'A THREAD TO THE SEA','m':['shell','boat','lighthouse'],'opener':'wave',
    'heads':[['Pick up','a shell from the beach.'],['Let the paper boat','follow the wave.'],['A far light','is waiting.']],
    'beat':['The line goes around a shell.','Water lifts a paper boat.','The curve passes a distant lighthouse.'],'ending':'May every departure meet a light.'},
  'stars':{'terms':['star','stars','universe','galaxy','space','rocket','dream'],
    'title':'String the stars','subtitle':'A LINE OF LITTLE STARS','m':['star','kite','rocket'],'opener':'moon',
    'heads':[['A little star','is kept inside.'],['Look up.','The kite goes higher.'],['Every distance','has a reason to start.']],
    'beat':['One star blinks.','A kite string ties the night.','Imagination becomes a small rocket.'],'ending':'Grow up slowly, and still look up.'},
  'books':{'terms':['book','reading','library','learn','bookshop'],
    'title':'A book travels','subtitle':'FROM WORDS TO WORLDS','m':['book','butterfly','lantern'],'opener':'leaf',
    'heads':[['Open a page.','The story starts.'],['A small dream','lifts off the paper.'],['Under one lamp,','a larger world.']],
    'beat':['An open book joins the first line.','Imagination flies as a butterfly.','It becomes a warm lamp.'],'ending':'May every book light a distance.'},
  'birthday':{'terms':['birthday','celebrate','gift','wish','holiday'],
    'title':'Draw a wish as a line','subtitle':'A HAPPY LITTLE WISH','m':['gift','balloon','star'],'opener':'heart',
    'heads':[['A gift','full of care.'],['The wish rides the wind','into the sky.'],['One last star','lights up.']],
    'beat':['A gift opens the surprise.','A balloon rises.','Hope becomes a star at the edge.'],'ending':'Keep the joy and the wish.'},
  'city':{'terms':['city','street','town','home','neighborhood','building'],
    'title':'A line walks a small city','subtitle':'A LITTLE CITY WALK','m':['house','tree','lantern'],'opener':'sun',
    'heads':[['Open the door','and see the morning.'],['Tree shade','slows the hour.'],['The lamps come on.','The city warms.']],
    'beat':['The curve starts at a small house.','It goes around a street tree.','It stops in the light of coming home.'],'ending':'Every small day is worth keeping.'},
  'travel':{'terms':['travel','journey','distance','depart','explore','adventure'],
    'title':'Follow the line away','subtitle':'A SMALL ADVENTURE','m':['kite','boat','lighthouse'],'opener':'cloud',
    'heads':[['Pack a small dream','and leave.'],['Wind, waves,','and good weather.'],['A far light','waits for arrival.']],
    'beat':['A kite string marks the first stretch.','A paper boat sets a small sail.','A lighthouse appears at the end.'],'ending':'The end of the road is another start.'},
}

TODO_NOTE='TODO year · place · number'

def placeholder(name, anchor):
    ax,ay=anchor
    return {'anchorLocal':[ax,ay],'svg':(
        '<rect x="10" y="10" width="180" height="180" rx="14" fill="{{light}}" stroke-width="2" stroke-dasharray="8 8"/>'
        '<text x="100" y="94" text-anchor="middle" font-size="24" font-family="Menlo, Consolas, monospace" fill="{{ink}}" stroke="none">TODO</text>'
        f'<text x="100" y="122" text-anchor="middle" font-size="13" font-family="Menlo, Consolas, monospace" fill="{{{{ink}}}}" stroke="none">{name}</text>'
        f'<circle cx="{ax}" cy="{ay}" r="7" fill="{{{{orange}}}}" stroke="none"/>')}

def apply_palette(story, token):
    spec=resolve_palette(token)
    story['palette']=palette_roles(spec)
    story['canvas']['background']=spec['paper']
    story['paletteName']=spec['id']
    return story

def apply_arc(story, token, motion='calm'):
    spec=resolve_arc(token)
    moves=motions_for(spec, motion)
    story['arc']=spec['id']
    for chapter, role, emphasis, move in zip(story['chapters'], spec['roles'], spec['emphasis'], moves):
        chapter['role']=role
        chapter['emphasis']=emphasis
        chapter['motion']=move
        for obj in chapter['objects']:
            if obj.get('hero'):obj['motion']=move
    return story

def scaffold(base, found):
    """Rename every drawn object by its job and swap its art for a TODO box with the same anchor."""
    custom=base['customMotifs'];fresh={}
    for idx,ch in enumerate(base['chapters'],1):
        ch['id']=f'scene-{idx}'
        rename={};prop=0;notes=0;decor=0
        hits=[w['hit'] for w in ch['route'] if isinstance(w,dict)]
        for obj in ch['objects']:
            if obj['motif'] in KIT_MOTIFS:
                if obj['motif'] in ('note','tag'):
                    obj['text']=TODO_NOTE;notes+=1;obj['id']=f'note-{idx}-{notes}'
                else:
                    decor+=1;obj['id']=f'decor-{idx}-{decor}'
                continue
            if obj.get('hero'):new=f'hero-{idx}'
            elif obj['id'] in hits:new='origin' if idx==1 and obj['id']==hits[0] else f'touch-{idx}'
            else:
                prop+=1;new=f'prop-{idx}-{prop}'
            rename[obj['id']]=new
            anchor=custom.get(obj['motif'],{}).get('anchorLocal',[100,180])
            preset=None
            if found and new==f'hero-{idx}':preset=found['m'][idx-1]
            if found and new=='origin':preset=found['opener']
            if preset:
                obj['motif']=preset;obj.pop('enter',None)
            else:
                obj['motif']=f'TODO-{new}';fresh[obj['motif']]=placeholder(new,anchor)
            obj['id']=new
        for w in ch['route']:
            if isinstance(w,dict):w['hit']=rename.get(w['hit'],w['hit'])
    base['customMotifs']=fresh
    return base

def plan(topic, palette=None, arc=None):
    text=topic.strip();base=json.loads(DEFAULT.read_text(encoding='utf8'))
    if not text:raise ValueError('Theme cannot be empty')
    found=next((p for p in PRESETS.values() if any(term_in(key, text) for key in p['terms'])),None)
    scaffold(base, found)
    base['theme']=text
    base['title']=found['title'] if found else 'TODO title: the promise or the turn'
    base['subtitle']=found['subtitle'] if found else 'ONE LINE, ONE STORY'
    base['masthead']='THE LINE JOURNAL   /   NO. 01'
    base['prologue']=['TODO opening line: a specific person or thing,', 'TODO second line, not a vague feeling.']
    base['epilogue']=found['ending'] if found else 'TODO ending: return to an object or sentence from the first chapter'
    base['signature']='ONE LINE. MANY STORIES.'
    for idx,ch in enumerate(base['chapters']):
        ch['title']=['Setting out','The meeting','Farther on'][idx]
        ch['english']=['THE START','THE TURN','THE ECHO'][idx]
        ch['headline']=copy.deepcopy(found['heads'][idx]) if found else ['TODO title line one,','TODO line two.']
        ch['caption']=['TODO caption: a person, a thing, a number,','TODO about 10–16 characters a line.']
        ch['storyBeat']='TODO where the line comes from → what it hits → what that does → where it goes.'+(f' (preset hint: {found["beat"][idx]})' if found else '')
    apply_palette(base, palette or 'spring')
    motion=resolve_palette(palette or 'spring').get('motion','calm')
    chosen=arc or suggest_arc(text, motion)['arc']['id']
    apply_arc(base, chosen, motion)
    return base


def main():
    pa=argparse.ArgumentParser(description='One topic -> a dense story.json scaffold with TODO placeholders for the Agent to replace')
    pa.add_argument('theme',help='Any theme, for example: starlight in a forest, a letter by the sea')
    pa.add_argument('--palette',help='Palette id or name, for example sea / Sea salt. Defaults to spring paper')
    pa.add_argument('--arc',help='Arc id or name, for example timeline / Timeline. Defaults to a suggestion')
    pa.add_argument('--output','-o',default='story.json')
    args=pa.parse_args()
    result=plan(args.theme, palette=args.palette, arc=args.arc)
    path=Path(args.output);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    todo=sum(1 for ch in result['chapters'] for o in ch['objects'] if 'TODO' in o['motif']+str(o.get('text','')))
    print(f'Created {path} for theme: {args.theme}')
    print(f'Scaffold only: {todo} objects and all the copy still say TODO. validate_story.py rejects any TODO.')
    print('Next: draw a customMotif for every TODO-* from the story plan (keep the anchorLocal the line connects to), replace note text, and rewrite titles and captions.')
    print('You can move and resize. Do not remove objects. Then run validate_story.py --strict.')

if __name__=='__main__':main()
