import sys,pymupdf
d=pymupdf.open(sys.argv[1]);S=sys.argv[2]
for i in map(int,sys.argv[3].split(',')): d[i].get_pixmap(dpi=int(sys.argv[4]) if len(sys.argv)>4 else 85).save(f'{S}/p{i:02d}.png')
