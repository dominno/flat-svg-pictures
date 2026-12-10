"""Original model study: shared character components, with distinct contour and feature anchors per view."""
from pathlib import Path
from xml.sax.saxutils import escape

# Use the shipped palette as the only source of colours. The keys below describe how this character uses it.
import sys
SKILL = Path(__file__).resolve().parents[4] / '.claude' / 'skills' / 'flat-svg-pictures'
sys.path.insert(0, str(SKILL / 'scripts'))
from flat_svg_pictures.core.colors import parse_tokens

TOKENS = parse_tokens((SKILL / 'assets/styles/neon-cel/tokens.css').read_text(encoding='utf-8'), 'css')
A = {name: TOKENS[token] for name, token in dict(
    paper='paper', stage='model-stage', dark='plum1', seam='plum3', hair='plum2', accent='sea3', glass='teal2',
    warm='face4', shade='face2', cast='face1', iris='sea3', eye='model-eye', ink='plum0', neck='face3',
    coat='blue1', lit='blue2', fold='sea2',
).items()}
# Front, three-quarter, profile use the same brow and eye references, but independent anatomical silhouettes.
VIEWS = {
    'front': dict(
        face='M113 99 C119 64 148 51 185 50 C220 49 252 63 259 99 L257 149 C254 186 243 214 221 234 Q204 251 185 251 Q166 251 145 232 C126 215 113 184 112 149Z',
        shade='M113 97 Q125 75 153 65 Q127 105 129 145 C130 183 144 211 166 232 Q185 248 200 245 Q192 252 184 251 Q167 251 145 232 C128 216 114 185 112 149Z',
        neck='M153 226 Q184 244 217 224 L220 263 L242 283 Q200 321 145 289 L153 267Z',
        neckshade='M153 226 Q184 244 217 224 L219 250 Q187 269 153 252Z',
        hair_back='M88 122 C89 70 123 38 181 35 C231 32 273 60 283 102 Q297 131 280 172 L268 209 Q251 237 236 248 Q239 222 234 211 L140 213 Q128 234 103 240 Q112 215 96 186 Q79 161 88 122Z',
        hair_front='M95 129 C93 79 133 40 177 40 C229 33 267 60 278 97 Q287 121 269 155 L254 168 Q261 134 252 110 Q240 82 219 76 C190 100 160 112 127 119 Q120 133 113 151 L101 167 Q99 149 95 129Z',
        hair_light='M99 122 Q117 55 179 46 C217 44 248 55 262 73 Q219 52 180 65 Q132 74 107 126Z',
        swept='M125 105 Q167 84 219 76 C196 100 164 112 127 119Z',
        brows=((149,127,29,1.8),(218,127,29,-1.8)),
        eyes=((149,143,28,10,1.0),(218,143,28,10,1.0)),
        nose='M182 152 Q183 168 176 174 Q181 179 190 178 L192 174 Q186 175 182 172 Q188 164 184 152Z',
        mouth='M169 202 Q180 199 186 201 Q194 198 201 201 Q194 205 186 205 Q175 205 169 202Z',
        ear='M116 143 Q106 134 101 144 Q96 157 106 174 Q113 182 118 174Z',
        implant=(111,154,1),
        chin=(185,247),
    ),
    'three-quarter': dict(
        face='M112 98 C131 61 158 54 200 54 C235 54 258 72 268 102 C277 123 273 157 267 177 Q264 210 241 229 Q222 249 202 250 Q174 248 153 232 Q132 216 122 194 Q109 178 107 149Z',
        shade='M112 98 Q127 70 158 64 C130 97 128 131 135 164 Q137 195 160 217 Q188 243 221 246 Q210 251 200 250 Q171 246 153 232 Q132 216 122 194 Q109 179 107 149Z',
        neck='M151 217 Q187 241 224 224 L226 263 L249 282 Q204 319 150 288 L154 264Z',
        neckshade='M151 217 Q186 240 224 224 L224 250 Q184 265 154 247Z',
        hair_back='M80 114 C92 64 138 31 189 34 C233 34 277 56 288 98 Q301 128 283 165 L264 193 Q252 216 234 225 Q238 206 223 194 L130 204 Q118 230 96 236 Q105 213 87 189 Q68 165 80 114Z',
        hair_front='M82 124 C89 71 130 40 185 39 C235 36 277 62 285 103 Q290 128 271 154 L264 164 Q270 127 257 104 Q247 83 225 75 C191 98 157 111 123 117 Q115 135 108 148 L92 170 Q96 151 82 124Z',
        hair_light='M90 119 Q104 65 160 47 Q232 33 268 70 Q228 52 189 59 Q126 69 98 126Z',
        swept='M118 106 C164 87 189 74 226 73 Q190 107 124 117Z',
        brows=((167,127,32,1),(245,130,21,-1.0)),
        eyes=((167,142,30,10,3),(245,145,18,8,-.4)),
        nose='M222 151 Q224 164 231 171 Q235 175 231 178 Q226 179 221 177 L222 174 Q228 175 228 173 Q220 161 222 151Z',
        mouth='M203 202 Q215 199 220 201 Q228 198 236 201 Q230 205 219 205 Q210 205 203 202Z',
        ear='M124 143 Q114 133 107 143 Q103 156 112 173 Q119 181 126 176 L129 167Z',
        implant=(116,153,1),
        chin=(204,246),
    ),
    'profile': dict(
        face='M109 104 C117 72 155 56 190 57 C222 58 246 73 253 101 Q258 119 252 139 Q251 151 257 161 L270 174 Q273 179 267 181 L255 184 Q254 191 259 197 Q261 201 257 204 Q261 209 255 214 C250 231 236 242 219 244 Q185 241 164 221 Q143 203 129 176 Q116 160 110 142Z',
        shade='M110 100 Q127 72 160 65 Q138 95 141 131 C144 172 149 192 172 216 Q194 238 228 242 Q222 245 216 244 Q184 242 164 221 Q143 204 129 176 Q116 161 110 142Z',
        neck='M154 213 Q175 235 215 230 L216 267 L241 283 Q194 317 146 290 L150 260Z',
        neckshade='M154 213 Q178 234 215 230 L216 254 Q178 265 151 243Z',
        hair_back='M76 130 C70 91 101 44 155 35 C204 27 242 49 257 72 C277 111 254 131 245 143 L181 218 Q152 241 114 243 Q122 220 100 207 Q75 185 76 130Z',
        hair_front='M78 127 C76 79 122 36 165 34 C205 30 242 48 259 71 Q278 99 252 127 L247 138 Q249 110 237 92 Q226 77 219 76 Q193 112 150 119 Q141 132 136 153 L119 181 Q116 151 93 164Z',
        hair_light='M86 113 C96 78 121 50 164 44 Q222 35 246 64 Q210 47 176 57 Q122 64 98 118Z',
        swept='M115 113 Q177 85 219 76 Q194 112 150 119 Q131 123 115 131Z',
        brows=((226,126,23,1.5),),
        eyes=((228,142,21,9,5),),
        nose='M261 176 Q266 174 267 178 Q263 182 257 181 L257 178Z',
        mouth='M244 200 Q249 196 257 198 L259 201 Q252 203 244 200Z',
        ear='M145 145 Q133 134 126 144 Q121 157 132 175 Q140 185 147 178 L151 167Z',
        implant=(135,154,1),
        chin=(216,241),
    ),
}


