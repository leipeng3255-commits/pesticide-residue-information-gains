"""Figures 1-4. Run redraw.py from the repository root."""
import csv
from fractions import Fraction
from io import BytesIO
from pathlib import Path

import matplotlib as mpl
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties, findfont
from PIL import Image, ImageCms

ROOT = Path(__file__).resolve().parents[1]
INPUTS = [
    'figure_revision_v25_delivery_20261015/source_data/figure1E.csv',
    'quantified_value_stress_20261009/PDP2023_baseline_signed_tipping.csv',
    'quantified_value_stress_20261009/PDP2024_baseline_signed_tipping.csv',
    'uk_rotation_transfer_v25_verified_20261015/tableS17b_intervals.csv',
    'dictionaries/EFSA_trace_dictionary.csv',
]
NAMES = {
    'B22':'Cyprodinil', 'AKG':'Fluopyram', 'B80':'Acetamiprid', 'B75':'Boscalid',
    '626':'Iprodione', 'B48':'Azoxystrobin', '930':'Bifenthrin', '597':'Cypermethrin',
    'B41':'Fenhexamid', 'B10':'Hexythiazox', '967':'Imidacloprid',
    '607':'Metalaxyl/mefenoxam', '170':'Methamidophos', '624':'Tetrahydrophthalimide',
}
NAVY, TEAL, COPPER, GREY, GRID = '#172F41','#00675F','#9C471B','#496174','#CDDBDC'
FONT = Path(findfont(FontProperties(family=['Arial','Liberation Sans','DejaVu Sans'])))
mpl.rcParams.update({'font.family':FontProperties(fname=FONT).get_name(), 'font.size':9,
                     'pdf.fonttype':42, 'axes.linewidth':.6,'axes.spines.top':False,
                     'axes.spines.right':False, 'xtick.direction':'out','ytick.direction':'out',
                     'svg.fonttype':'none','svg.hashsalt':'foodsurvey','text.color':NAVY,
                     'axes.labelcolor':NAVY,'xtick.color':NAVY,'ytick.color':NAVY})

def records(root, name):
    with (root/name).open(encoding='utf-8-sig',newline='') as src:
        return list(csv.DictReader(src))

def berries(src):
    years = []
    for name in INPUTS[1:3]:
        subset = [r for r in records(src,name) if r['commodity']=='BK' and r['form']=='FR']
        lookup = {r['analyte']:r for r in subset}
        assert len(subset)==len(lookup)
        years.append(lookup)
    assert set(years[0]) & set(years[1]) == set(NAMES)
    return years

def chart(height):
    fig=Figure(figsize=(160/25.4,height/25.4),dpi=150,facecolor='white')
    FigureCanvasAgg(fig)
    return fig

def panel(fig,box,xlim,ylim):
    ax=fig.add_axes(box,xlim=xlim,ylim=ylim)
    ax.spines[:].set_visible(False)
    ax.set_yticks([])
    ax.tick_params(axis='both',length=0,pad=5,labelsize=8.5)
    return ax

def write(fig,out,num):
    base = out / ('Fig'+str(num))
    fig.canvas.draw()
    bounds=fig.bbox
    for ax in fig.axes:
        for label in [*ax.texts,*ax.get_xticklabels(),ax.xaxis.label]:
            if not label.get_text():continue
            b=label.get_window_extent(fig.canvas.get_renderer())
            assert b.x0>=0 and b.y0>=0 and b.x1<=bounds.x1 and b.y1<=bounds.y1, (num,label.get_text(),b,bounds)
    fig.savefig(base.with_suffix('.svg'),metadata={'Date':None})
    fig.savefig(base.with_suffix('.pdf'),metadata={'CreationDate':None})
    buffer=BytesIO()
    fig.savefig(buffer,format='png',dpi=640,facecolor='white')
    im=Image.open(buffer).convert('RGB')
    icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    im.save(base.with_suffix('.tiff'),compression='tiff_lzw',dpi=(640,640),icc_profile=icc)
    im.thumbnail((1890,3000),Image.Resampling.LANCZOS)
    im.save(base.with_suffix('.png'),dpi=(300,300),icc_profile=icc)
    print(base.name,im.size)

