#!/usr/bin/env python3
"""Static QA: SVG linework, optional transparent GIF accents, timing and page growth.
No dependencies outside the Python standard library.

Quality checks carry a code. With --strict they fail the build unless story.json
waives that code with a reason: "waive": {"sparse": "...", "calc:support": "..."}.
"""
import argparse, json, re, sys
from pathlib import Path
from xml.etree import ElementTree as ET
from compile_story import prepare, tip_at, grow_schedule, story_svg, valid_story, load_story
from gif_decor import load_decorations
from motifs import MOTIF_MOTION, KIT_MOTIFS
from arcs import resolve_arc

NOTE_KITS={'note','tag'}
DECOR_KITS=set(KIT_MOTIFS)-NOTE_KITS
LIVING_KITS={'sparkles','steam'}


def chapter_hero(chapter):
    hits=[item['hit'] for item in chapter.get('route', []) if isinstance(item, dict) and item.get('hit')]
    objects={item['id']:item for item in chapter.get('objects', [])}
    found=[objects[name] for name in hits if name in objects]
    if not found:return None
    flagged=[item for item in found if item.get('hero')]
    if flagged:return flagged[0]
    return max(found, key=lambda item: (item.get('scale', 1), item.get('y', 0)))

def visible_family(obj):
    motif=obj.get('motif')
    if motif in MOTIF_MOTION:return MOTIF_MOTION[motif]
    return obj.get('motion') or 'still'

def direction_warnings(story, prepared):
    """Arc rhythm checks, as (code, chapter id or None, message)."""
    notes=[]
    arrivals={item['object']:item['lineArrival'] for item in prepared['connections']}
    families=[]
    for chapter in story['chapters']:
        cid=chapter['id']
        hits=[item['hit'] for item in chapter.get('route', []) if isinstance(item, dict) and item.get('hit')]
        times=[arrivals[name] for name in hits if name in arrivals]
        if story.get('arc') and chapter.get('duration', 0)>8 and len(times)<2:
            notes.append(('rhythm',cid,f'{cid} runs longer than 8 seconds with only one hit. Touch another object in the chapter'))
        elif story.get('arc') and len(times)>=2 and times[1]-times[0]>7:
            notes.append(('rhythm',cid,f'{cid} leaves {times[1]-times[0]:.1f}s between the first two hits. Aim for 3–5 seconds'))
        hero=chapter_hero(chapter)
        family=visible_family(hero) if hero else None
        families.append(family)
        intended=(hero or {}).get('motion') or chapter.get('motion')
        if hero and intended and hero.get('motif') in MOTIF_MOTION and intended!=MOTIF_MOTION[hero['motif']]:
            notes.append(('motion',cid,f'{hero["id"]} needs {intended}, but built-in {hero["motif"]} is {MOTIF_MOTION[hero["motif"]]}. Draw that beat as customMotifs'))
        emphasis=chapter.get('emphasis')
        if emphasis and emphasis not in ('ink','sage','orange','rose'):
            notes.append(('emphasis',cid,f'{cid} emphasis must be ink, sage, orange, or rose'))
    for index in range(1, len(families)):
        if families[index] and families[index]==families[index-1]:
            notes.append(('motion-repeat',story['chapters'][index]['id'],f'Chapters {index} and {index+1} both use {families[index]} for the hero. Switch to another motion'))
    for index in range(1, len(story['chapters'])):
        left, right=story['chapters'][index-1].get('emphasis'), story['chapters'][index].get('emphasis')
        if left and left==right:
            notes.append(('emphasis-repeat',story['chapters'][index]['id'],f'Chapters {index} and {index+1} both emphasize {left}. Change the hero color'))
    return notes

SHAPE_RE=re.compile(r'<(?:path|circle|ellipse|rect|polygon|polyline|line)\b')
FILL_RE=re.compile(r'\bfill="([^"]+)"')
PLURALS={'flowers':'flower','hills':'hill','stars':'star','birds':'bird','clouds':'cloud','trees':'tree',
         'waves':'wave','leaves':'leaf','sunset':'sun','sunrise':'sun','hearts':'heart','books':'book',
         'houses':'house','shells':'shell','lanterns':'lantern','balloons':'balloon','butterflies':'butterfly'}
DENSITY_WINDOW=1000
DENSITY_STEP=250
DENSITY_MIN=5
TEXT_CLEARANCE=40
MIN_CHAPTER_OBJECTS=7
MIN_SUPPORT=3
MIN_DECOR=2
MAX_AMBIENT=4
HERO_MIN_SHAPES=8
HERO_MIN_FILLS=3
HERO_MIN_SCALE=.9
MAX_CHAPTER_SPAN=1500

