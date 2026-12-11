"""Rebuild the four original ink proofs and independent second-subject sketches offline.
Run from the root with .venv/bin/python examples/styles/build_ink_examples.py.
"""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / '.claude/skills/flat-svg-pictures'
sys.path.insert(0, str(SKILL / 'scripts'))
from flat_svg_pictures.core import colors, stroke, stylepack, timeline  # noqa: E402

OUT = ROOT / 'examples/styles'


class Picture:
    def __init__(self, slug, title):
        self.slug, self.title = slug, title
        self.pack = stylepack.parse((SKILL / 'styles' / slug / 'pack.json').read_text())
        self.tokens = colors.parse_tokens((SKILL / 'styles' / slug / 'tokens.css').read_text(), 'css')
        self.parts, self.labels, self.draws = [], [], []
        self.seed = 800

    def begin(self, name):
        self.parts.append(f'<g data-class="{name}" data-s="1">')

    def end(self):
        self.parts.append('</g>')

    def fill(self, d, colour, link=None):
        attrs = f' data-ink-fill-for="{link}"' if link else ''
        self.parts.append(f'<path d="{d}" fill="{self.tokens[colour]}"{attrs}/>')

    def path(self, name, d, colour='ink', weight=None, draw=False, extra=''):
        w = weight or self.pack.weights[1]
        self.parts.append(f'<path id="{name}" d="{d}" fill="none" stroke="{self.tokens[colour]}" '
                          f'stroke-width="{w}" pathLength="1" stroke-linecap="round" '
                          f'stroke-linejoin="round" vector-effect="non-scaling-stroke" {extra}/>')
        if 'stroke-dasharray' in extra:
            self.parts[-1] = self.parts[-1].replace(' pathLength="1"', '')
        if draw:
            self.draws.append(name)

    def pen(self, name, points, colour='ink', draw=False, closed=False):
        self.seed += 1
        row = dict(id=name, points=points, closed=closed, pressure=False,
                   second_pass=self.slug == 'sketchnote')
        fragment = stroke.render(dict(seed=self.seed, weight=self.pack.weights[1], strokes=[row]), self.pack)
        fragment = fragment.replace('<path ', '<path vector-effect="non-scaling-stroke" ')
        self.parts.append(f'<g stroke="{self.tokens[colour]}" stroke-width="{self.pack.weights[1]}">{fragment}</g>')
        if draw:
            self.draws.append(name)

    def text(self, x, y, text, size=22, colour=None):
        colour = colour or ('structure' if self.slug == 'whiteboard' else 'chalk' if self.slug == 'night-board' else 'ink')
        self.labels.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{self.tokens[colour]}">{text}</text>')

    def dot(self, x, y, r, colour):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.tokens[colour]}"/>')

    def surface(self):
        ground = self.tokens[next(iter(self.pack.roles['ground']))]
        result = f'<g class="zone"><rect width="960" height="640" fill="{ground}"/>'
        if self.slug == 'sketchnote':
            result += ''.join(f'<circle cx="{x}" cy="{y}" r="1" fill="{self.tokens["dots"]}"/>'
                              for y in range(24,640,24) for x in range(24,960,24))
        elif self.slug == 'whiteboard':
            result += f'<path d="M16 60V16H944V60 M16 580V624H944V580" fill="none" stroke="{self.tokens["rim"]}" stroke-width="7"/>'
            result += f'<path d="M34 28H920L892 39H34Z" fill="{self.tokens["gloss"]}"/>'
        return result+'</g>'

    def save(self, sketch=False):
        name = self.slug.replace('-', '')
        plan = dict(name=name, duration=16)
        if self.draws:
            plan['draw'] = [dict(id=target,t0=.8+i*1.25,d=.8) for i,target in enumerate(self.draws)]
        if self.slug == 'whiteboard' and not sketch:
            plan['camera'] = [dict(t=0,x=0,y=0,zoom=1),dict(t=2,x=0,y=0,zoom=1),
                              dict(t=6,x=-40,y=0,zoom=1),dict(t=9,x=-65,y=0,zoom=1),
                              dict(t=12,x=-65,y=0,zoom=1),dict(t=16,x=0,y=0,zoom=1)]
        if sketch:
            plan = None
        css = timeline.plan(plan).css if plan else ''
        font = 'monospace' if self.slug == 'drafting' else 'sans-serif'
        world = '\n'.join(self.parts)
        captions = f'<g class="captions" font-family="{font}">'+'\n'.join(self.labels)+'</g>'
        if plan and 'camera' in plan:
            body = f'<g class="{name}-camera">{world}</g><g class="{name}-screen">{captions}</g>'
        else:
            body = world+captions
        document = (f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="640" viewBox="0 0 960 640" '
                    f'role="img" data-style="{self.slug}" aria-labelledby="title desc">\n'
                    f'<title id="title">{self.title}</title>\n'
                    '<desc id="desc">Original ink study; reduced motion shows the complete drawing.</desc>\n'
                    f'<style>\n{css}\n</style>\n{self.surface()}\n{body}\n</svg>\n')
        folder = OUT/'sketches' if sketch else OUT
        folder.mkdir(parents=True,exist_ok=True)
        (folder/f'{self.slug}.svg').write_text(document)
        if plan:
            (folder/f'{self.slug}.timeline.json').write_text(json.dumps(plan,indent=2)+'\n')


