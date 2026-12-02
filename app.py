import operations
import base64, csv, io, json, os, re, sqlite3, threading, urllib.request, webbrowser
from datetime import date
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parent
DB=ROOT/'groups.db'
PORT=8765
AREAS=['Định Công','Khương Trung','Khương Đình','Kim Giang','Đại Kim','Linh Đàm','Khác']
SEED=[
('Chợ Định Công','Định Công',118000,90,'+','ảnh 1,2'),('Chợ Định Công - Hoàng Mai','Định Công',60000,90,'+','ảnh 1,2'),('CHỢ ĐỊNH CÔNG','Định Công',24000,50,'+','ảnh 1'),('Chợ Định Công - Hoàng Mai','Định Công',101000,90,'+','ảnh 1'),('Chợ Kim Giang - Định Công, Hạ Đình, Khương Đình, Linh Đàm, Lũ, Five Star.','Kim Giang',80000,90,'+','ảnh 1,4,5'),('CHỢ - Định Công Quê Tôi','Định Công',46000,90,'+','ảnh 1'),('Chợ Định Công','Định Công',46000,90,'+','ảnh 1, dòng cuối'),('Chợ Cư Dân Định Công (Định Công – Hoàng Mai – Hà Nội)','Định Công',25000,90,'+','ảnh 2'),('Chung cư 120 Định Công','Định Công',35000,90,'+','ảnh 2'),('Định Công Quê hương tôi!','Định Công',40000,90,'+','ảnh 2'),('DÂN ĐỊNH CÔNG','Định Công',14000,70,'+','ảnh 2'),('Cư Dân Phường Định Công','Định Công',8100,50,'+','ảnh 2'),('Chợ Khương Trung - Thanh Xuân - Hà Nội','Khương Trung',37000,90,'+','ảnh 3'),('Chợ làng Khương Trung - Khương Đình','Khương Trung',29000,90,'+','ảnh 3,4'),('CHỢ KHƯƠNG TRUNG - THANH XUÂN','Khương Trung',92000,40,'+','ảnh 3'),('Chợ Cư Dân Hoàng Văn Thái - Khương Trung','Khương Trung',18000,90,'+','ảnh 3'),('Chợ Hoàng Văn Thái - Khương Trung - Hà Nội','Khương Trung',9700,50,'+','ảnh 3'),('CHỢ KHƯƠNG TRUNG-KHƯƠNG ĐÌNH-KIM GIANG','Khương Trung',42000,40,'','ảnh 3'),('Chợ Khương Trung','Khương Trung',28000,None,'','ảnh 3'),('Chợ Khương Đình (Khương Đình - Thanh Xuân - Hà Nội)','Khương Đình',34000,90,'+','ảnh 4'),('Mái nhà Khương Đình','Khương Đình',37000,20,'','ảnh 4'),('Chợ Khương Đình','Khương Đình',12000,40,'+','ảnh 4'),('CHỢ ONLINE MUA & BÁN PHƯỜNG KHƯƠNG ĐÌNH','Khương Đình',25000,30,'+','ảnh 4'),('Chợ Bùi Xương Trạch (Bùi Xương Trạch - Khương Đình - Thanh Xuân)','Khương Đình',83000,90,'+','ảnh 4'),('Chợ Kim Giang','Kim Giang',21000,90,'+','ảnh 5'),('Chợ Cư Dân Kim Giang - Hoàng Đạo Thành','Kim Giang',49000,90,'+','ảnh 5'),('CHỢ KIM GIANG - ĐẠI KIM','Kim Giang',101000,90,'+','ảnh 5'),('CHỢ KIM GIANG - THANH XUÂN','Kim Giang',91000,90,'+','ảnh 5'),('CHỢ ĐỊNH CÔNG - KIM GIANG - LINH ĐÀM','Kim Giang',84000,90,'+','ảnh 5'),('Chợ KIM GIANG','Kim Giang',16000,60,'+','ảnh 5, dòng cuối')]