def path(d, color):
    return '<path d="{}" fill="{}"/>'.format(d,A[color])


def ellipse(x,y,rx,ry,c):
    return '<ellipse cx="{}" cy="{}" rx="{}" ry="{}" fill="{}"/>'.format(x,y,rx,ry,A[c])


def group(content, **attrs):
    return '<g {}>\n{}\n</g>'.format(' '.join(f'{('class' if k=='cls' else k.replace('_','-'))}="{v}"' for k,v in attrs.items()),'\n'.join(content))


def eye(x, y, w, h, gaze, tense):
    opening = .84 if tense else 1
    obj = [
        path('M-16 0 Q-6 -6.8 1 -6.2 Q10 -6 15.6 -.7 Q10 4 2 4.1 Q-7 4.1 -16 0Z','eye'),
        ellipse(gaze,-.4,4.2,4.8,'iris'),
        ellipse(gaze+.9,-.3,1.9,3.8,'ink'),
        ellipse(gaze-1.6,-2.5,1.33,1.3,'eye'),
        path('M-17 1 Q-14 -1.6 -11 -3.4 Q-4 -8 3 -7.3 Q11 -7.2 16 -.6 L15.6 .8 Q10 -5.3 2 -5.5 Q-7 -5.3 -16 1.8Z','ink'),
        path('M-14 3 Q-4 7 6 5.2 Q12 4.4 15 1.8 Q13 5 7 6 Q-3 7.6 -14 3Z','cast'),
    ]
    return group(obj, transform=f'translate({x} {y}) scale({w/32:.4f} {h*opening/11:.4f})')


