"""Check published experiment artifacts and render the final PDF for inspection."""
from pathlib import Path
import sys,csv,json,re
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'.deps'))
import numpy as np
def main():
    with (ROOT/'results/metrics.csv').open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==1326
    for r in rows:
        name=f"{r['dataset']}_s{r['seed']}_q{r['bits']}_snr{r['snr']}_loss{r['loss']}_{r['policy']}.npz"
        z=np.load(ROOT/'results'/name);k=int(r['tokens'])
        assert abs(float(r['accuracy'])-np.mean(z['pred'][:,k]==z['target']))<1e-12
        for route in z['routes']: assert len(set(route))==12
    print('Verified all 1326 saved prediction accuracies and route uniqueness.')
    # PDF render checks require an optional inspection dependency.
    import pymupdf
    from PIL import Image,ImageOps,ImageDraw
    pdf=ROOT/'paper/main.pdf'
    if not pdf.exists():pdf=ROOT/'token_communication.pdf'
    doc=pymupdf.open(pdf);pages=[];report=[]
    folder=ROOT/'tmp/pdf_review';folder.mkdir(parents=True,exist_ok=True)
    for i,p in enumerate(doc):
        text=p.get_text();assert chr(65533) not in text
        assert len(text)>200
        assert not re.search(r'\[\?\]|\?\?',text)
        pix=p.get_pixmap(matrix=pymupdf.Matrix(1.1,1.1));pix.save(str(folder/f'page{i+1}.png'))
        im=Image.open(folder/f'page{i+1}.png').convert('RGB');im.thumbnail((306,396));pages.append(im)
        report.append(dict(page=i+1,characters=len(text),starts_appendix='A. Complete Experimental Results' in text,contains_references='References' in text))
    sheet=Image.new('RGB',(306*5,420*((len(pages)+4)//5)),'#dddddd');draw=ImageDraw.Draw(sheet)
    for i,im in enumerate(pages):
        pos=(306*(i%5),420*(i//5));sheet.paste(im,(pos[0],pos[1]+20));draw.text(pos,str(i+1),fill='black')
    sheet.save(folder/'contact_sheet.png')
    (ROOT/'results/pdf_validation.json').write_text(json.dumps(dict(pages=len(doc),page_details=report),indent=2))
    print('PDF pages:',len(doc),'No missing replacement glyphs or unresolved reference markers.')
if __name__=='__main__':main()
