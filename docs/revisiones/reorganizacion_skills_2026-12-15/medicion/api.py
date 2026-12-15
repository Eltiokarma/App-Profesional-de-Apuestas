import os, requests, json, sys
B=os.environ["SAD_API_BASE"]; H={"Authorization":"Bearer "+os.environ["SAD_TOKEN_COWORK"]}
def get(p, **kw):
    r=requests.get(B+p, headers=H, timeout=kw.pop("timeout",300), params=kw or None)
    r.raise_for_status(); return r.json()