def custom_svg(story, motif):
    spec=story.get('customMotifs',{}).get(motif)
    if spec is None:return None
    return spec if isinstance(spec,str) else spec.get('svg','')

def is_note(story, obj):
    if obj.get('motif') in NOTE_KITS:return True
    if str(obj.get('motif','')).startswith('TODO-'):return False
    svg=custom_svg(story,obj.get('motif')) or ''
    return '<text' in svg and len(SHAPE_RE.findall(svg))<=3

def is_decor(story, obj):
    return obj.get('motif') in DECOR_KITS or obj.get('role')=='decor'

def is_living(story, obj):
    if obj.get('ambient') or obj.get('motif') in LIVING_KITS:return True
    return 'repeatCount="indefinite"' in (custom_svg(story,obj.get('motif')) or '')

def text_width(line, size):
    return sum(size if ord(ch)>0x2E80 else size*.58 for ch in str(line))

def text_boxes(story):
    """Approximate boxes of the compiler's typography, as (label, x0, y0, x1, y1)."""
    H=story['canvas']['height'];boxes=[]
    prologue=story.get('prologue','x');prologue=prologue if isinstance(prologue,list) else [prologue]
    boxes.append(('Opening title',70,95,700,419+len(prologue)*42))
    for idx,ch in enumerate(story['chapters']):
        name=f'Chapter {idx+1}'
        x,y=ch['labelAt']
        label=f'{ch.get("number",idx+1):0>2}  /  {ch.get("english","CHAPTER")}'
        boxes.append((f'{name} label',x,y-16,x+max(155,text_width(label,18)*1.15),y+24))
        heads=ch.get('headline',[ch.get('title','')])
        wide=max(text_width(ln,53) for ln in heads)
        boxes.append((f'{name} title',x,y+55,x+wide,y+100+(len(heads)-1)*65+12))
        caps=ch.get('caption',[])
        if caps:
            cx,cy=ch.get('captionAt',[x,y+440])
            wide=max(text_width(ln,27) for ln in caps)
            boxes.append((f'{name} caption',cx,cy-25,cx+wide,cy+(len(caps)-1)*44+8))
    top=float(story.get('epilogueTop',H-134))
    boxes.append(('Ending',205,top-35,545,H-50))
    return boxes

def box_distance(point, box):
    _,x0,y0,x1,y1=box
    dx=max(x0-point[0],0,point[0]-x1);dy=max(y0-point[1],0,point[1]-y1)
    return (dx*dx+dy*dy)**.5

def name_mismatch(obj):
    motif=obj.get('motif')
    if motif not in MOTIF_MOTION:return None
    for token in re.split(r'[-_]',obj.get('id','').lower()):
        token=PLURALS.get(token,token)
        if token in MOTIF_MOTION and token!=motif:return token
    return None

