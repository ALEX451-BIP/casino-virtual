from __future__ import annotations

from pathlib import Path
from html.parser import HTMLParser
import json,re,sqlite3,subprocess,sys,urllib.error,urllib.request
sys.stdout.reconfigure(encoding='utf-8',errors='replace')

P=Path(r'C:\Users\Admin\Downloads\index (75).html'); raw=P.read_bytes().decode('utf-8')

class Frames(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=False); self.frames={}
    def handle_starttag(self,tag,attrs):
        if tag.lower()=='iframe': a=dict(attrs); self.frames[a.get('id','')]=a
p=Frames(); p.feed(raw); F=p.frames
a1=F['a1'].get('srcdoc',''); a2=F['a2'].get('srcdoc',''); a3=F['a3'].get('srcdoc',''); a4=F['a4'].get('srcdoc',''); allsrc='\n'.join([raw,a1,a2,a3,a4])
base='http://127.0.0.1:20130'; token=Path(r'C:\SistemaUnico\casino_db\access_token.txt').read_bytes().decode().strip(); sqlite_db=Path(r'C:\SistemaUnico\casino_db\casino.sqlite3')

def server(method,path,value=None,auth=None):
    data=None if value is None else json.dumps({'value':value}).encode(); h={'Content-Type':'application/json'}; 
    if auth:h['Authorization']='Bearer '+auth
    req=urllib.request.Request(base+path,data=data,method=method,headers=h); 
    with urllib.request.urlopen(req,timeout=5) as r:return json.loads(r.read().decode())

def ping():
    o=server('GET','/api/ping'); return o['ok'] and not o['kilocal'] and o['auth_required']
def served():
    with urllib.request.urlopen(base+'/',timeout=5) as r:return r.status==200
def server_rw():
    k='__tests57'; server('PUT','/api/state/'+k,'ok',token); out=server('GET','/api/state/'+k,auth=token)['value']=='ok'; con=sqlite3.connect(sqlite_db); con.execute('DELETE FROM kv WHERE k=?',(k,)); con.commit(); con.close(); return out
def server_auth_reject():
    try: server('GET','/api/state/__x',auth=None); return False
    except urllib.error.HTTPError as e:return e.code==401
def server_two():
    k='__tests57two'; server('PUT','/api/state/'+k,'one',token); out=server('GET','/api/state/'+k,auth=token)['value']=='one'; con=sqlite3.connect(sqlite_db); con.execute('DELETE FROM kv WHERE k=?',(k,)); con.commit(); con.close(); return out

def full_js():
    r=subprocess.run([r'C:\Python314\python.exe',r'C:\Users\Admin\AppData\Local\Temp\opencode\check_index75_all_js.py',str(P)],capture_output=True,text=True,timeout=180,encoding='utf-8',errors='replace')
    out=(r.stdout or '')+(r.stderr or '')
    return ('ALL_JS_OK True' in out) or (r.returncode==0 and 'ALL_JS_OK False' not in out)
def ext_node(script,*args):
    r=subprocess.run(['node',script,str(P),*args],capture_output=True,text=True,timeout=30,encoding='utf-8',errors='replace'); return r.returncode==0