def drafting():
    p=Picture('drafting','Tilt tray cradle')
    p.path('sheet-border','M32 100V604H928V100Z','guide',.75)
    p.path('centre','M140 286H588 M330 135V442','guide',.75,extra='stroke-dasharray="18 5 3 5"')
    p.path('phantom','M156 188L488 116L506 191L174 263Z','guide',1.5,extra='stroke-dasharray="28 5 3 5 3 5"')
    p.begin('tray-cradle')
    p.fill('M164 220H508V294H164Z','sheet','tray')
    p.path('tray','M164 220H508V294H164V220','ink',4,True)
    p.path('hidden','M180 268H492','ink',1.5,extra='stroke-dasharray="8 5"')
    p.path('lip','M164 238H508 M180 220V238 M492 220V238','ink',2.5,True)
    p.fill('M300 294H360L398 410H262Z','sheet','foot')
    p.path('foot','M300 294H360L398 410H262L300 294','ink',4,True)
    p.path('pin','M352 286C352 315 308 315 308 286C308 257 352 257 352 286 M339 286C339 298 321 298 321 286C321 274 339 274 339 286','ink',2.5,True)
    p.path('base','M238 410H422V430H238V410','ink',4,True)
    p.end()
    p.path('dimension','M164 180V207 M508 180V207 M164 188H508 M174 183L164 188L174 193 M498 183L508 188L498 193 M546 220H574 M546 430H574 M562 220V430 M557 230L562 220L567 230 M557 420L562 430L567 420','ink',.75,True)
    p.path('balloons','M500 279L652 212H688 M420 414L660 355H688 M722 212C722 234 688 234 688 212C688 190 722 190 722 212 M722 355C722 377 688 377 688 355C688 333 722 333 722 355','ink',1.5,True)
    p.path('title-block','M596 460H900V580H596V460 M596 510H900 M596 548H900 M752 510V580','ink',1.5)
    p.text(52,65,'TILT TRAY CRADLE',30);p.text(316,177,'344',18);p.text(574,332,'210',18)
    p.text(698,218,'1',16);p.text(698,361,'2',16);p.text(738,218,'Tray',20);p.text(738,361,'Foot',20)
    p.text(612,490,'ASSEMBLY / SIDE',20);p.text(612,536,'UNITS mm',16);p.text(768,536,'REV 01',16)
    p.text(612,571,'SHEET 1',16);p.text(768,571,'SCALE NTS',16)
    p.text(64,542,'Solid: visible',18);p.text(64,568,'Broken: concealed',18);p.save()


def sketchnote():
    p=Picture('sketchnote','Catch rain, grow roots')
    p.fill('M211 66L758 62L746 132L202 136Z','marker')
    p.pen('banner',[[200,55],[750,52],[739,122],[191,126]],closed=True)
    p.pen('banner-tails',[[200,72],[162,70],[172,94],[155,119],[192,116]])
    p.pen('banner-tail-right',[[747,70],[789,68],[778,95],[794,119],[740,114]])
    p.begin('house')
    p.fill('M125 262H313V334H125Z','marker')
    p.pen('roof',[[97,256],[208,182],[321,256],[97,256]],draw=True)
    p.pen('house',[[116,256],[116,324],[301,324],[301,256]],draw=True)
    p.pen('gutter',[[99,270],[322,270],[322,303],[390,303]],draw=True)
    p.end()
    p.begin('barrel')
    p.fill('M410 285H552V462H410Z','marker')
    p.fill('M398 276H538V452H398Z','paper','barrel')
    p.pen('barrel',[[398,276],[538,276],[538,452],[398,452]],closed=True,draw=True)
    p.pen('barrel-ribs',[[400,315],[537,315],[537,405],[400,405]],draw=True)
    p.end()
    p.begin('plant')
    p.fill('M682 390H809L790 468H701Z','marker')
    p.fill('M674 380H800L781 457H693Z','paper','pot')
    p.pen('pot',[[674,380],[800,380],[781,457],[693,457]],closed=True,draw=True)
    p.pen('sprout',[[736,381],[736,290],[705,267],[680,272],[700,301],[736,313],[758,269],[789,253],[786,284],[736,333]],draw=True)
    p.end()
    p.pen('thread',[[177,228],[210,249],[324,249],[342,278],[377,278],[377,340],[463,340],[553,340],[595,361],[637,361],[674,408],[705,408]],'thread',True)
    p.pen('rain',[[136,169],[127,190]]);p.pen('rain-two',[[176,153],[165,177]])
    p.text(252,99,'CATCH RAIN, GROW ROOTS',28);p.text(132,370,'Catch',24);p.text(420,501,'Keep',24);p.text(703,501,'Grow',24)
    p.text(234,575,'One small roof feeds a garden',24);p.save()


