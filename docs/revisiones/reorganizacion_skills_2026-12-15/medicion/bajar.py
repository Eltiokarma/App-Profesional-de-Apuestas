import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.makedirs('partes',exist_ok=True)
from api import get
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open('ids.json'))
def uno(i):
    p=f'partes/{i}.json'
    if os.path.exists(p): return i,'ya'
    for t in range(3):
        try:
            d=get(f'/analisis/cowork/{i}', timeout=300); json.dump(d,open(p,'w'),ensure_ascii=False); return i,'ok'
        except Exception as e: err=str(e)
    return i,err
with ThreadPoolExecutor(5) as ex:
    for n,(i,s) in enumerate(ex.map(uno, ids)):
        if s not in ('ok','ya') or n%50==0: print(n,i,s,flush=True)
print('fin')