def conn():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init():
    with conn() as c:
        c.execute('CREATE TABLE IF NOT EXISTS groups (id INTEGER PRIMARY KEY, name TEXT NOT NULL, area TEXT, members INTEGER, posts INTEGER, plus TEXT, url TEXT, observed TEXT, source TEXT, engagement REAL, price INTEGER, notes TEXT)')
        c.execute('CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT)')
        operations.init_ops(c)
        if not c.execute("SELECT 1 FROM settings WHERE k='seeded'").fetchone():
            c.executemany('INSERT INTO groups(name,area,members,posts,plus,url,observed,source,notes) VALUES(?,?,?,?,?,?,?,?,?)',[(n,a,m,p,s,'','2026-12-02','Facebook: '+src,'Công khai; số liệu hiển thị làm tròn; chưa xác minh link và tương tác.') for n,a,m,p,s,src in SEED])
            c.execute("INSERT INTO settings VALUES('seeded','yes')")

def num(v):
    if v is None or str(v).strip()=='': return None
    s=str(v).lower().strip().replace(' ','').replace('+','')
    if s.endswith('k'): return int(float(s[:-1].replace(',','.'))*1000)
    return int(s.replace('.','').replace(',',''))

def norm(s): return ' '.join(str(s or '').casefold().split())
def clean_url(s):
    s=str(s or '').strip()
    if not s:return ''
    u=urlparse(s)
    if u.scheme not in ('http','https') or u.hostname not in ('facebook.com','www.facebook.com','m.facebook.com') or not u.path.startswith('/groups/') or u.path in ('/groups/','/groups/feed/','/groups/discover/'): raise ValueError('Link phải là địa chỉ group Facebook cụ thể.')
    return 'https://www.facebook.com'+u.path.rstrip('/')+'/'

def record(d):
    n=str(d.get('name') or '').strip(); a=d.get('area') or 'Khác'
    if not n: raise ValueError('Thiếu tên nhóm')
    m,p,price=[num(d.get(k)) for k in ('members','posts','price')]
    e=d.get('engagement'); e=None if e in ('',None) else float(e)
    if any(x is not None and x<0 for x in (m,p,price,e)): raise ValueError('Không dùng số âm')
    return (n,a if a in AREAS else 'Khác',m,p,'+' if d.get('plus')=='+' or '+' in str(d.get('posts','')) else '',clean_url(d.get('url')),str(d.get('observed') or date.today().isoformat()),str(d.get('source') or 'Người dùng cung cấp'),e,price,str(d.get('notes') or ''))
FIELDS='name,area,members,posts,plus,url,observed,source,engagement,price,notes'
def save_many(data):
    added=skipped=0; errors=[]
    with conn() as c:
        for i,d in enumerate(data,1):
            try:
                r=record(d)
                old=c.execute('SELECT * FROM groups').fetchall()
                if any((r[5] and x['url']==r[5]) or (not r[5] and norm(x['name'])==norm(r[0]) and x['members']==r[2] and x['posts']==r[3]) for x in old): skipped+=1; continue
                c.execute('INSERT INTO groups('+FIELDS+') VALUES('+','.join(['?']*11)+')',r); added+=1
            except Exception as exc: errors.append(f'Dòng {i}: {exc}')
    return dict(added=added,skipped=skipped,errors=errors)

