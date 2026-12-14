"""Design the print edition from complete Cycles images, original photo and survey."""
from pathlib import Path
import io,json,math
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit,ImageReader
import fitz
from album import DATA,ROOT,load,readings
F=Path('/usr/share/fonts/truetype/liberation')
for k,file in [('r','Sans-Regular'),('b','Sans-Bold'),('g','Serif-Regular')]:
    pdfmetrics.registerFont(TTFont(k,str(F/('Liberation'+file+'.ttf'))))
W,H=landscape(A4)
ink='#142F36';teal='#007468';off='#FCFBF7';mid='#465D5D';rust='#A34820';gold='#F4CA8F';line='#C9D6D2'
def text(x,y,t,font='r',sz=10,color=ink,align='left'):
    c.setFillColor(HexColor(color));c.setFont(font,sz)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,H-y,t)
def body(x,y,w,t,sz=11.25,lh=16):
    for s in simpleSplit(t,'r',sz,w):
        text(x,y,s,'r',sz,mid)
        y+=lh
    return y
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def view(page,side='apres'):
    return next((ROOT/side).glob('%02d-*.png'%page))
def picture(f,x,y,w,h):
    a,b=ImageReader(str(f)).getSize()
    r=min(w/a,h/b)
    c.drawImage(str(f),x+(w-a*r)/2,H-y-(h+b*r)/2,a*r,b*r,mask='auto')
def label(x,y,t,color=rust):text(x,y,t.upper(),'b',8.15,color)
def begin(book,title,chapter):
    global folio
    folio+=1
    titles.append(title)
    rect(0,0,W,H,off)
    label(32,26,book)
    text(W-32,26,'MONT-SAINT-MICHEL     /     ABBEY CHURCH','r',8,mid,'right')
    text(32,65,title,'g',27)
    rect(32,H-35,W-64,.7,line)
    text(32,H-18,'THE CHOIR PINNACLES     /     '+chapter.upper(),'b',7.7,mid)
    text(W-32,H-18,'%02d'%folio,'b',9,teal,'right')
def pair(num,title,chap,legend,explain):
    begin('View %02d     /     '%num+chap,title,chap)
    u=(W-79)/2
    tall=num in (2,4,11,6)
    h=377 if tall else min(340,u*load(view(num).with_suffix('.json'))['taille'][1]/load(view(num).with_suffix('.json'))['taille'][0])
    y=94
    for i,side in enumerate(('avant','apres')):
        x=32+i*(u+15)
        label(x,y,('Before','Revised')[i],(rust,teal)[i])
        rect(x,y+8,u,h,'#E9ECE7')
        picture(view(num,side),x,y+8,u,h)
    base=y+30+h
    if h<310:
        base+=8
        text(32,base,legend,'g',18)
        assert body(32,base+24,W-90,explain,11.3,16)<560
    else:
        label(32,base,legend,teal)
        assert body(32,base+17,W-68,explain,10.25,13)<565
    c.showPage()

