# IronOath V212 world <-> map transform
XMIN,XMAX,YMIN,YMAX=-8000.0,8000.0,-4500.0,4500.0
def world_to_uv(x,y): return ((x-XMIN)/(XMAX-XMIN),(YMAX-y)/(YMAX-YMIN))
def uv_to_world(u,v): return (XMIN+u*(XMAX-XMIN),YMAX-v*(YMAX-YMIN))
def world_to_sector(x,y):
    c=max(0,min(31,int((x-XMIN)//500.0)))
    r=max(0,min(17,int((YMAX-y)//500.0)))
    return f"S{r:02d}_{c:02d}"
