#!/usr/bin/env python3
"""Offline catalog validation, import review, and package plan generation. Never executes package managers."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {'id','name','aliases','categories','platforms','kind','official_url','upstream_repository','packages','notes','source_types','review_status','privacy'}
PATTERNS = {'apt': r'[a-z0-9][a-z0-9+.-]+', 'winget': r'[A-Za-z0-9][A-Za-z0-9._-]+'}

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def normalize(s):
    return re.sub(r'[^a-z0-9]', '', s.casefold())

def require(condition, message):
    if not condition:
        raise ValueError(message)

PRIVACY_ENUMS = {'license': ['unknown', 'open-source', 'proprietary'], 'pricing': ['unknown', 'free', 'vendor-advertised-free', 'paid', 'freemium'], 'account': ['unknown', 'required', 'optional', 'not-required'], 'internet': ['unknown', 'required', 'activation-only', 'optional', 'not-required'], 'offline': ['unknown', 'full', 'partial', 'none'], 'telemetry': ['unknown', 'required', 'optional', 'none-documented'], 'self_hosting': ['unknown', 'supported', 'unsupported'], 'maintenance': ['unknown', 'active', 'legacy', 'discontinued']}

def validate_privacy(p, i):
    require(isinstance(p,dict) and set(p)==set(PRIVACY_ENUMS)|{'evidence','reviewed_on'}, f'Invalid privacy fields: {i}')
    for k, allowed in PRIVACY_ENUMS.items():
        require(p[k] in allowed, f'Invalid privacy value: {i}/{k}')
    evidence=p['evidence']; date=p['reviewed_on']
    require(isinstance(evidence,list) and len(evidence)==len(set(evidence)), f'Invalid evidence: {i}')
    for u in evidence:
        require(isinstance(u,str) and not any(c.isspace() for c in u), f'Invalid evidence URL: {i}')
        q=urlsplit(u); require(q.scheme=='https' and bool(q.hostname) and not q.username and not q.password, f'Invalid evidence URL: {i}')
    require(date is None or (isinstance(date,str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',date))), f'Invalid review date: {i}')
    require(not any(p[k]!='unknown' for k in PRIVACY_ENUMS) or (evidence and date), f'Missing evidence for privacy claim: {i}')

def validate(data, profiles=None):
    require(set(data)=={'schema_version','stage','entries'} and data['schema_version']==2 and data['stage']=='review-candidate', 'Invalid catalog envelope')
    require(isinstance(data['entries'],list) and bool(data['entries']), 'Missing entries')
    by_id, names, packages = {}, {}, {}
    for e in data['entries']:
        require(isinstance(e,dict) and set(e)==FIELDS, 'Unexpected or missing record fields')
        i=e['id']; require(isinstance(i,str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',i), 'Invalid ID')
        require(i not in by_id, f'Duplicate ID: {i}'); by_id[i]=e
        for key in ['name','kind','notes']:
            require(isinstance(e[key],str) and (key=='notes' or bool(e[key].strip())), f'Invalid {key}: {i}')
        for key in ['aliases','categories','platforms','source_types']:
            v=e[key]; require(isinstance(v,list) and all(isinstance(x,str) and x.strip() for x in v) and len(v)==len(set(v)) and (key=='aliases' or bool(v)), f'Invalid {key}: {i}')
        require(e['review_status']=='candidate', f'Unsupported review status: {i}')
        validate_privacy(e['privacy'], i)
        for label in [e['name'],*e['aliases']]:
            n=normalize(label); require(bool(n),f'Empty normalized name: {i}')
            require(n not in names or names[n]==i, f'Name/alias collision: {label}'); names[n]=i
        for k in ['official_url','upstream_repository']:
            u=e[k]
            if u is not None:
                require(isinstance(u,str) and not any(ch.isspace() for ch in u), f'Invalid URL: {i}')
                p=urlsplit(u); require(p.scheme=='https' and bool(p.hostname) and not p.username and not p.password, f'Invalid URL: {i}')
        require(isinstance(e['packages'],dict),f'Invalid package map: {i}')
        for m, ids in e['packages'].items():
            require(m in PATTERNS and isinstance(ids,list) and bool(ids), f'Invalid package mapping: {i}')
            for pkg in ids:
                require(isinstance(pkg,str) and re.fullmatch(PATTERNS[m],pkg), f'Invalid package ID: {i}')
                key=(m,pkg.casefold()); require(key not in packages, f'Duplicate package ID: {m}/{pkg}'); packages[key]=i
    if profiles is not None:
        require(set(profiles)=={'schema_version','profiles'} and profiles['schema_version']==1 and isinstance(profiles['profiles'],dict), 'Invalid profiles envelope')
        for name,p in profiles['profiles'].items():
            require(re.fullmatch(r'[a-z0-9-]+',name) and set(p)=={'manager','ids'} and p['manager'] in PATTERNS, f'Invalid profile: {name}')
            require(isinstance(p['ids'],list) and bool(p['ids']) and len(set(p['ids']))==len(p['ids']), f'Duplicate or empty profile: {name}')
            for i in p['ids']:
                require(i in by_id and p['manager'] in by_id[i]['packages'], f'Invalid profile reference: {name}/{i}')
    return by_id

def plan(data,profiles,selected):
    by_id=validate(data,profiles); pp=profiles['profiles']
    require(bool(selected) and all(x in pp for x in selected),'Unknown or empty profile selection')
    managers={pp[x]['manager'] for x in selected}; require(len(managers)==1,'Cannot mix package managers')
    m=managers.pop(); refs=[i for p in selected for i in pp[p]['ids']]; unique=list(dict.fromkeys(refs))
    pkgs=list(dict.fromkeys(pkg for i in unique for pkg in by_id[i]['packages'][m]))
    return {'manager':m,'profiles':selected,'application_ids':unique,'duplicate_references_removed':len(refs)-len(unique),'packages':pkgs,'status':'candidate; target preflight required', 'validation_commands': ['apt-get -s install '+ ' '.join(pkgs)] if m=='apt' else ['winget show --id '+p+' --exact --source winget' for p in pkgs]}

def compare(base,incoming):
    existing=validate(base); validate(incoming)
    report=[]
    for e in incoming['entries']:
        matches={}
        n={normalize(x) for x in [e['name'],*e['aliases']]}
        for i,b in existing.items():
            reasons=[]
            if i==e['id']: reasons.append('id')
            if n & {normalize(x) for x in [b['name'],*b['aliases']]}: reasons.append('name/alias')
            for k in ['official_url','upstream_repository']:
                if e[k] and b[k] and e[k].rstrip('/')==b[k].rstrip('/'): reasons.append(k)
            for m,pkgs in e['packages'].items():
                if {p.casefold() for p in pkgs} & {p.casefold() for p in b['packages'].get(m,[])}: reasons.append(m+' package')
            if reasons: matches[i]=reasons
        report.append({'incoming_id':e['id'],'decision':'manual-review' if matches else 'new-candidate','matches':matches})
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--catalog',type=Path,default=ROOT/'catalog/master.json'); p.add_argument('--profiles',type=Path,default=ROOT/'profiles/candidate-profiles.json')
    sub=p.add_subparsers(dest='command',required=True); sub.add_parser('validate'); a=sub.add_parser('plan'); a.add_argument('selected',nargs='+'); a=sub.add_parser('compare'); a.add_argument('incoming',type=Path)
    args=p.parse_args()
    try:
        data=load(args.catalog); profiles=load(args.profiles)
        if args.command=='validate':
            validate(data,profiles); print(f'PASS: {len(data["entries"])} records; {len(profiles["profiles"])} profiles')
        elif args.command=='plan': print(json.dumps(plan(data,profiles,args.selected),indent=2))
        else: print(json.dumps(compare(data,load(args.incoming)),indent=2))
    except (ValueError,KeyError,TypeError,OSError) as exc: p.exit(1,f'FAIL: {exc}\n')

if __name__=='__main__': main()