def parse_text_legacy(s,area):
    # Parse only user-supplied text. No network or Facebook page reads.
    lines=[x.strip() for x in s.splitlines() if x.strip()]; out=[]
    pat=re.compile(r'([\d.,]+\s*[kK]?)\s*thành viên',re.I)
    ignore=re.compile(r'^(?:tham gia|truy cập|công khai|riêng tư|đã tham gia|xem nhóm|nhóm)$',re.I)
    for i,line in enumerate(lines):
        m=pat.search(line)
        if not m:continue
        # Ignore lines reporting how many friends belong to a group.
        if re.search(r'người bạn|bạn bè|là thành viên',line,re.I):continue
        p=re.search(r'([\d.,]+)\s*(\+?)\s*bài viết\s*/\s*ngày',line,re.I)
        prefix=line[:m.start()].strip(' ·•-–—|')
        prefix=re.sub(r'\s*(?:Công khai|Riêng tư)\s*[·•|–—-]*\s*$','',prefix,flags=re.I).strip(' ·•-–—|')
        name=prefix
        if not name:
            for candidate in reversed(lines[max(0,i-3):i]):
                if ignore.fullmatch(candidate):continue
                if pat.search(candidate) or re.search(r'người bạn|bạn bè|bài viết/ngày',candidate,re.I):break
                name=candidate;break
        if not name or ignore.fullmatch(name):continue
        out.append(dict(name=name,area=area,members=num(m.group(1)),posts=num(p.group(1)) if p else None,plus=p.group(2) if p else '',source='Văn bản người dùng chọn',notes='Số liệu hiển thị có thể làm tròn; kiểm tra trước khi lưu.'))
    return out

def parse_text(s,area):
    # The context-menu selection may flatten all line breaks into spaces.
    # A group record is anchored by its privacy label and member count.
    anchor=re.compile(r'\b(?:Công khai|Riêng tư|Public|Private)\s*[·•|–—:-]*\s*([\d.,]+\s*[kK]?)\s*(?:thành viên|members?)\b',re.I)
    activity=re.compile(r'^[\s·•|–—:-]*([\d.,]+)\s*(\+?)\s*(?:bài viết|bài đăng)\s*/\s*ngày\b',re.I)
    metadata=re.compile(r'^[\s·•|–—:-]*(?:[\d.,]+\s*(?:người bạn|bạn bè|bạn)\s*(?:là|đang là)\s*thành viên|Tham gia|Đã tham gia|Truy cập|Xem nhóm|Join group|Joined|Visit group)(?=\s|$)',re.I)
    matches=list(anchor.finditer(s))
    if not matches:
        return parse_text_legacy(s,area)
    out=[]; cursor=0
    def trim_metadata(text):
        while True:
            m=metadata.match(text)
            if not m:break
            text=text[m.end():]
        return text.strip(' \t\r\n·•|–—')
    for m in matches:
        name=' '.join(trim_metadata(s[cursor:m.start()]).split())
        cursor=m.end()
        p=activity.match(s[cursor:])
        if p:cursor+=p.end()
        if not name:continue
        out.append(dict(name=name,area=area,members=num(m.group(1)),posts=num(p.group(1)) if p else None,plus=p.group(2) if p else '',source='Văn bản người dùng chọn',notes='Số liệu hiển thị có thể làm tròn; chưa xác minh link nhóm; kiểm tra trước khi lưu.'))
    return out

