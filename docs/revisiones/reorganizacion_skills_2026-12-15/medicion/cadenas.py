import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.makedirs('cadenas',exist_ok=True)
from api import get
from concurrent.futures import ThreadPoolExecutor
m=json.load(open('marcas.json')); ids=json.load(open('ids.json'))
eq=sorted({f['local']['id'] for k,f in m['fixtures'].items() if k in ids}|{f['visitante']['id'] for k,f in m['fixtures'].items() if k in ids})
print(len(eq),flush=True)
def uno(e):
    p=f'cadenas/{e}.json'
    if os.path.exists(p): return e,'ya'
    for t in range(3):
        try:
            d=get(f'/equipos/{e}/cadena', limit=30, timeout=300); json.dump(d,open(p,'w'),ensure_ascii=False); return e,'ok'
        except Exception as x: err=str(x)
    return e,err
with ThreadPoolExecutor(2) as ex:
    for n,(e,s) in enumerate(ex.map(uno, eq)):
        if s not in ('ok','ya') or n%50==0: print(n,e,s,flush=True)
print('fin')