def brow(x,y,w,bend,tense):
    tilt=bend+(4 if tense else 0)
    return group([path(f'M-15 1 Q-3 -5 5 -4 Q11 -3 15 {tilt} L14 {tilt+1.3} Q6 -2.3 1 -1.4 Q-6 -1.2 -15 3Z','dark')],
                 transform=f'translate({x} {y-(2 if tense else 0)}) scale({w/30:.4f} 1)')


def hardware(x,y,scale):
    return group([
        path('M-12 -7 L-5 -14 L10 -14 L17 -7 L17 7 L8 15 L-5 15 L-12 8Z','ink'),
        path('M-8 -7 L-3 -10 L8 -10 L13 -5 L13 5 L6 11 L-3 11 L-8 6Z','accent'),
        path('M-6 -7 L7 -7 L10 -4 L4 -3 L-6 -4Z','glass'),
        ellipse(4,3,3.4,3.4,'ink'), ellipse(4,3,1.7,1.7,'glass'),
    ], transform=f'translate({x} {y}) scale({scale})')


def profile_wardrobe(neck, shadow):
    return [
        path('M138 256 Q151 252 175 269 L229 266 L243 286 Q276 294 294 321 Q305 338 310 364 H54 Q64 322 98 296 Q127 278 138 256Z','ink'),
        path('M142 267 L167 271 L227 270 L245 290 Q271 299 288 323 L303 364 H60 Q75 320 107 302 Q135 285 142 267Z','coat'),
        path('M79 341 Q121 298 155 297 L181 308 Q141 323 111 364 H65Z','lit'),
        path('M151 314 Q172 317 191 331 L216 364 H167 Q150 347 134 334Z','dark'),
        path('M91 336 L127 315 L143 322 L104 344Z','accent'),
        path('M231 293 Q260 299 278 326 L283 340 Q256 317 236 318Z','seam'),
        path(neck,'neck'), path(shadow,'cast'),
        path('M144 267 L166 257 Q181 286 218 297 L203 320 Q172 311 143 296Z','dark'),
        path('M158 270 L173 276 Q187 291 214 299 L209 307 Q183 300 162 288Z','fold'),
        path('M221 268 L234 276 L244 292 L221 301 L217 287Z','seam'),
    ]


def wardrobe(view, anchor, neck, shadow):
    shift=anchor-185
    if view == 'profile':
        return profile_wardrobe(neck, shadow)
    table=[
        path('M154 226 Q185 237 218 222 L220 256 L247 274 C279 283 306 296 326 324 L342 364 H27 L40 330 C56 305 88 285 122 274 L151 257Z','ink'),
        path('M123 271 L154 252 Q186 275 218 250 L247 272 Q279 279 313 310 Q337 332 342 364 H27 Q42 318 67 300 Q91 285 123 271Z','coat'),
        path('M43 335 Q79 301 121 290 Q141 280 146 267 L165 278 Q136 311 101 318 Q61 334 43 353Z','lit'),
        path('M218 251 L241 270 L260 281 Q291 288 312 316 L326 339 Q289 307 252 303 L223 293Z','seam'),
        path('M125 300 Q164 326 181 364 H155 L103 321Z','dark'),
        path('M241 300 L266 311 L236 364 H208Z','dark'),
        path('M186 322 L193 322 L206 364 H199Z','fold'),
        path('M164 308 Q180 326 191 357 L200 364 H207 Q198 324 182 310Z','ink'),
        path('M74 322 L112 307 L121 317 L84 333Z','accent'),
        path('M270 304 L291 314 L300 328 L274 320Z','accent'),
    ]
    if view == 'three-quarter':
        table += [path('M55 337 Q87 305 128 299 L147 286 L147 296 Q112 330 79 364 H38Z','lit'),
                  path('M82 337 L115 324 L123 332 L90 346Z','accent'),
                  path('M266 293 L282 301 L302 319 L292 323 L267 310Z','ink')]
    return [group(table,transform=f'translate({shift} 0)'),path(neck,'neck'),path(shadow,'cast'),
            group([path('M118 278 L143 259 Q158 284 191 304 L178 327 Q156 307 124 299Z','dark'),
                   path('M256 277 L228 255 Q213 283 189 305 L207 322 Q237 304 262 296Z','dark'),
                   path('M128 279 L142 266 L174 303 L167 302Z','fold'),
                   path('M229 262 L246 280 L216 299 L218 289Z','seam')],transform=f'translate({shift} 0)')]


