"""Cartons transparents et fondus des films du Mont-Saint-Michel. Exécution sur macOS."""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

FONT_DIRS = (Path('/System/Library/Fonts/Supplemental'), Path('/System/Library/Fonts'))
INK = '#fbf7eb'
MUTED = '#ede8d9'
GOLD = '#f4d59f'
FILMS = {'lent': ('Sous-le-choeur', 84), 'drone': ('Vol-sacre', 60)}


def font_path(name):
    for root in FONT_DIRS:
        p = root/name
        if p.is_file():
            return str(p)
    raise FileNotFoundError(name)


def font(design, height, reference_size, index=0):
    return ImageFont.truetype(font_path(design), max(8, round(reference_size*height/1080)), index=index)


def tracked(draw, x, baseline, text, face, fill, spacing, centered=False):
    lengths = [face.getlength(c) for c in text]
    width = sum(lengths) + max(len(lengths)-1, 0)*spacing
    if centered:
        x -= width/2
    for c, length in zip(text, lengths):
        draw.text((x,baseline), c, font=face, fill=fill, anchor='ls')
        x += length+spacing


def smooth(x):
    x = max(0., min(1., x))
    return x*x*(3.-2.*x)


def lower_shade(size, last, centered):
    w,h=size
    # La transition s'efface sur le granit sans tracer de bande horizontale.
    start = .62 if last else .59
    row = Image.new('L', (1, h))
    row.putdata([round((170 if last else 144)*smooth((y/h-start)/(.96-start))) for y in range(h)])
    mask=row.resize(size)
    if not centered:
        import PIL.ImageChops as ops
        cols=Image.new('L',(w,1))
        cols.putdata([round(255*(1-.88*smooth((x/w-.42)/.53))) for x in range(w)])
        mask=ops.multiply(mask, cols.resize(size))
    shade=Image.new('RGBA',size,(12,16,15,0))
    shade.putalpha(mask)
    return shade


def panel(size, film, last):
    w,h=size
    if not 1.74 < w/h < 1.82:
        raise ValueError('Utiliser un cadre 16:9.')
    if film == "drone" and last:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"Edition-ambiances"))
        from edition_ambiances import end_card
        return end_card(size)
    centered = film=='drone' and not last
    background=lower_shade(size,last,centered)
    words=Image.new('RGBA',size)
    draw=ImageDraw.Draw(words)
    serif='Baskerville.ttc';sans='Avenir Next.ttc'
    x=w*.065
    if not last and film=='lent':
        tracked(draw,x,.747*h,'MONT-SAINT-MICHEL',font(sans,h,23,2),GOLD,.003*h)
        draw.text((x,.845*h),'Sous le chœur',font=font(serif,h,93),fill=INK,anchor='ls')
    elif not last:
        tracked(draw,w*.50,.717*h,'MONT-SAINT-MICHEL',font(sans,h,22,2),GOLD,.004*h,True)
        tracked(draw,w*.50,.842*h,'VOL SACRÉ',font(serif,h,115),INK,.011*h,True)
    elif film=='lent':
        caption='La crypte des Gros Piliers soutient le chœur.'
        draw.text((x,.837*h),caption,font=font(serif,h,54),fill=INK,anchor='ls')
        draw.text((x,.890*h),'Drones-Center  ·  © IGN  ·  © les contributeurs d’OpenStreetMap  ·  Poly Haven',
                  font=font(sans,h,19,5),fill=MUTED,anchor='ls')
        draw.text((x,.920*h),'Sources et licences dans Credits.md',
                  font=font(sans,h,19,5),fill=MUTED,anchor='ls')
    blur=words.getchannel('A').filter(ImageFilter.GaussianBlur(max(1.,h*.0019)))
    dark=Image.new('RGBA',size,(9,12,10,0));dark.putalpha(blur.point(lambda p: round(p*.73)))
    background.alpha_composite(dark,dest=(0,round(.0018*h)))
    background.alpha_composite(words)
    return background


def filters(film, duration, fps):
    # Le premier flux vidéo est le film, les flux 1 et 2 sont les PNG bouclés.
    if film=='lent':
        intro_start, opening, outro = .72, 6.75, 4.
    else:
        intro_start, opening, outro = .54, 4.70, 5.25
    start=duration-outro
    return (
        f'[0:v]setpts=PTS-STARTPTS[base];\n'
        f'[1:v]setpts=PTS-STARTPTS,format=rgba,fade=t=in:st={intro_start:.3f}:d=0.72:alpha=1,'
        f'fade=t=out:st={opening-.65:.3f}:d=0.65:alpha=1[title];\n'
        f'[2:v]setpts=PTS-STARTPTS,format=rgba,fade=t=in:st={start:.3f}:d=0.48:alpha=1[endtitle];\n'
        f'[base][title]overlay=format=auto:enable=\'between(t,{intro_start:.3f},{opening:.3f})\':shortest=1[first];\n'
        f'[first][endtitle]overlay=format=auto:enable=\'gte(t,{start:.3f})\':shortest=1,'
        'format=yuv420p[v]\n'
    )


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sortie',type=Path)
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--height',type=int)
    parser.add_argument('--fps',type=int,default=24)
    parser.add_argument('--epique',type=float,default=60.)
    parser.add_argument('--doux',type=float,default=84.)
    parser.add_argument('--apercus',type=Path,help='Dossier docs/images du dépôt ou ancien dossier Traverse avec Atelier/ et Vues/.')
    args=parser.parse_args()
    if args.width<320:parser.error('Largeur minimale de 320 pixels.')
    size=(args.width,args.height or round(args.width*9/16))
    target=args.sortie/f'{size[0]}x{size[1]}'
    target.mkdir(exist_ok=True,parents=True)
    plate=[]
    for film,(name,_) in FILMS.items():
        duration=args.doux if film=='lent' else args.epique
        for last in (False,True):
            layer=panel(size,film,last)
            stem=f'{name}-{"fin" if last else "titre"}'
            if film == "drone" and last:
                stem = "Vol-sacre-ambiances-fin"
            layer.save(target/(stem+'.png'),compress_level=6)
            if args.apercus:
                shot=(args.apercus/'Atelier'/'Rives.jpg' if not last else
                      args.apercus/'Vues'/('F05.jpg' if film=='lent' else 'Sanctuaire.jpg'))
                if not shot.is_file():
                    preview = ('baie-1280.webp' if not last else
                               'sous-le-choeur-1080.webp' if film == 'lent' else 'vol-sacre-1080.webp')
                    shot = args.apercus/preview
                with Image.open(shot)as pic:
                    sample=ImageOps.fit(pic.convert('RGB'),size).convert('RGBA')
                sample.alpha_composite(layer)
                sample.thumbnail((810,456),Image.Resampling.LANCZOS)
                plate.append(sample.convert('RGB'))
        (target/(name+'.ffgraph')).write_text(filters(film,duration,args.fps))
    if plate:
        mw,mh=plate[0].size
        grid=Image.new('RGB',(2*mw,2*mh))
        for i,im in enumerate(plate):grid.paste(im,((i%2)*mw,(i//2)*mh))
        grid.save(target/'Apercu-titres.jpg',quality=88)
    print(target)


if __name__=='__main__':
    main()