def whiteboard():
    p=Picture('whiteboard','Find the leak')
    p.path('ghost-work','M125 198L281 190 M346 430Q392 391 450 425 M742 430L849 407','ghost',2)
    p.begin('cup')
    p.fill('M119 270H279V402H119Z','board','cup-before')
    p.pen('cup-before',[[110,248],[130,402],[273,402],[291,248]],'structure',True)
    p.pen('water-before',[[120,300],[282,300]],'question',True)
    p.pen('leak',[[275,349],[307,374],[320,412],[305,425],[292,411],[307,374]],'question',True)
    p.end()
    p.pen('compare-arrow',[[329,300],[383,300],[366,284],[383,300],[366,316]],'structure',True)
    p.begin('cup')
    p.fill('M417 275H560V400H417Z','board','test')
    p.pen('test',[[408,252],[427,400],[552,400],[570,252]],'structure',True)
    p.pen('test-line',[[416,303],[562,303],[562,331],[421,331]],'question',True)
    p.pen('test-question',[[477,205],[477,191],[491,178],[506,181],[514,193],[508,206],[496,214],[496,230]],'question',True)
    p.dot(496,244,3,'question')
    p.end()
    p.pen('answer-arrow',[[591,300],[643,300],[626,284],[643,300],[626,316]],'structure',True)
    p.begin('cup')
    p.fill('M678 270H821V400H678Z','board','cup-after')
    p.pen('cup-after',[[669,248],[688,402],[815,402],[833,248]],'structure',True)
    p.pen('water-after',[[679,301],[826,301]],'question',True)
    p.pen('seal',[[811,342],[832,342],[832,362],[811,362],[811,342],[822,353],[842,329]],'result',True)
    p.end()
    p.text(53,91,'FIND THE LEAK',32);p.text(147,468,'Observe',24);p.text(437,468,'Compare',24);p.text(708,468,'Seal',24)
    p.text(130,553,'A falling line points to a gap',24);p.save()


def night():
    p=Picture('night-board','Equal bowls')
    p.path('chalk-rule','M64 113H896','slate',1.5);p.path('slate-guides','M352 174V527 M394 335H882','slate',1.5)
    for x in (132,190,248):
        for y in (286,344):p.dot(x,y,13,'value')
    p.pen('attention-ring',[[102,254],[282,254],[282,375],[102,375]],'attention',True,True)
    p.pen('split',[[293,315],[370,315],[422,222],[468,222]],'chalk',True)
    p.path('wrong-branch','M370 315L422 445H469','wrong',3,extra='stroke-dasharray="9 9"')
    p.begin('bowl')
    p.fill('M500 235Q548 305 596 235Z','board','bowl-one')
    p.pen('bowl-one',[[500,235],[513,266],[548,280],[582,266],[596,235]],'chalk',True)
    p.end()
    p.begin('bowl')
    p.fill('M694 235Q742 305 790 235Z','board','bowl-two')
    p.pen('bowl-two',[[694,235],[707,266],[742,280],[776,266],[790,235]],'chalk',True)
    p.end()
    for x in (521,548,575,715,742,769):p.dot(x,220,9,'value')
    p.path('equal','M625 238H660 M625 251H660','correct',3,True)
    p.pen('tick',[[827,233],[841,247],[870,209]],'correct',True)
    p.begin('bowl')
    p.pen('bowl-wrong-one',[[500,455],[513,486],[548,500],[582,486],[596,455]],'slate')
    p.end()
    p.begin('bowl')
    p.pen('bowl-wrong-two',[[694,455],[707,486],[742,500],[776,486],[790,455]],'slate')
    p.end()
    for x in (512,536,560,584,727,757):p.dot(x,438,9,'value')
    p.pen('cross',[[832,432],[863,465],[848,449],[863,432],[832,465]],'wrong',True)
    p.text(64,77,'EQUAL BOWLS',32);p.text(112,425,'Six berries',22,'value')
    p.text(494,173,'Three each',24,'correct');p.text(494,551,'Four / two',24,'wrong');p.text(65,592,'Count both sides',24,'attention');p.save()


