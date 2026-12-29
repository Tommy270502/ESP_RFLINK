"""check.py NETS.json NETLIST [ALLOTHER.nets ...]: this sheet's pins against KiCad's netlist"""
import json,re,sys
d=json.load(open(sys.argv[1])); s=open(sys.argv[2]).read(); nets={}
for b in re.split(r'\(net\s+\(code',s)[1:]: nets[re.search(r'\(name "([^"]*)"',b)[1]]={f'{r}.{p}' for r,p in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"',b)}
want={k:set(v) for k,v in d['rails']}; mine=set().union(*want.values()); bad=0
short={}
for k,v in nets.items(): short.setdefault(k.rsplit('/',1)[-1],set()).update(v)
for n,p in want.items():
    h=next((v for v in nets.values() if p<=v),set()) if n[0]=='~' else short.get(n,set())
    x=(h&mine) if n[0]!='~' else h
    if x!=p: bad+=1; print('DIFF',n,'missing',sorted(p-x)[:8],'extra',sorted(x-p)[:8])
for a,b in d.get('nc',[]):
    v=[k for k,q in nets.items() if f'{a}.{b}' in q]
    if v and not v[0].startswith('unconnected'): bad+=1; print('NC pin on a net',a,b,v)
print('nets checked',len(want),'pins',len(mine),'open',len(d.get('nc',[])),'BAD',bad)
