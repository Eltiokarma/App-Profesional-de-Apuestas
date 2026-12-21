import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.makedirs('cuotas',exist_ok=True)
from api import get
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open('ids.json'))
ids=[i for i in ids if (json.load(open(f'partes/{i}.json')).get('ciego') or {}).get('elegido')]
print(len(ids),flush=True)
def uno(i):
    p=f'cuotas/{i}.json'
    if os.path.exists(p): return i,'ya'
    try:
        d=get(f'/cuotas/{i}/historial', timeout=300); json.dump(d,open(p,'w')); return i,'ok'
    except Exception as x: return i,str(x)
with ThreadPoolExecutor(4) as ex:
    for n,(i,s) in enumerate(ex.map(uno, ids)):
        if s not in ('ok','ya'): print(n,i,s,flush=True)
print('fin')
