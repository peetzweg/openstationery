"""Small test sheets that reproduce portions of the actual wall-size PDFs at 1:1."""
from engine import Canvas, OUT
from press import master, papers, pdf

# Centre of each clipping window as a fraction of the printed page.
SWATCHES=[
    ('relay','Relay','a1',.675,.109),
    ('section-21','Section 21','a1',.67,.113),
    ('day-drum','Day drum','a1',.48,.454),
    ('quicksilver','Quicksilver','a2',.273,.48),
]


# Clip at cell boundaries in the original 1000-unit drawing systems.
WRITING=[
    ('blueprint-21','Blueprint 21','a1',35+13*64,85,4*64,52),
    ('day-train','Day train','a1',54+6*912/14,117+2*1263/27,4*912/14,1263/27),
    ('weekend-index','Weekend index','a1',96+5*605/9,175,4*605/9,90),
    ('reservoir','Reservoir','a2',633,220+2*739/5,441,739/5),
]


def swatches(size,writing=False):
    from notes import STUDIES
    samples=WRITING if writing else SWATCHES
    w,h=papers()[size]
    mm=72/25.4
    W,H=w*mm,h*mm
    black='#151515'
    c=Canvas(('proof','Print samples','year','P',('ffffff',),'Test'),None,(W,H))
    m=12*mm
    c.text(m,m+22,'2027',30,black,'bold',tracking=-1.9)
    c.text(m+103,m+21,'Writing test   /   1:1' if writing else 'Wall calendars   /   1:1',14,black,'sans',tracking=-.4)
    c.text(W-m,m+21,size.upper(),10,black,'mono','right')
    pitch=(H-2*m-84)/4
    windows=[]
    y=m+51
    gap=(H-2*m-51-38-sum(papers()[sample[2]][0]*mm*sample[-1]/1000 for sample in WRITING))/3
    for i,(slug,title,paper,u,v,*dims) in enumerate(samples):
        if not writing:y=m+51+i*pitch
        c.text(m,y,f'{i+1:02}',8,black,'mono')
        c.text(m+24,y,title,11,black,'bold')
        c.text(W-m,y,paper.upper()+'    /    100%',8,black,'mono','right')
        if writing:
            scale=papers()[paper][0]*mm/1000
            width,height=(value*scale for value in dims)
            windows.append((m,H-y-8-height,width,height))
            c.rect(m,y+8,width,height,None,'#a1aabe',.45)
            y+=height+gap
        else:
            windows.append((m,H-y-pitch+19,W-2*m,pitch-27))
            c.rect(m,y+7,W-2*m,pitch-25,None,'#aaa9a1',.35)
    c.text(m,H-m-12,'Print at actual size. The rule should measure 50 mm.',9.4,black)
    c.text(m,H-m+1,'Try a weekend plan beside the sample notes. Compare your pen with a pencil.' if writing else
           'Check the fine lines and write a note in one of the first two samples.',8,black)
    c.line(W-m-50*mm,H-m-4,W-m,H-m-4,black,.7)
    for i in range(51):
        x=W-m-i*mm
        c.line(x,H-m-4,x,H-m-(14 if i%10==0 else 8),black,.63)
    doc=master(c,'original')
    page=doc.pages[0]
    page.contents_add(b"q\n",prepend=True)
    page.contents_add(b"\nQ\n")
    page.Resources.XObject=pdf.Dictionary()
    for i,((slug,title,paper,u,v,*dims),(x,y,width,height)) in enumerate(zip(samples,windows)):
        key=f'/Study{i}'
        source=OUT/'in-use.pdf' if writing else OUT/slug/'original'/f'{slug}-2027-original-{paper}.pdf'
        with pdf.open(source) as src:
            form=doc.copy_foreign(src.pages[2*STUDIES.index(slug) if writing else 0].as_form_xobject())
        pw,ph=map(float,list(form.BBox)[2:])
        page.Resources.XObject[key]=form
        if writing:
            dw,dh=(1000,1414) if pw<ph else (1414,1000)
            scale=min(pw/dw,ph/dh)
            X=x-(pw-dw*scale)/2-u*scale
            Y=y+height-(ph-dh*scale)/2-(dh-v)*scale
        else:
            X=x+width/2-u*pw
            Y=y+height/2-(1-v)*ph
        page.contents_add(f'q {x} {y} {width} {height} re W n 1 0 0 1 {X} {Y} cm {key} Do Q\n'.encode())
    doc.docinfo['/Title']='2027 / Actual size proof'
    name='writing' if writing else 'proof'
    doc.save(OUT/f'{name}-{size}.pdf')