def surveys(src,out):
    fig=chart(57)
    rows=records(src,INPUTS[0])
    assert [r['release'] for r in rows]==['PDP2023','PDP2024','EFSA2024V2']
    for col,(headline,scope,num,den,c) in enumerate([
            ('No detection in either group','All comparisons with complete records','both_all_nd','finite',GREY),
            ('Higher average identified','Comparisons with a detection','baseline_finite_signed','other_finite',TEAL)]):
        ax=panel(fig,[.176+col*.43,.16,.363,.565],(0,100),(-.48,2.48))
        ax.set_xticks([0,50,100],['0','50','100%'])
        ax.text(50,3.48,headline,ha='center',va='center',fontsize=9.9,weight='bold')
        ax.text(50,2.9,scope,ha='center',va='center',fontsize=8.2,color=GREY)
        for i,r in enumerate(rows):
            y=2-i
            assert int(r['both_all_nd'])+int(r['other_finite'])==int(r['finite'])
            a,b=int(r[num]),int(r[den])
            assert 0<a<b
            if not col:
                ax.text(-5,y,('US 2023','US 2024','Europe 2024')[i],ha='right',va='center',weight='bold')
            ax.barh(y,100,height=.69,color='#E3EBED')
            ax.barh(y,100*a/b,height=.69,color=c)
            ax.text(69 if col else 40,y,f'{a:,} of {b:,}  ({100*a/b:.1f}%)',
                    ha='center',va='center',color=NAVY if col else 'white',fontsize=8.2,weight='bold')
    write(fig,out,1)

def blackberries(src,out):
    fig=chart(119)
    years=berries(src)
    for col,yr in enumerate(years):
        ax=panel(fig,[.258+.38*col,.112,.348,.747],(-83,83),(-.55,13.55))
        ax.set_xticks([-60,-30,0,30,60],['60','30','0','30','60'])
        ax.text(0,15.56,str(2023+col),va='center',ha='center',fontsize=11,weight='bold')
        for x,lab,c in [(-42,'Imports higher',COPPER),(42,'US-grown higher',TEAL)]:
            ax.text(x,14.46,lab,ha='center',va='center',weight='bold',color=c,fontsize=8.6)
        for x in [-60,-30,0,30,60]:
            ax.axvline(x,color=GREY if not x else GRID,lw=.9 if not x else .42,zorder=0)
        for y in [8.5,11.5]:
            ax.axhline(y,xmin=-.68 if not col else 0,xmax=1.035 if not col else 1,clip_on=False,color=GRID,lw=.85)
        for i,(key,label) in enumerate(NAMES.items()):
            y=13-i
            r=yr[key]
            x=1000*float(r['baseline_margin_mg_kg'])*int(r['direction'])
            c=TEAL if x>0 else COPPER
            if not col:
                ax.text(-86,y,label,ha='right',va='center',fontsize=8.7)
            ax.plot([0,x],[y,y],color=c,lw=1.55)
            ax.plot(x,y,marker='o' if x>0 else 's',color=c,ms=4.4)
            ax.text(x+(5 if x>0 else -5),y,f'{abs(x):.2f}',va='center',
                    ha='left' if x>0 else 'right',fontsize=7.9,color=c,
                    bbox={'facecolor':'white','edgecolor':'none','pad':.25})
    fig.text(.61,.012,'Smallest possible difference between averages (µg/kg)',ha='center',fontsize=9)
    write(fig,out,2)