def head(view, tense=False):
    a=VIEWS[view]
    out=[path(a['hair_back'],'ink')]
    out+=wardrobe(view,a['chin'][0],a['neck'],a['neckshade'])
    out.extend([path(a['face'],'warm'),path(a['shade'],'shade'),path(a['ear'],'neck')])
    for xy in a['brows']:
        out.append(brow(*xy,tense))
    for xy in a['eyes']:
        out.append(eye(*xy,tense))
    out.append(path(a['nose'],'cast'))
    if tense and view=='three-quarter':
        out.append(path('M202 207 Q215 199 225 202 L235 205 Q226 208 220 208 Q210 208 202 207Z','cast'))
    else:
        out.append(path(a['mouth'],'cast'))
    out.append(path(a['hair_front'],'dark'))
    out.append(path(a['hair_light'],'hair'))
    out.append(path(a['swept'],'hair'))
    out.append(hardware(*a['implant']))
    return out


def text(x,y,s,cls='label'):
    return '<text x="{}" y="{}" class="{}" fill="{}">{}</text>'.format(x,y,cls,A['ink'],escape(s))


def box(x,y,w,h,fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{A[fill]}"/>'


def plate(poses,title,subtitle,width):
    height=504
    header=f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" data-view="model-study">'
    head_css='<style>.title { font: 800 36px system-ui, sans-serif; letter-spacing: -0.5px; } .label { font: 720 12px system-ui, sans-serif; letter-spacing: 1.8px; }</style>'
    bases=[box(0,0,width,height,'paper'),box(26,69,width-52,2,'accent')]
    cells=[]; labels=[text(26,50,title,'title'),text(27,477,subtitle)]
    for i,(pose,tense,label) in enumerate(poses):
        x=26+376*i
        bases.append(box(x,90,360,360,'stage'))
        # Shared guide lines to compare eye level and chin; subtle and behind each cel.
        for y in (232,339):
            bases.append(box(x+9,y,342,1,'paper'))
        cells.append(group(head(pose,tense),id=('pose-{}-{}'.format(pose,'focused' if tense else 'calm')),
                           transform=f'translate({x} 88) scale(.99)'))
        labels.append(text(x+14,108,label))
    return '\n'.join([header,'<title>'+escape(title)+'</title>',
        '<desc>Original character study with shared visual anchors, on a neutral stage without bloom or scenery.</desc>',
        head_css, group(bases,data_plane='background',cls='zone'),
        group(cells,data_plane='subject'),group([],data_plane='foreground'),
        group(labels,cls='captions'),'</svg>',''])


if __name__=='__main__':
    root=Path(__file__).parent
    sheet=[('front',False,'01 / PRZÓD'),('three-quarter',False,'02 / TRZY CZWARTE'),('profile',False,'03 / PROFIL')]
    compare=[('three-quarter',False,'01 / SPOKÓJ'),('three-quarter',True,'02 / SKUPIENIE')]
    (root/'frame.svg').write_text(plate(sheet,'Nocna zmiana · karta postaci','NIEZATWIERDZONY SZKIC / BEZ TŁA I EFEKTÓW',1140),encoding='utf-8')
    (root/'expressions.svg').write_text(plate(compare,'Nocna zmiana · mimika','TO SAMO UJĘCIE / ZMIANA BRWI, POWIEK I UST',778),encoding='utf-8')