INKS=[
    ('Carbon black','#111111'),('Blueprint','#073fce'),('Midnight','#162848'),('Pine','#006348'),
    ('Petrol','#006a79'),('Vermilion','#ce341f'),('Oxblood','#8c203a'),('Violet','#542995')
]


def ink_proof(stock):
    """The same calendar fragment printed eight ways on the customer's stock."""
    from series.forms import hatch
    mm=72/25.4
    W,H=(t*mm for t in papers()[stock])
    c=Canvas(('ink-proof','Ink proof','year','P',('ffffff',),'Test'),None,(W,H))
    m=13*mm
    black='#151515'
    white='#ffffff'
    c.text(m-1,m+20,'Peetzweg Stationery',26,black,'cooper-i',tracking=-.68)
    c.text(W-m,m+18,'2027   /   INK PROOF   /   '+stock.upper(),10,black,'mono','right')
    c.text(m,m+43,'Use your chosen stock. Check the fine lines, pale dots and reversed dates at actual size.',9,black)
    pitch=(H-2*m-90)/8
    for i,(name,ink) in enumerate(INKS):
        y=m+59+i*pitch
        c.line(m,y,W-m,y,'#babcbd',.46)
        c.text(m,y+23,name,13,ink,'bold',tracking=-.4)
        c.text(m,y+38,ink.upper(),9,black,'mono')
        for n,t in enumerate((1,.8,.6,.4,.2,.08)):
            c.rect(m+n*15,y+47,15,12,c.mix(white,ink,t))
        x=m+114
        cell=(W-2*m-114)/4
        for j,(day,dow) in enumerate([(30,'SAT'),(31,'SUN'),(1,'MON'),(2,'TUE')]):
            u=x+cell*j
            if j<2:c.rect(u,y+23,cell,38,c.mix(white,ink,.09))
            if j==2:
                c.rect(u,y+10,cell+10,13,ink)
                c.text(u+4,y+19,'02   FEBRUARY',8,white,'bold')
                c.rect(u,y+22,21,16,ink)
            if j==0:c.text(u+4,y+19,'01   JANUARY',8,ink,'bold')
            c.line(u,y+23,u+cell,y+23,ink,.77)
            c.line(u,y+23,u,y+61,ink,1.9 if j==2 else .5)
            c.text(u+5,y+35,day,12,white if j==2 else ink,'bold')
            c.text(u+cell-5,y+34,dow,8,ink,'mono','right')
            if j<2:hatch(c,u+28,y+26,cell-55,9,ink,3.8,.61)
            for q in range(2):
                for b in range(10):
                    c.circle(u+7+(cell-14)*b/9,y+44+10*q,.55,c.mix(white,ink,.53))
    c.text(m,H-m-10,'RGB values are for comparison. Ink and paper affect the final color.',8.8,black)
    c.text(m,H-m+3,'Print at 100%. The rule should measure 50 mm.',8.8,black)
    c.line(W-m-50*mm,H-m-4,W-m,H-m-4,black,.7)
    for i in range(51):
        x=W-m-i*mm
        c.line(x,H-m-4,x,H-m-(14 if i%10==0 else 8),black,.63)
    doc=master(c,'original')
    doc.docinfo['/Title']='Peetzweg Stationery / Ink Proof'
    doc.save(OUT/f'inks-{stock}.pdf')