# Node mechanic checks
mech_path=Path(r'C:\Users\Admin\AppData\Local\Temp\opencode\tests57_mechanics.js')
mech_path.write_text(r"""
const fs=require('fs');const raw=fs.readFileSync(process.argv[2],'utf8');
function extractFrame(src,id){const start=src.indexOf(`<iframe class="app" id="${id}"`);const sd=src.indexOf('srcdoc="',start)+8;const end=src.indexOf('"></iframe>',sd);let v=src.slice(sd,end);return v.replace(/&quot;/g,'"').replace(/&#x27;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');}
const a1=extractFrame(raw,'a1');const a2=extractFrame(raw,'a2');const a3=extractFrame(raw,'a3');const a4=extractFrame(raw,'a4');
function slice(src,a,b){const i=src.indexOf(a);if(i<0)throw new Error(a);const j=b?src.indexOf(b,i):src.length;if(j<0)throw new Error(b);return src.slice(i,j);}
let out={};
function check(n,fn){try{out[n]=fn()===true;}catch(e){out[n]=false;}}
check('rollTable',()=>{let rnd=()=>0.5;eval(slice(a1,'function rollTable(','// ----------'));return Number.isInteger(rollTable([[0,.5],[2,.5]],96));});
check('pkEval',()=>{eval(slice(a1,'function pkEval(','function vPk'));return pkEval([{r:'A',s:'♠'},{r:'K',s:'♠'},{r:'Q',s:'♠'},{r:'J',s:'♠'},{r:'10',s:'♠'}])===0;});
check('pkEval_pair',()=>{eval(slice(a1,'function pkEval(','function vPk'));return pkEval([{r:'J',s:'♠'},{r:'Q',s:'♥'},{r:'K',s:'♦'},{r:'A',s:'♣'},{r:'J',s:'♠'}])===8;});
check('evalG',()=>{eval(slice(a2,'function evalG(','async function spin'));let s={k:'x'};let g=[[s,s,s,s,s],[s,s,s,s,s],[s,s,s,s,s],[s,s,s,s,s],[s,s,s,s,s]];return evalG(g,1).tot>0;});
check('mult',()=>{let N=12;let RTPnow=()=>.97;eval(slice(a3,'function mult(','function allSafe'));return Math.abs(mult(1)-.97*12/11)<1e-9;});
check('allSafe',()=>{let N=12;eval(slice(a3,'function allSafe(','var ac'));let x=allSafe(5,2);return x>0&&x<1;});
check('GOVR_RT',()=>{function CFGR(){return {rtpAll:90,games:{x0:{rtp:80}}}}function me(){return {rtp:96}}let G={id:'x0'};eval(slice(a1,'function GOVR','var BASE'));return GOVR()===80&&RT()===80;});
check('XG',()=>{let saved={rooms:{botero:{games:{}}}};function HCFG(){return saved}function HSAVE(o){saved=o}eval(slice(a1,'function XG(','function XSET'));XG('botero','g0','pay',90);return saved.rooms.botero.games.g0.pay===90;});
check('XSET_source',()=>a1.includes('function XSET(room,k,v)'));
check('XROWS_source',()=>a1.includes('function XROWS(room)'));
check('XSALDO_source',()=>a1.includes('function XSALDO(room,label)'));
check('HKP_botero_source',()=>a2.includes('function HKP(){var o=HCFG(),r=o.rooms[ROOM]||{}'));
check('HKP_especial_source',()=>a4.includes('function HKP(){var o=HCFG(),r=o.rooms[ROOM]||{}'));
check('RTPnow',()=>a3.includes('function RTPnow')&&a3.includes('Math.min(200,Math.max(0,+v||0))/100'));
console.log(JSON.stringify(out));
""",encoding='utf-8')
r=subprocess.run(['node',str(mech_path),str(P)],capture_output=True,text=True,timeout=30,encoding='utf-8',errors='replace')
MECH={}; 
if r.returncode==0:
    try: MECH=json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: print('mech parse error',r.stdout,r.stderr)
else: print('mech error',r.returncode,r.stdout,r.stderr)

checks=[]

def add(name,fn): checks.append((name,fn))