def ollama(path,payload=None,timeout=180):
    req=urllib.request.Request('http://127.0.0.1:11434'+path,data=json.dumps(payload).encode() if payload is not None else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as res:return json.load(res)

def extract_image(d):
    model=str(d.get('model','')).strip(); img=str(d.get('image',''))
    if not model:raise ValueError('Chọn model Ollama hỗ trợ ảnh trước.')
    if not img.startswith('data:image/'):raise ValueError('Cần ảnh hợp lệ')
    raw=img.split(',',1)[1]
    if len(raw)>12_000_000:raise ValueError('Ảnh quá lớn')
    base64.b64decode(raw,validate=True)
    prompt='Đọc ảnh danh sách group Facebook. Chỉ lấy tên group, số thành viên, số bài viết mỗi ngày và dấu +. Không lấy tên cá nhân, không đoán. Trả JSON object có key groups là array các object {"name":"...","members":118000,"posts":90,"plus":"+"}. Dùng null nếu không đọc được số. Tên group không đọc được thì bỏ qua.'
    ans=ollama('/api/chat',{'model':model,'stream':False,'format':'json','messages':[{'role':'user','content':prompt,'images':[raw]}]})
    obj=json.loads(ans['message']['content']); rows=obj.get('groups',[])
    if not isinstance(rows,list):raise ValueError('Model không trả danh sách hợp lệ')
    return [dict(name=x.get('name',''),members=x.get('members'),posts=x.get('posts'),plus=x.get('plus',''),area=d.get('area','Khác'),source='Ảnh người dùng / Ollama',notes='AI trích xuất; phải kiểm tra trước khi lưu.') for x in rows if isinstance(x,dict) and x.get('name')]

class Handler(BaseHTTPRequestHandler):
    def reply(self,obj,status=200):
        raw=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',len(raw));self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        try:
            path=urlparse(self.path).path
            if path=='/':
                raw=(ROOT/'index.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(raw)
            elif path=='/api/ops':
                with conn() as c:self.reply(operations.get_ops(c))
            elif path=='/api/groups':
                with conn() as c:self.reply([dict(x) for x in c.execute('SELECT * FROM groups ORDER BY members DESC')])
            elif path=='/api/models':self.reply([x['name'] for x in ollama('/api/tags',timeout=4).get('models',[])])
            elif path=='/export':
                with conn() as c: rows=c.execute('SELECT * FROM groups ORDER BY members DESC').fetchall()
                out=io.StringIO(); w=csv.writer(out); cols=['id']+FIELDS.split(',');w.writerow(cols)
                for r in rows:w.writerow([("'"+r[k] if isinstance(r[k],str) and r[k].startswith(('=','+','-','@')) else r[k]) for k in cols])
                raw=out.getvalue().encode('utf-8-sig');self.send_response(200);self.send_header('Content-Type','text/csv; charset=utf-8');self.send_header('Content-Disposition','attachment; filename=local_groups.csv');self.end_headers();self.wfile.write(raw)
            else:self.reply({'error':'Không tìm thấy'},404)
        except Exception as e:self.reply({'error':str(e)},400)
    def do_POST(self):
        try:
            # Local interface only; reject cross-origin browser requests.
            origin=self.headers.get('Origin')
            if origin and origin!=f'http://127.0.0.1:{PORT}':raise ValueError('Nguồn yêu cầu không hợp lệ')
            length=int(self.headers.get('Content-Length',0))
            if length>14_000_000:raise ValueError('Dữ liệu quá lớn')
            d=json.loads(self.rfile.read(length));path=urlparse(self.path).path
            if path.startswith('/api/ops/'):
                with conn() as c: result=operations.post_ops(c,path,d,ollama)
                self.reply(result)
            elif path=='/api/import':self.reply(save_many(d['rows']))
            elif path=='/api/parse':self.reply(parse_text(d.get('text',''),d.get('area','Khác')))
            elif path=='/api/image':self.reply(extract_image(d))
            elif path=='/api/edit':
                r=record(d)
                with conn() as c:c.execute('UPDATE groups SET '+','.join(k+'=?' for k in FIELDS.split(','))+' WHERE id=?',(*r,int(d['id'])))
                self.reply({'ok':True})
            elif path=='/api/delete':
                with conn() as c:c.execute('DELETE FROM groups WHERE id=?',(int(d['id']),))
                self.reply({'ok':True})
            else:self.reply({'error':'Không tìm thấy'},404)
        except Exception as e:self.reply({'error':str(e)},400)

if __name__=='__main__':
    init(); server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    print(f'LOCAL GROUP AI: http://127.0.0.1:{PORT}\nGiữ cửa sổ này mở. Ctrl+C để dừng.',flush=True)
    if os.environ.get('NO_BROWSER')!='1':threading.Timer(.7,lambda:webbrowser.open(f'http://127.0.0.1:{PORT}')).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