def sketches():
    p=Picture('drafting','Leaf aperture study')
    p.path('leaf-axis','M210 310H716','guide',.75,extra='stroke-dasharray="18 5 3 5"')
    p.fill('M230 310Q470 110 710 310Q470 510 230 310Z','sheet','leaf')
    p.path('leaf','M230 310Q470 110 710 310Q470 510 230 310','ink',2.5)
    p.path('veins','M230 310H710 M390 310L450 240 M490 310L550 240 M390 310L450 380 M490 310L550 380','ink',1.5)
    p.path('measure','M230 440V472 M710 440V472 M230 460H710 M230 460L243 454 M710 460L697 466','ink',.75)
    p.text(70,80,'LEAF APERTURE',30);p.text(450,494,'480',20);p.save(True)
    p=Picture('sketchnote','Practice a rhythm')
    p.fill('M312 202H660V266H312Z','marker')
    p.pen('banner',[[300,190],[650,190],[650,254],[300,254]],closed=True)
    p.pen('drum',[[330,340],[600,340],[600,447],[330,447]],closed=True)
    p.pen('sticks',[[365,314],[522,419],[580,314],[418,419]])
    p.pen('thread',[[180,300],[245,340],[280,300],[320,340],[650,340],[695,300],[740,340],[790,300]],'thread')
    p.text(340,234,'PRACTISE A RHYTHM',24);p.text(390,510,'Slow, then steady',24);p.save(True)
    p=Picture('whiteboard','Test a lever')
    p.path('ghost','M160 300H720','ghost',2)
    p.fill('M440 420L480 340L520 420Z','board','fulcrum')
    p.pen('fulcrum',[[440,420],[480,340],[520,420]],'structure')
    p.pen('beam',[[210,330],[750,330]],'structure')
    p.pen('question',[[250,240],[250,305],[232,285],[250,305],[268,285]],'question')
    p.pen('result',[[680,300],[680,220],[662,240],[680,220],[698,240]],'result')
    p.text(65,90,'TEST A LEVER',32);p.text(230,480,'Push',24);p.text(640,480,'Rise',24);p.save(True)
    p=Picture('night-board','Choose a dry route')
    p.fill('M245 257H320V365H245Z','board','door')
    p.pen('door',[[245,365],[245,257],[320,257],[320,365]],'chalk')
    p.pen('dry-route',[[340,310],[470,220],[650,220]],'correct')
    p.path('wet-route','M340 310L470 410H650','wrong',3,extra='stroke-dasharray="9 9"')
    p.pen('hazard',[[520,380],[535,355],[550,380],[565,355],[580,380]],'attention')
    for x in (500,540,580):p.dot(x,190,9,'value')
    p.text(65,80,'CHOOSE A DRY ROUTE',32);p.text(680,228,'Dry',24,'correct');p.text(680,418,'Wet',24,'wrong');p.save(True)


def token_swaps():
    """Use only the closest neighbour's token values; keep every geometric and timing byte."""
    import re
    substitutions = {
        'drafting': ('night-board', {'sheet':'board','ink':'chalk','guide':'slate'}),
        'night-board': ('drafting', {'board':'sheet','chalk':'ink','slate':'guide',
                                    'attention':'ink','value':'ink','correct':'guide','wrong':'guide'}),
        'sketchnote': ('whiteboard', {'paper':'board','dots':'ghost','ink':'structure','marker':'rim','thread':'question'}),
        'whiteboard': ('sketchnote', {'board':'paper','rim':'marker','gloss':'paper','ghost':'dots',
                                    'structure':'ink','question':'thread','result':'ink'}),
    }
    folder = OUT / 'swaps'
    folder.mkdir(exist_ok=True)
    for slug, (neighbour, roles) in substitutions.items():
        original, other = Picture(slug, ''), Picture(neighbour, '')
        mapping = {original.tokens[a]:other.tokens[b] for a,b in roles.items()}
        source = (OUT / f'{slug}.svg').read_text()
        swapped = re.sub(r'#[0-9a-f]{6}\b', lambda match:mapping.get(match[0],match[0]), source)
        (folder/f'{slug}-in-{neighbour}-colours.svg').write_text(swapped)


if __name__ == '__main__':
    drafting();sketchnote();whiteboard();night();sketches();token_swaps()
