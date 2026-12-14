"""Local reference, not a replacement for the project's analyzer."""
from pathlib import Path
import json
from collections import defaultdict
from kiwipiepy import Kiwi
BASE=Path(__file__).resolve().parents[2]/'data/emotions/maeum_v1'
def read(name):return json.loads((BASE/(name+'.json')).read_text(encoding='utf8'))
class Detector:
 def __init__(self,kiwi=None):
    self.k=kiwi if kiwi is not None else Kiwi()
    self.idx=defaultdict(list)
    self.lex=read('lexicon')
    self.rules=read('rules')
    for a in self.lex['entries']:
        t=list(self.k.tokenize(a['term']))
        if a['kind']!='noun':
            while t and t[-1].tag in ('EF','EC','EP'):t.pop()
        if not t:raise ValueError(a)
        seq=[self.key(x) for x in t]
        self.idx[seq[0]].append((seq,a))
        if a['kind']=='predicate' and a['term'].endswith('하다'):
            root=a['term'][:-2]
            for prefix in ['N','XR']:
                alt=[(root,prefix),('하','X')]
                if alt!=seq:self.idx[alt[0]].append((alt,a))
            for tag in ['VA','VV']:
                alt=[(root+'하',tag)]
                if alt!=seq:self.idx[alt[0]].append((alt,a))
    for lst in self.idx.values():lst.sort(key=lambda x:-len(x[0]))
 @staticmethod
 def key(x):
    pos=x.tag.split('-')[0]
    if pos in ('NNP','NNG'):pos='N'
    if pos in ('XSA','XSV') or (x.form in ('하','되') and pos=='VV'):pos='X'
    if x.form=='아무것' and pos=='NP':pos='N'
    if pos.startswith('J') and x.form in ('가','이','을','를'):return ('@',pos)
    return (x.form,pos)
 def analyze(self,s):
    ts=self.k.tokenize(s);ks=[self.key(t) for t in ts];f=[t.form for t in ts];r=self.rules
    out=[];i=0;prev=0
    while i<len(ts):
        for seq,a in self.idx.get(ks[i],[]):
            j=i+len(seq)
            if ks[i:j]!=seq:continue
            if a['kind']=='noun' and j<len(ts) and ts[j].tag.startswith('XS'):continue
            if a['term']=='화' and f[j:j+1] not in (['가'],['를'],['나'],['내'],['도']):continue
            left=[]
            for k in range(i-1,max(prev-1,i-5),-1):
                if ts[k].tag not in ('MAG','MAJ','JX','NNG','NR') or f[k] in r['contrast']:break
                left.insert(0,f[k])
            neg=any(x in r['neg_pre'] for x in left)
            post=' '.join(f[j:j+2]) in r['neg_post']
            flags=[]
            if neg or post:flags.append('review_negation' if (neg and post) or a.get('internal_operator') or f[j+1:j+2]==['말'] else 'negated')
            for role in ('boost','soft','neg_hint'):
                if set(left)&set(r[role]):flags.append(role)
            if a['context_required']:flags.append('context')
            start=ts[i].start;end=ts[j-1].start+ts[j-1].len
            out.append(dict(id=a['id'],term=a['term'],labels=a['labels'],flags=flags,span=[start,end],text=s[start:end]))
            i=prev=j;break
        else:i+=1
    return out
if __name__=='__main__':
 import sys
 m=Detector()
 if len(sys.argv)>1:
    for s in sys.argv[1:]:print(json.dumps(m.analyze(s),ensure_ascii=False))
 else:
    cases=read('checks');bad=0
    for c in cases:
        hits=m.analyze(c['text'])
        if sorted(c['terms'])!=sorted(h['term'] for h in hits) or any(not any(h['term']==t and flag in h['flags'] for h in hits) for t,flag in c['flags']):
            print(c['text'],hits);bad+=1
    print(len(cases),'cases;',bad,'failed')
    sys.exit(bool(bad))
