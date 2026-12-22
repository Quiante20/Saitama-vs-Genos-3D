from timing13 import build as stage13
import importlib,os
from pathlib import Path
folder14=os.getenv('UNIT14','step14,fault14,smoke14,mech14').split(',')
units=[importlib.import_module(n) for n in folder14 if n and Path(__file__).with_name(n+'.py').exists()]
def change(k,c):
    for mod in units:
        if hasattr(mod,k):c=getattr(mod,k)(c)
    return c
def build(t):return change('apply',stage13(t))
