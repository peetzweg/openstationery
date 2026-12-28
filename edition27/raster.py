"""Optional raster delivery for a printer that explicitly requests a TIFF."""
import argparse
from pathlib import Path
import subprocess
from PIL import Image
import pikepdf as pdf

def raster(source,ppi,page=1):
    with pdf.open(source) as doc:
        if not (1<=page<=len(doc.pages)):
            raise ValueError(f'Choose a page from 1 to {len(doc.pages)}')
        w,h=map(float,list(doc.pages[page-1].MediaBox)[2:])
    if ppi<=0 or w*h*(ppi/72)**2*4>=2**32:
        raise ValueError('This image exceeds the classic TIFF limit. Use a smaller sheet, reduce PPI or keep the PDF.')
    base=source.with_name(f'{source.stem}-p{page:02}-{ppi}ppi')
    subprocess.run(['pdftoppm','-singlefile','-f',str(page),'-r',str(ppi),'-tiff',
                    '-tiffcompression','deflate',str(source),str(base)],check=True)
    # This file was just created locally from a known physical area.
    Image.MAX_IMAGE_PIXELS=int((w*ppi/72+2)*(h*ppi/72+2))
    with Image.open(str(base)+'.tif') as image:
        assert all(abs(n-ppi)<.01 for n in image.info['dpi'])
        assert all(abs(actual-pt*ppi/72)<=1 for pt,actual in zip((w,h),image.size))
        print(image.filename,image.size,ppi,'ppi')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    parser.add_argument('--ppi',type=int,default=600)
    parser.add_argument('--page',type=int,default=1)
    args=parser.parse_args()
    raster(args.source,args.ppi,args.page)