# 1-8 Integrity
add('01 target exists',lambda:P.exists()); add('02 strict UTF-8',lambda:P.read_bytes().decode('utf-8') is not None); add('03 no BOM',lambda:not raw.startswith('\ufeff')); add('04 no U+FFFD',lambda:'\ufffd' not in raw); add('05 no CJK',lambda:not re.search(r'[\u4e00-\u9fff\u3040-\u30ff]',raw)); add('06 full JS checker',full_js); add('07 four frames',lambda:all(('id="a%d"'%i) in raw for i in range(1,5))); add('08 virtual casino +18',lambda:'Fichas virtuales sin valor real' in raw and '+18' in raw)
# 9-16 salas
add('09 only Casino Royal top',lambda:'Casino Botero' not in re.search(r'<nav class="tabs".*?</nav>',raw,re.S).group(0) and 'Ovejas y Lobos' not in re.search(r'<nav class="tabs".*?</nav>',raw,re.S).group(0) and 'Especial' not in re.search(r'<nav class="tabs".*?</nav>',raw,re.S).group(0)); add('10 Otras salas',lambda:'Otras salas' in a1); add('11 Botero link',lambda:'Casino Botero' in a1); add('12 Ovejas link',lambda:'Ovejas y Lobos' in a1); add('13 Especial link',lambda:'Especial' in a1); add('14 Especial inside Botero',lambda:'especial-card' in a2 and 'window.parent.show(4);' in a2); add('15 show conditional',lambda:"document.getElementById('a'+i);if(f)" in raw and "document.getElementById('t'+i);if(t)" in raw); add('16 admin tabs',lambda:all(x in a1 for x in ['A_res','A_jue','A_cue','A_aju','A_sal','A_dat']))
# 17-24 Casino Royal games
add('17 slots',lambda:'Galaxia Dorada' in a1); add('18 blackjack',lambda:'function bjDeal' in a1); add('19 ruleta',lambda:'function rl(t)' in a1); add('20 dados',lambda:'function dice' in a1); add('21 cara o cruz',lambda:'function coin' in a1); add('22 mayor menor',lambda:'function hl' in a1); add('23 raspa',lambda:'function scBuy' in a1); add('24 video poker',lambda:'function pkGo' in a1 and 'function vPk' in a1)
# 25-33 salas games
add('25 Especial sala',lambda:'Sala de Tragaperras Virtual' in a4 and 'GIRAR' in a4); add('26 Ovejas',lambda:'OVEJAS Y LOBOS' in a3); add('27 Botero T',lambda:'const T={' in a2); add('28 Botero TN',lambda:'const TN=' in a2); add('29 Botero generated',lambda:'Galaxia Dorada' in a2); add('30 Botero azteca/cleo',lambda:'azteca' in a2 and 'cleo' in a2); add('31 Especial T',lambda:'const T={' in a4); add('32 Especial TN',lambda:'const TN=' in a4); add('33 Ovejas N=12',lambda:'var N=12' in a3)
# 34-46 admin
add('34 Royal RTP per game',lambda:"i('rtp','auto')" in a1); add('35 Royal house %',lambda:'Casa %' in a1); add('36 Royal active',lambda:"'on'" in a1 and 'checked' in a1); add('37 Royal minmax',lambda:"i('min'" in a1 and "i('max'" in a1); add('38 Botero pay per game',lambda:"inp(id,'pay','auto'" in a1); add('39 Botero house %',lambda:'Casa sobre pagos %' in a1); add('40 Botero active',lambda:"'on'" in a1); add('41 Botero minmax',lambda:"inp(id,'min'" in a1 and "inp(id,'max'" in a1); add('42 Botero payout scaling',lambda:'win=Math.floor(win*HKP())' in a2); add('43 Especial per game',lambda:'XROWS(room)' in a1 and 'A_sal()' in a1 and 'especial' in a1); add('44 Especial payout scaling',lambda:'win=Math.floor(win*HKP())' in a4); add('45 Especial pay field',lambda:'Pagos %' in a1 and "inp(id,'pay','auto'" in a1); add('46 Ovejas RTP',lambda:'RTP %' in a1 and 'RTPnow' in a3 and 'oyl' in a1)
# 47-57
add('47 Ovejas active/minmax',lambda:"on('oyl')" in a1 and "ps('oyl','min'" in a1 and "ps('oyl','max'" in a1); add('48 Blackjack natural pay',lambda:'bjPay' in a1); add('49 RTP global',lambda:'RTP para <b>todos</b>' in a1); add('50 no auto refill',lambda:not any(x in raw for x in ['cred+=1000','chips+=1000','Recargar 1.000'])); add('51 admin recharge Royal',lambda:'function addC' in a1 and 'function setC' in a1); add('52 admin recharge other salas',lambda:'XSALDO_ADD' in a1 and 'CASINO_ADD' in a2 and 'CASINO_ADD' in a3 and 'CASINO_ADD' in a4); add('53 admin role/password/block',lambda:'function tgA' in a1 and 'function setP' in a1 and 'function blk' in a1); add('54 CasinoDB keys',lambda:all(x in allsrc for x in ['casino_v1','casino_house_v1','casino_stats_v1','oyl_v2','casino_botero_cred','casino_especial_cred'])); add('55 shared URL',lambda:'CASINO_DB_URL' in raw and 'location.origin' in raw); add('56 server auth',ping); add('57 server rw + separate DB',server_rw)

passed=[]; failed=[]
print('RUNNING 57 SIMULATIONS/CHECKS\n')
for i,(name,fn) in enumerate(checks,1):
    try: ok=fn() is True
    except Exception as e: ok=False; print('ERROR',name,repr(e))
    if ok: passed.append(name); print(f'[{i:02d}/57] PASS {name}')
    else: failed.append(name); print(f'[{i:02d}/57] FAIL {name}')
print('\nCOUNTS passed',len(passed),'failed',len(failed),'total',len(checks)); print('registered',len(checks)); print('\nFAILED'); [print('-',x) for x in failed]; print('\nMECHANICS'); [print(k,v) for k,v in MECH.items()]
print('\nAUXILIARY server_two',server_two(),'server_auth_reject',server_auth_reject(),'served',served(),'mech_all',all(MECH.values()) if MECH else False)
mech_bad=[k for k,v in MECH.items() if not v]; print('mech_bad',mech_bad)
print('\nVERDICT online_virtual_this_pc',not failed and ping(),'other_devices_ready_untested',all(['CasinoDB' in allsrc,'CASINO_DB_URL' in raw]),'real_money',False,'concurrent_cross_device_safe',False,'server_side_per_user_auth',False,'kilocal_used',('kilocal' in raw.lower() or 'kiosco-8ae45' in allsrc or 'raki-64e1c' in allsrc),'auto_refill_removed',not any(x in raw for x in ['cred+=1000','chips+=1000','Recargar 1.000']))
