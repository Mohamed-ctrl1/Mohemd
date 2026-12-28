#!/usr/bin/env python3
"""extract.py FILE.pdf|image projects/NAME   Save the text and page images of a source into projects/NAME/source/."""
import pathlib,shutil,sys
src=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])/"source"; out.mkdir(parents=True,exist_ok=True)
if src.suffix.lower()==".pdf":
    import pymupdf
    d=pymupdf.open(src); text=[]; scans=[]
    for i,p in enumerate(d,1):
        t=p.get_text(sort=True).strip(); text.append(f"--- page {i} ---\n{t}"); p.get_pixmap(dpi=130).save(out/f"page_{i:02}.png")
        if len(t)<40: scans.append(i)
    (out/"text.txt").write_text("\n\n".join(text),encoding="utf-8")
    print(f"{len(d)} pages -> {out}/text.txt and page_NN.png"); 
    if scans: print("little or no text on pages",scans,"(scanned): read their page_NN.png images instead")
else:
    shutil.copy(src,out/("page_01"+src.suffix.lower())); print("image saved in",out)
