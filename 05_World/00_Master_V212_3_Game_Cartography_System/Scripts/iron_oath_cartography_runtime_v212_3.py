#!/usr/bin/env python3
import math
WORLD=(-8000.0,8000.0,-4500.0,4500.0)
CELL=125.0; COLS=128; ROWS=72
STATE={"UNKNOWN":0,"TRAVERSED":1,"SURVEYED":2,"CHARTED":3,"SHARED":4}
def world_to_uv(x,y): return ((x+8000.0)/16000.0,(4500.0-y)/9000.0)
def uv_to_world(u,v): return (-8000.0+u*16000.0,4500.0-v*9000.0)
def cell_of(x,y):
    c=max(0,min(COLS-1,int((x+8000.0)//CELL)))
    r=max(0,min(ROWS-1,int((4500.0-y)//CELL)))
    return r,c,r*COLS+c
class Knowledge:
    def __init__(self): self.cells=bytearray(ROWS*COLS); self.poi=set(); self.pins=[]
    def enter(self,x,y):
        r,c,i=cell_of(x,y); self.cells[i]=max(self.cells[i],STATE['TRAVERSED']); return r,c,i
    def survey(self,x,y):
        r,c,i=cell_of(x,y); self.cells[i]=max(self.cells[i],STATE['SURVEYED']); return r,c,i
    def discover_poi(self,poi_id): self.poi.add(poi_id)
    def add_pin(self,x,y,kind='personal_pin',note=''):
        if len(self.pins)>=64: raise ValueError('marker limit')
        self.pins.append({'type':kind,'x_m':round(x,2),'y_m':round(y,2),'note':note})
if __name__=='__main__':
    k=Knowledge()
    for p in [(-1990,2680),(-1900,2570),(-1780,2450),(-1650,2300),(-1500,2100)]: k.enter(*p)
    k.discover_poi('jungle_copper_mine_01')
    k.add_pin(-1990,2680,'resource_note','discovered mine entrance')
    print('traversed cells:',sum(1 for x in k.cells if x>=STATE['TRAVERSED']))
    print('known POIs:',sorted(k.poi))
    print('pins:',k.pins)