def richness_warnings(story, prepared):
    """Sparse scenes, thin heroes, still scenes and text crowding, as (code, chapter id or None, message)."""
    notes=[];H=float(story['canvas']['height'])
    segs={s['id']:s for s in prepared['segments']}
    for idx,ch in enumerate(story['chapters']):
        cid=ch['id'];name=f'Chapter {idx+1} ({cid})'
        objects=ch.get('objects',[])
        hero=chapter_hero(ch)
        if len(objects)<MIN_CHAPTER_OBJECTS:
            notes.append(('objects',cid,f'{name} has only {len(objects)} objects. The floor is 1 hero + 3 supporting objects + 2 decoration groups + 1 small note = {MIN_CHAPTER_OBJECTS}. Add from the material list'))
        if not any(is_note(story,o) or '<text' in (custom_svg(story,o.get('motif')) or '') for o in objects):
            notes.append(('note',cid,f'{name} has no small note. Add {{"motif":"note","text":"a year, a place, a number, or a quoted line"}}'))
        support=[o for o in objects if o is not hero and not is_note(story,o) and not is_decor(story,o)]
        if len(support)<MIN_SUPPORT:
            notes.append(('support',cid,f'{name} has only {len(support)} supporting objects, not counting the hero, notes, or decorations. The floor is {MIN_SUPPORT}. Draw an object, a person, or a piece of the place from the material list'))
        decor=[o for o in objects if is_decor(story,o)]
        if len(decor)<MIN_DECOR:
            notes.append(('decor',cid,f'{name} has only {len(decor)} decoration groups. The floor is {MIN_DECOR}. Use tufts / sparkles / confetti / steam / shadow / speedlines along the line'))
        living=[o for o in objects if is_living(story,o)]
        if not living:
            notes.append(('ambient',cid,f'{name} goes completely still after the entrance. Give 1–2 side objects "ambient" (twinkle / bob / sway / flicker / spin), or add sparkles / steam'))
        elif len(living)>MAX_AMBIENT:
            notes.append(('ambient-busy',cid,f'{name} keeps {len(living)} objects moving. The ceiling is {MAX_AMBIENT}. Leave the motion to the hero and the line'))
        if hero:
            svg=custom_svg(story,hero.get('motif'))
            if svg is not None:
                shapes=len(SHAPE_RE.findall(svg))
                fills={v.lower() for v in FILL_RE.findall(svg) if v.lower() not in ('none','transparent')}
                if shapes<HERO_MIN_SHAPES or len(fills)<HERO_MIN_FILLS:
                    notes.append(('hero',cid,f'{name} hero {hero["id"]} has only {shapes} shapes and {len(fills)} fills. The floor is {HERO_MIN_SHAPES} shapes and {HERO_MIN_FILLS} fills, plus a detail line and a ground shadow'))
            if float(hero.get('scale',1))<HERO_MIN_SCALE:
                notes.append(('hero-small',cid,f'{name} hero {hero["id"]} scale={hero.get("scale")}. A hero should be at least {HERO_MIN_SCALE}, about a third of the screen. Keep side objects smaller'))
        seg=segs.get(cid)
        if seg:
            ys=[p[1] for c in seg['curves'] for p in c['samples']]
            span=max(ys)-min(ys)
            if span>MAX_CHAPTER_SPAN:
                notes.append(('tall',cid,f'{name} line spans {span:.0f} design units, past {MAX_CHAPTER_SPAN}, which leaves a large empty stretch. Tighten the waypoints or split the chapter'))
        for obj in objects:
            other=name_mismatch(obj)
            if other:notes.append(('name',cid,f'{obj["id"]} is named {other} but draws {obj["motif"]}. Rename it, or draw the real {other} with customMotifs'))
    spans=[(o['y'],o['y']+200*float(o.get('scale',1))) for o in prepared['objects'].values()]
    sparse=[];y=500.0
    while y+DENSITY_WINDOW<=H-300:
        count=sum(1 for top,bottom in spans if top<y+DENSITY_WINDOW and bottom>y)
        if count<DENSITY_MIN:
            if sparse and y<=sparse[-1][1]:sparse[-1]=[sparse[-1][0],y+DENSITY_WINDOW,min(sparse[-1][2],count)]
            else:sparse.append([y,y+DENSITY_WINDOW,count])
        y+=DENSITY_STEP
    for top,bottom,count in sparse:
        notes.append(('sparse',None,f'y={top:.0f}–{bottom:.0f} is too sparse: only {count} objects in {DENSITY_WINDOW} design units, below {DENSITY_MIN}. Add a supporting object, a decoration, or a small note from the material list'))
    title_right=71+text_width(story.get('title',''),64)
    if title_right>690:
        notes.append(('text',None,f'The title is about {title_right-71:.0f} design units wide and runs off the right edge. Keep it to about 9 characters'))
    for idx,ch in enumerate(story['chapters']):
        x=ch['labelAt'][0]
        for line in ch.get('headline',[]):
            if x+text_width(line,53)>720:
                notes.append(('text',ch['id'],f'Chapter {idx+1} title "{line}" starting at x={x} runs off the right. Move labelAt left or shorten it to {int((720-x)//53)} characters'))
    boxes=text_boxes(story)
    for box in boxes:
        nearest=min(box_distance(p,box) for seg in prepared['segments'] for curve in seg['curves'] for p in curve['samples'])
        if nearest<TEXT_CLEARANCE:
            notes.append(('text',None,f'{box[0]} is only {nearest:.0f} design units from the line. Keep at least 70. Move the type or the waypoint'))
    return notes

def placeholder_errors(story):
    """Scaffold placeholders from plan_story.py must be replaced before delivery."""
    found=[]
    for ch in story['chapters']:
        for key in ('headline','caption'):
            if any('TODO' in str(line) for line in ch.get(key,[])):found.append(f'{ch["id"]}.{key}')
        if 'TODO' in str(ch.get('storyBeat','')):found.append(f'{ch["id"]}.storyBeat')
        for obj in ch.get('objects',[]):
            if 'TODO' in str(obj.get('motif',''))+str(obj.get('text','')):found.append(obj['id'])
    for key in ('title','prologue','epilogue'):
        if 'TODO' in str(story.get(key,'')):found.append(key)
    return [f'Scaffold placeholders are still in place: {", ".join(found)}. Draw the real objects and write the real words from the story plan'] if found else []

def waived(story, code, chapter):
    table=story.get('waive',{})
    for key in ((f'{chapter}:{code}' if chapter else None),code):
        if key and str(table.get(key,'')).strip():return table[key]
    return None

