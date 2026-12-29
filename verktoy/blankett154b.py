"""Lager yrkessykdom/154b.json (feltkart) fra Arbeidstilsynets blankett 154 B. Kjør på nytt når blanketten endres:
python3 -I verktoy/blankett154b.py yrkessykdom/154b.pdf yrkessykdom/154b.json   (krever pypdf, cryptography, reportlab)"""
import sys,json,os
from pypdf import PdfReader
from pypdf.generic import *
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
from cryptography.hazmat.primitives import padding
from reportlab.pdfbase import pdfmetrics
r=PdfReader(sys.argv[1]);raw=open(sys.argv[1],'rb').read()
key=r._encryption._key;assert len(key)==32
def enc(b):
    iv=os.urandom(16);p=padding.PKCS7(128).padder();b=p.update(b)+p.finalize()
    e=Cipher(algorithms.AES(key),modes.CBC(iv)).encryptor();return iv+e.update(b)+e.finalize()
def s(o):
    if isinstance(o,IndirectObject):return f'{o.idnum} {o.generation} R'
    if isinstance(o,(TextStringObject,ByteStringObject)):
        b=o.original_bytes;return '<'+enc(b).hex()+'>'
    if isinstance(o,DictionaryObject):return '<<'+''.join(f'{s(NameObject(k))} {s(o.raw_get(k))}' for k in o)+'>>'
    if isinstance(o,ArrayObject):return '['+' '.join(s(o.raw_get(i)) if hasattr(o,'raw_get') else s(list.__getitem__(o,i)) for i in range(len(o)))+']'
    if isinstance(o,NameObject):
        import io;b=io.BytesIO();o.write_to_stream(b);return b.getvalue().decode('latin1')
    if isinstance(o,BooleanObject):return 'true' if o.value else 'false'
    return str(o)
F={}
# Pasient- og legefelt fylles bare ut i selve PDF-en, aldri på nettsiden
SKIP='Text2 Text30 Text3 Text4 Text5 Text6 PktBTlf Text24 Text25hprNr Text25orgnr Text26 Text27 Text28'.split()
for f in r.trailer['/Root']['/AcroForm']['/Fields']:
    o=f.get_object()
    if o['/T'] in SKIP:continue
    tx=o['/FT']=='/Tx'
    d=DictionaryObject({k:o.raw_get(k) for k in o if k not in('/V','/DA')})
    e={'n':f.idnum,'d':s(d)[:-2],'k':[]}
    if tx:
        e['da']=o['/DA'];e['m']=1 if o.get('/Ff',0)&4096 else 0
        if '/MaxLen' in o:e['max']=o['/MaxLen']
        e['ff']=o.get('/Ff',0)
    for k in o['/Kids']:
        w=k.get_object();x,y,X,Y=map(float,w['/Rect'])
        dd=DictionaryObject({a:w.raw_get(a) for a in w if a!='/AS' and not(tx and a=='/AP')})
        q={'n':k.idnum,'d':s(dd)[:-2]}
        if tx:q['w']=round(X-x,2);q['h']=round(Y-y,2)
        else:q['s']=s(NameObject([a for a in w['/AP']['/N'].keys() if a!='/Off'][0]))
        e['k'].append(q)
    F[o['/T']]=e
wd=pdfmetrics.getFont('Times-Roman').widths
t=r.trailer
info=t.raw_get('/Info');ID=t['/ID']
out={'len':len(raw),'prev':int(raw.split(b'startxref')[-1].split()[0]),'size':t['/Size'],'root':s(t.raw_get('/Root')),'enc':s(t.raw_get('/Encrypt')),'info':s(info),'id':'['+' '.join('<'+x.original_bytes.hex()+'>' for x in ID)+']','key':key.hex(),'font':'562 0 R','w':wd[32:256],'F':F}
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
print(len(json.dumps(out)));
for k,v in F.items():print(k,v.get('da'),v.get('m'),v.get('max'),v.get('ff'),[(q.get('w'),q.get('h'),q.get('s')) for q in v['k']][:3],len(v['k']))
print(r.get_object(562),r.get_object(563), t.keys())