def report():
    global c,folio,titles
    titles=[];folio=1
    store=io.BytesIO();c=canvas.Canvas(store,pagesize=(W,H),pageCompression=1)
    axes,stats=readings()
    ops=load(DATA/'operations.json')
    rect(0,0,W,H,ink)
    label(34,32,'Mont-Saint-Michel    /    Abbey church',gold)
    text(34,80,'The choir pinnacles','g',39,off)
    text(35,107,'A measured reconstruction of the stonework around the flying buttresses','r',13,off)
    titles.append('The choir pinnacles')
    picture(view(14),34,129,523,333)
    text(579,168,'40','g',40,gold)
    text(580,187,'principal pinnacles','r',12,off)
    text(579,246,'45','g',40,gold)
    text(580,265,'smaller buttress pinnacles','r',12,off)
    text(579,324,'14','g',40,gold)
    text(580,343,'matched camera positions','r',12,off)
    text(579,405,'7.0 to 2.5 cm','g',24,gold)
    text(580,425,'Median radial difference','r',11,off)
    text(580,441,'from the 2022 survey','r',11,off)
    label(34,488,'The chapel terrace    /    View 14',gold)
    text(34,509,'Four pinnacles on the eastern rim, seen from the terrace. The camera follows the photograph supplied for this study.','r',10.8,off)
    text(34,565,'LA TRAVERSÉE DU MONT-SAINT-MICHEL    /    BLENDER 4.5 LTS','b',8,gold)
    text(W-34,565,'SCENE    '+ops['sha256'][:16],'r',8,gold,'right')
    c.showPage()
    begin('View 13    /    South elevation','Following the silhouette from the crossing','Photographic alignment')
    u=(W-79)/2
    for i,f in enumerate([ROOT/'Chevet.jpg',view(13)]):
        x=32+i*(u+15)
        label(x,98,['Photograph    /    AlSepPhoenix, CC BY 4.0','Revised    /    Cycles'][i],rust if not i else teal)
        picture(f,x,107,u,u*851/1280)
    text(32,399,'How to read the skyline','g',18)
    body(32,422,u,'Start at the tall pinnacle by the staircase. Three rows of projecting leaves interrupt the taper. Follow the smaller shafts down to the right, where they silhouette against the sky.')
    body(32,501,u,'The photograph shows more scattered lichen, warmer light and a different appearance to the glass and roof behind the pinnacles.',10.3,14)
    text(32+u+15,399,'Camera fit','g',18)
    body(32+u+15,422,u,'Sixteen manually selected tip positions on the earlier scene give a median fitting residual of 0.83 pixels at 1,280 × 851. Some tips overlap. These same points set the camera, so the residual cannot validate the geometry independently.')
    text(32+u+15,525,'The interactive viewer lets you slide between these two images.','r',10,teal)
    c.showPage()
    pair(2,'Five faces above the Escalier de Dentelle','Stair tower','E03   /   Measured across the taper',
         'Five corner shafts alternate with five smaller finials centred on the gables. The second set rises about 31 cm higher. A moulded transition joins the new crown to the existing stair tower.')
    pair(6,'The tip resolves into stone leaves','Detail','E03   /   Terminal flower',
         'A narrow neck, flaring lobes and a closed bud replace the cap. The visible rows of crockets are about 1.20 m apart. The number of faces and the spacing follow the survey. The carved leaf edges are interpretations.')
    pair(14,'Four pinnacles above the chapel terrace','Eastern terrace','A lower springing point for the gables',
         'The old horizontal ledges cut across the shafts. The revised gables rise from near the rail, with a narrow return on each corner. The hooks now have projecting leaves and dark recesses. Two pierced motifs span each of the three central bays. The 69 motifs around the terrace use the same construction.')
    pair(11,'The profile of a crocket','Carved granite','R07   /   Looking along the stone edge',
         'The stone rolls out from the corner, then folds into small lobes. Shallow joints interrupt the slope. The grey granite keeps the texture maps of the adjacent buttresses, with more ochre on the exposed surfaces.')
    pair(12,'The two low heads on the north side','Northern chapels','R09 and R10 remain uncertain',
         'At these two positions, the survey reaches about 94.38 m instead of the repeated 96.32 m tip in the earlier file. The ends have separate high points and the last pier has an elongated plan. This reconstruction follows the 2022 surface. The date and present condition of the stonework are unconfirmed.')
    pair(8,'Two higher pinnacles on the north buttresses','North elevation','E09 and E10 carry a second, smaller pinnacle',
         'The two smaller outboard tips reach 105.30 and 105.37 m in the survey. In the earlier model they both rose to 103.14 m. Their local profiles now follow separate courses. At a few angles a ray barely clears a projecting ornament and reaches the face far behind it.')
    begin('The survey    /    Two sampling grids','How closely do the surfaces agree?','Measurements')
    body(32,99,742,'For each section, 48 directions start from the same fitted axis. Each measurement compares the outermost radius of stone with the 2022 survey. The first grid uses a 10 cm height interval. The second shifts up 5 cm and turns 3.75°.',11.5,16)
    for j,(name,key) in enumerate([('Median difference','median'),('90th percentile','p90'),('Over 10 cm','over10cm')]):
        x=32+263*j
        rect(x,147,248,107,'#E8EEEA')
        label(x+12,170,name,ink)
        for i,n in enumerate(stats[key]):
            s=f'{n:,.0f}' if j==2 else f'{100*n:.1f} cm'
            text(x+12,202+30*i,['Before','Revised'][i],'r',10,mid)
            text(x+222,202+30*i,s,'g',21,[rust,teal][i],'right')
    text(32,290,'One fixed axis for both scenes','g',19)
    body(32,315,355,f"Both grids together retain {stats['total']:,} directions where the survey and both models return a surface. The median decreases on each of the 40 principal pinnacles, on both grids.")
    body(32,401,355,f"{stats['smaller']:,} differences shrink and {stats['larger']:,} grow. The largest remaining difference is {100*stats['maximum'][1]:.1f} cm near the outer projections of E09. The detailed tables also report directions with missing returns.")
    text(434,290,'What the results can establish','g',19)
    body(434,315,362,'Both grids compare the model against the survey used to construct it. They measure the fit of these surfaces. Their results cannot establish a surveying tolerance for the abbey.')
    body(434,401,362,'The first grid is available in the interactive viewer. Select a marker on the plan and move the height slider. The next plate compares six horizontal slices at a common scale within each pair.')
    label(32,535,'All dimensions use the coordinate system of the Blender project.',teal)
    c.showPage()
    # Insert the vector plate without rasterising its labels.
    folio+=1
    titles.append('Six horizontal sections')
    begin('Register    /    First grid','Forty principal pinnacles','Register')
    body(32,96,765,'Heights are in project metres. Before and revised columns show median absolute radial differences in centimetres on the first grid. M03a and M03b flank the stair landing. Each ID also appears in the interactive plan.',10.5,14)
    ids=sorted(axes)
    for j in range(2):
        x=32+397*j
        for h,name in enumerate(['ID','TIP HEIGHT','BEFORE','REVISED','RAYS']):
            text(x+[4,123,209,289,370][h],145,name,'b',8,mid,'right'if h else 'left')
        for i,k in enumerate(ids[20*j:20*j+20]):
            d=axes[k];y=164+i*19.4
            if i%2==0:rect(x,y-13,379,18.9,'#EBEFEB')
            for h,val in enumerate([{'M03-1':'M03a','M03+1':'M03b'}.get(k,k),f"{d['z']:.2f}",*[f'{v:.1f}' for v in d['median']],f"{d['N']:,}"]):
                text(x+[4,123,209,289,370][h],y,val,'b' if h in [0,3]else'r',9.7,[ink,ink,rust,teal,mid][h],'right'if h else 'left')
    c.showPage()
    begin('Delivery     /     Sources and limitations','Inspecting the stonework in Blender','Sources')
    picture(view(7),32,90,370,266)
    label(32,380,'View 07   /   East end of the abbey')
    body(32,407,369,'The supplied photographs guide the choice of viewpoints, the spacing of the crockets and the reading of the carved gables. The historic print records earlier losses. Modern silhouettes take precedence where visible.',10.6,15)
    body(32,497,369,'The leaf profiles, exact tooling, joints and colour of individual stones remain interpretations. Fine details may soften in the denoised previews.',10.6,15)
    x=435
    for title,y,msg in [('Full scene',100,'Traverse-Pinacles.blend preserves the 1,721-frame walk, lighting and 337 packed images. At frame 398, select a camera in Abbaye • vues des pinacles.'),
                        ('Isolated study',218,'Etude-Pinacles.blend contains the crowns, rail, flying buttresses and supports. It uses neutral studio lighting. Hide collection 03 to isolate the crowns and rail.'),
                        ('Sources',342,'Drones-Center for the Centre des monuments nationaux, 2022. Surface transformed, measured and reinterpreted under CC BY 4.0. South photograph by AlSepPhoenix, Wikimedia Commons, CC BY 4.0. Model credits accompany the archive.')]:
        text(x,y,title,'g',19)
        body(x,y+21,364,msg,10.8,15)
    for y,label0,url in [(463,'Drones-Center survey','https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59'),(485,'South photograph','https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Chevet.jpg'),(507,'Creative Commons Attribution 4.0','https://creativecommons.org/licenses/by/4.0/')]:
        text(x,y,label0,'b',10.2,teal)
        c.linkURL(url,(x,H-y-3,x+235,H-y+11),relative=0)
    c.showPage()
    c.save()
    with fitz.open(stream=store.getvalue(),filetype='pdf') as doc,fitz.open(ROOT/'Sections.pdf') as sheet:
        doc.insert_pdf(sheet,start_at=9)
        assert len(doc)==len(titles)
        doc.set_toc([[1,name,i+1] for i,name in enumerate(titles)])
        doc.set_metadata(dict(title='Mont-Saint-Michel | The choir pinnacles',author='La Traversée du Mont-Saint-Michel'))
        doc.save(ROOT/'Pinnacles.pdf',deflate=True,garbage=4)
if __name__=='__main__':report()