def span(ax,y,lo,hi,colour,offset=0):
    ax.plot([lo,hi],[y,y],color=colour,lw=2.25,solid_capstyle='butt')
    ax.plot([lo,hi],[y,y],color=colour,linestyle='none',marker='|',ms=10,mew=1.45)
    if offset:
        for x,side in [(lo,-1),(hi,1)]:
            ax.text(x+offset*side,y,format(abs(x),'.1f'),va='center',
                    ha='right' if side<0 else 'left',color=colour,fontsize=8.8,
                    bbox={'facecolor':'white','pad':.5,'edgecolor':'none'})

def range_axis(ax,ticks,left,right,top):
    ax.set_xticks(ticks,[str(abs(x)) for x in ticks])
    for x in ticks:
        ax.axvline(x,color=NAVY if not x else GRID,lw=1.05 if not x else .54,linestyle='--' if not x else '-',zorder=0)
    ax.text(0,top,left,va='center',ha='right',weight='bold',fontsize=9.1)
    ax.text(0,top,right,va='center',ha='left',weight='bold',fontsize=9.1)

def vegetables(src,out):
    data=records(src,INPUTS[3])
    fig=chart(98)
    ax=panel(fig,[.32,.155,.642,.726],(-11,22),(-.6,9.35))
    range_axis(ax,[-10,-5,0,5,10,15,20],'Imports higher     ','     UK-grown higher',10.2)
    for i,(unit,chem,label) in enumerate([('UK2021_GB_aubergine','chlorate','Chlorate in aubergines, 2021'),
                                          ('UK2024_GB_broccoli_development','spirotetramat (partial sum)','Spirotetramat (partial sum) in broccoli, 2024')]):
        top=7.9-i*4.98
        ax.text(-26.7,top+1.15,label,weight='bold',fontsize=10,va='center',
                bbox={'facecolor':'white','pad':1,'edgecolor':'none'})
        for j,delta in enumerate([0,5]):
            row,=[r for r in data if unit==r['unit'] and chem==r['chemical'] and float(r['stress_pct'])==delta]
            for k,(field,tag,c) in enumerate([('audited_summary','Detailed summary',GREY),('linked','Origins known',TEAL)]):
                y=top-2*j-.86*k
                lo,hi=[float(1000*Fraction(row[field+'_'+end+'_exact'])) for end in ['lower','upper']]
                span(ax,y,lo,hi,c)
                ax.text(-26.7,y,tag,ha='left',va='center',fontsize=8.7,color=c)
                ax.text(-12,y,'As reported' if not delta else 'Up to 5%',ha='right',va='center',fontsize=8.3)
                if abs(lo)<0.1:
                    ax.text(-.55,y,f'{abs(lo):.2f}',ha='right',va='center',color=GREY,fontsize=8.3)
    ax.set_xlabel('Difference between averages (µg/kg)',labelpad=5)
    write(fig,out,3)

def lettuce(src,out):
    case,=[r for r in records(src,INPUTS[4]) if r['trace']=='T3']
    assert (case['sampling_country'],case['matrix'],case['residue_definition'])==('PL','P0251020A','RF-0140-001-PPP')
    fig=chart(55)
    ax=panel(fig,[.24,.29,.73,.52],(-100,60),(-.5,1.5))
    range_axis(ax,[-80,-60,-40,-20,0,20,40,60],'Imports higher     ','     Polish-grown higher',1.9)
    for i,(key,lab,col) in enumerate([('a','National survey',TEAL),('b','Combined national\nand EU survey',COPPER)]):
        ax.text(-104,1-i,lab,ha='right',va='center',fontsize=9.2)
        span(ax,1-i,*[1000*float(case[key+'_difference_'+d]) for d in ['lower','upper']],col,offset=3)
    ax.set_xlabel('Difference in average dimethomorph concentration (µg/kg)',labelpad=5)
    write(fig,out,4)

def draw(src,out):
    out.mkdir(parents=True,exist_ok=True)
    for plot in [surveys,blackberries,vegetables,lettuce]:
        plot(src,out)

if __name__=='__main__':
    draw(ROOT/'data', ROOT/'build'/'paper'/'figures')