def validate(story, asset_root=None, strict=False):
    failures=[];warnings=[]
    errors,warns=valid_story(story);failures+=errors;warnings+=warns
    if failures:return failures,warnings,{}
    try:
        prepared=prepare(story)
        schedule=grow_schedule(story,prepared)
        gif_count=sum(len(ch.get('gifDecorations', [])) for ch in story['chapters'])
        if gif_count and asset_root is None:
            failures.append('GIF decorations require asset_root (source story.json directory) for validation')
            return failures,warnings,{}
        decorations=load_decorations(story,prepared,Path(asset_root or '.'))
        svg=story_svg(story,prepared,decorations=decorations)
        root=ET.fromstring(svg)
        tags={node.tag.rsplit('}',1)[-1] for node in root.iter()}
        for banned in ('script','foreignObject','use','video'):
            if banned in tags:failures.append(f'Forbidden SVG tag <{banned}>')
        for banned in ('data:image/png','data:image/jpeg','<script','<style'):
            if banned in svg:failures.append(f'Embedded unsupported content: {banned}')
        images=[el for el in root.iter() if el.tag.rsplit('}',1)[-1]=='image']
        if len(images)!=len(decorations):failures.append('Unexpected number of SVG <image> elements')
        for img in images:
            if not img.get('href','').startswith('data:image/gif;base64,'):
                failures.append('Every <image> must use an approved local transparent GIF')
        conns=prepared['connections']
        if not conns:failures.append('No connected object pins. A coherent line-story needs at least one hit.')
        if any(x['pathPointError']>1 for x in conns):failures.append('A path missed an interaction anchor')
        for i,x in enumerate(schedule):
            if x['to']+0.001<x['from']:failures.append(f'Grow step {i} shrinks the page')
            if x['to']+0.001<x.get('from',0):failures.append('Nonmonotonic grow')
        if abs(schedule[-1]['visibleDesignHeight']-story['canvas']['height'])>1.5:
            failures.append('Grow animation does not reach full story height')
        failures+=placeholder_errors(story)
        if len(story['chapters'])>7:warnings.append('Longer stories need careful scroll/viewport performance testing')
        if story.get('arc'):
            try:resolve_arc(story['arc'])
            except ValueError as exc:failures.append(str(exc))
        for code,chapter,message in direction_warnings(story, prepared)+richness_warnings(story, prepared):
            reason=waived(story,code,chapter)
            if reason:warnings.append(f'[{code}] waived ({reason}): {message}')
            elif strict:failures.append(f'[{code}] {message}')
            else:warnings.append(f'[{code}] {message}')
        for c in story['chapters']:
            if any(len(ln)>15 for ln in c.get('headline',[])):
                warnings.append(f'Heading in {c["id"]} may be wider than its text column')
        report={'chapters':len(story['chapters']),'paths':len(prepared['segments']),
                'motifs':len(prepared['objects']),'gifDecorations':len(decorations),'connections':len(conns),
                'pathLengths':{p['id']:round(p['length'],2) for p in prepared['segments']},
                'finalCanvasHeight':schedule[-1]['visibleDesignHeight'],
                'triggerTimes':{name:round(t,2) for name,t in prepared['cues'].items()}}
        return failures,warnings,report
    except Exception as e:failures.append(str(e));return failures,warnings,{}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',default=str(Path(__file__).resolve().parents[1]/'examples/golden/story.json'))
    p.add_argument('--strict',action='store_true',help='Fail on quality problems (too few objects, no note, sparse, still). Delivery requires a clean strict run')
    p.add_argument('--json-report',default='')
    a=p.parse_args()
    try:story=load_story(a.input)
    except (ValueError,FileNotFoundError,json.JSONDecodeError) as exc:
        print('ERROR',exc);sys.exit(1)
    errors,warnings,report=validate(story,Path(a.input).resolve().parent,strict=a.strict)
    for item in errors:print('ERROR',item)
    for item in warnings:print('WARN',item)
    if a.json_report:
        Path(a.json_report).write_text(json.dumps({'errors':errors,'warnings':warnings,'report':report},ensure_ascii=False,indent=2),encoding='utf8')
    if errors:
        if a.strict and any(item.startswith('[') for item in errors):
            print('\nThe quality floor failed. Add what the messages ask for and run again. To keep one item, put "waive": {"code or chapter-id:code": "reason"} in story.json.')
        sys.exit(1)
    print('PASS'+(' (strict)' if a.strict else '')+': story, core SVG motifs, optional local transparent GIFs, path pins, SMIL page growth')
    if not a.strict and any(item.startswith('[') for item in warnings):
        print('Those [code] warnings fail under --strict. Clear them before delivery.')
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
