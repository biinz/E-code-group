"""Local operations: drafts, schedule and manually observed growth. No Facebook API."""
import json, sqlite3, re
from datetime import date, timedelta
from urllib.parse import urlparse
GROUP_URL='https://www.facebook.com/groups/2185904155649907/'
TEMPLATES=[
('Khai trương','🎉 Chợ Định Công mở cửa! Mời bà con mua bán, thanh lý và chia sẻ ưu đãi quanh nhà. Giai đoạn đầu đăng bài miễn phí. Khi bán hàng, nhớ ghi giá, ảnh thật và khu vực giao dịch nhé!'),
('Ăn uống','Quanh Định Công có quán ăn sáng nào ngon, giá hợp lý? Mời mọi người chia sẻ tên quán, giá tham khảo và địa chỉ để hàng xóm cùng biết.'),
('Thanh lý','♻️ Góc thanh lý hôm nay: nhà ai có đồ không dùng đến, hãy đăng ảnh thật, tình trạng, giá và nơi nhận hàng. Người thừa gặp người cần!'),
('Tiểu thương','Mời các cửa hàng quanh Định Công giới thiệu mặt hàng, địa chỉ, giờ mở cửa và giá tham khảo. Mỗi cửa hàng một bình luận để mọi người dễ tìm.'),
('Săn deal','Bạn vừa mua được món đồ giá tốt quanh khu mình? Chia sẻ giá, địa điểm và thời điểm ưu đãi còn hiệu lực nếu biết nhé.'),
('Hỏi đáp','Mọi người đang cần tìm dịch vụ gì quanh Định Công? Sửa điện nước, sửa xe hay giặt là? Hãy nêu nhu cầu để hàng xóm gợi ý.'),
('Giày dép','👟 Góc săn giày thể thao lẻ size: mọi người đang đi size EU bao nhiêu và mong muốn tầm giá nào? Shop sẽ tổng hợp nhu cầu trước khi giới thiệu hàng thực tế.'),
('An toàn','Mẹo mua bán gần nhà: xem ảnh thật, kiểm tra hàng trước khi trả tiền, thận trọng với yêu cầu đặt cọc. Có kinh nghiệm gì hữu ích, mời mọi người chia sẻ.'),
('Ăn uống','Tối nay ăn gì? Các hàng đồ ăn quanh khu có thể giới thiệu món, giá và khung giờ phục vụ dưới bài này.'),
('Cộng đồng','Bạn mong chợ online khu mình có thêm chuyên mục gì: thanh lý, ăn uống, tìm dịch vụ hay săn deal? Bình luận để admin điều chỉnh.'),
('Đồ trẻ em','Góc trao đổi đồ trẻ em: quần áo, sách, đồ chơi còn dùng tốt. Ghi tình trạng, giá và nơi nhận; tránh đăng thông tin riêng tư của trẻ.'),
('Tìm mua','Ai đang cần mua món đồ gì mà chưa tìm được? Ghi tên món, khoảng giá mong muốn và khu vực. Người có hàng có thể phản hồi.'),
('Đồ gia dụng','Góc đồ gia dụng: nồi, quạt, bàn ghế và các món còn dùng tốt. Người bán nhớ ghi rõ tình trạng và kích thước nếu có.'),
('Dịch vụ','Bạn từng sử dụng dịch vụ sửa chữa nào quanh Định Công và thấy hài lòng? Chia sẻ trải nghiệm thực tế, tránh quảng cáo không rõ nguồn.'),
('Cuối tuần','Cuối tuần dọn nhà: có món đồ nào bạn muốn thanh lý hoặc trao đổi? Đăng dưới bài này để hàng xóm dễ xem.'),
('Thực phẩm','Các hàng rau củ, hoa quả quanh khu hôm nay có gì? Mời người bán ghi giá theo đơn vị, nơi giao và thời gian nhận hàng.'),
('Thời trang','Góc thời trang: ai có quần áo, giày dép cần bán, ghi kích cỡ, tình trạng, giá và địa chỉ. Ưu tiên ảnh thật.'),
('Cộng đồng','Bạn thích mua hàng gần nhà vì lý do gì: tiết kiệm ship, xem hàng trực tiếp hay nhận nhanh? Chia sẻ để group phục vụ tốt hơn.'),
('Ăn uống','Gợi ý bữa trưa quanh Định Công: mọi người thường chọn món gì và ngân sách bao nhiêu? Mời chia sẻ quán đã thử.'),
('Săn deal','Tổng hợp ưu đãi trong ngày: người bán đăng đúng giá, thời hạn và điều kiện ưu đãi. Người mua nhớ kiểm tra trước khi giao dịch.'),
('Tìm mua','Góc tìm mua sách, truyện và đồ học tập cũ: ai cần hoặc có đồ muốn nhượng lại thì kết nối dưới bài.'),
('Tiểu thương','Cửa hàng nhỏ quanh khu có sản phẩm tự làm nào đáng giới thiệu? Mời chia sẻ ảnh thật, giá và cách nhận hàng.'),
('An toàn','Nhắc nhẹ: không công khai số tài khoản, địa chỉ riêng của người khác hoặc ảnh giấy tờ cá nhân. Hãy trao đổi thông tin cần thiết một cách an toàn.'),
('Thanh lý','Góc nội thất cũ: bàn làm việc, ghế, kệ. Mời ghi kích thước, tình trạng, giá và điều kiện vận chuyển.'),
('Cộng đồng','Chợ mình nên giới hạn bài quảng cáo trùng lặp như thế nào để người mua dễ tìm hàng? Mời mọi người góp ý.'),
('Ăn uống','Mọi người có gợi ý món ăn mang về phù hợp cho gia đình không? Chia sẻ trải nghiệm thực tế và giá tham khảo.'),
('Dịch vụ','Góc giới thiệu dịch vụ địa phương: hãy ghi rõ dịch vụ, khu vực phục vụ và giá tham khảo nếu có, tránh cam kết thiếu căn cứ.'),
('Tìm mua','Có món nào bạn muốn mua trong tuần tới? Đăng nhu cầu để cửa hàng hoặc hàng xóm có hàng phù hợp liên hệ.'),
('Săn deal','Chia sẻ deal đáng tiền nhất bạn thấy trong tuần. Nếu ưu đãi đã kết thúc, nhớ ghi rõ để mọi người khỏi mất công.'),
('Góp ý','Một tháng tới bạn muốn Chợ Định Công thay đổi điều gì? Admin mong nhận góp ý về nội dung, nội quy và trải nghiệm mua bán.')]
CAMPAIGNS=[('Mời khách quen tại địa phương',20),('Hợp tác tiểu thương tự nguyện',20),('Chia sẻ bài hữu ích trên trang cá nhân / Threads',20),('Thành viên tự giới thiệu bạn bè',20),('Chia sẻ ở cộng đồng cho phép',20)]
STATUSES=('Nháp','Đã duyệt','Đã đăng')
def init_ops(c):
    c.executescript('''CREATE TABLE IF NOT EXISTS own_groups(id INTEGER PRIMARY KEY,name TEXT NOT NULL,url TEXT UNIQUE NOT NULL);
    CREATE TABLE IF NOT EXISTS content(id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL, day TEXT NOT NULL, hour TEXT NOT NULL, topic TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Nháp',source TEXT NOT NULL DEFAULT 'Mẫu');
    CREATE TABLE IF NOT EXISTS growth(id INTEGER PRIMARY KEY,group_id INTEGER NOT NULL,day TEXT NOT NULL,members INTEGER NOT NULL,notes TEXT,UNIQUE(group_id,day));
    CREATE TABLE IF NOT EXISTS campaigns(id INTEGER PRIMARY KEY,group_id INTEGER NOT NULL,name TEXT NOT NULL,target INTEGER NOT NULL,actual INTEGER NOT NULL DEFAULT 0,notes TEXT,UNIQUE(group_id,name));''')
    c.execute('INSERT OR IGNORE INTO own_groups(name,url) VALUES(?,?)',('Chợ Định Công – Mua Bán, Thanh Lý & Săn Deal',GROUP_URL))
    gid=c.execute('SELECT id FROM own_groups WHERE url=?',(GROUP_URL,)).fetchone()[0]
    c.executemany('INSERT OR IGNORE INTO campaigns(group_id,name,target) VALUES(?,?,?)',[(gid,n,t) for n,t in CAMPAIGNS])

def day(v):return date.fromisoformat(str(v)).isoformat()
def integer(v,limit=100000000):
    if isinstance(v,bool) or not re.fullmatch(r'\d+',str(v)):raise ValueError('Cần số nguyên không âm')
    n=int(v)
    if n>limit:raise ValueError('Số quá lớn')
    return n
def groupid(c,d):
    gid=integer(d['group_id'])
    if not c.execute('SELECT 1 FROM own_groups WHERE id=?',(gid,)).fetchone():raise ValueError('Không tìm thấy nhóm')
    return gid

def get_ops(c):return {t:[dict(r) for r in c.execute('SELECT * FROM '+t+' ORDER BY '+('day,hour,id' if t=='content' else 'day,id' if t=='growth' else 'id'))] for t in ('own_groups','content','growth','campaigns')}

def post_ops(c,path,d,ollama):
    if path=='/api/ops/group':
        u=urlparse(d['url']); name=str(d['name']).strip()
        if not name or u.scheme!='https' or u.hostname not in ('facebook.com','www.facebook.com','m.facebook.com') or not re.fullmatch(r'/groups/[A-Za-z0-9._-]+/?',u.path):raise ValueError('Cần tên và link group cụ thể')
        c.execute('INSERT INTO own_groups(name,url) VALUES(?,?)',(name,'https://www.facebook.com'+u.path.rstrip('/')+'/'));return {'ok':True}
    gid=groupid(c,d)
    if path=='/api/ops/seed':
        start=date.fromisoformat(d['day']); n=integer(d.get('count',30),30); added=0
        for i,(topic,body) in enumerate(TEMPLATES[:n]):
            when=(start+timedelta(days=i)).isoformat()
            if c.execute('SELECT 1 FROM content WHERE group_id=? AND body=?',(gid,body)).fetchone():continue
            # Generic templates must be reviewed for other areas.
            c.execute('INSERT INTO content(group_id,day,hour,topic,body) VALUES(?,?,?,?,?)',(gid,when,'19:30',topic,body));added+=1
        return {'added':added}
    if path=='/api/ops/content':
        when=day(d['day']); hour=str(d['hour']); topic=str(d['topic']).strip(); body=str(d['body']).strip(); status=d['status']
        if not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',hour) or not topic or not body or len(body)>20000 or status not in STATUSES:raise ValueError('Kiểm tra giờ, chủ đề, nội dung và trạng thái')
        if d.get('id'):c.execute('UPDATE content SET day=?,hour=?,topic=?,body=?,status=? WHERE id=? AND group_id=?',(when,hour,topic,body,status,integer(d['id']),gid))
        else:c.execute('INSERT INTO content(group_id,day,hour,topic,body,status,source) VALUES(?,?,?,?,?,?,?)',(gid,when,hour,topic,body,status,'Người dùng'))
        return {'ok':True}
    if path=='/api/ops/delete':c.execute('DELETE FROM content WHERE id=? AND group_id=?',(integer(d['id']),gid));return {'ok':True}
    if path=='/api/ops/growth':
        c.execute('INSERT INTO growth(group_id,day,members,notes) VALUES(?,?,?,?) ON CONFLICT(group_id,day) DO UPDATE SET members=excluded.members,notes=excluded.notes',(gid,day(d['day']),integer(d['members']),str(d.get('notes',''))[:2000]));return {'ok':True}
    if path=='/api/ops/campaign':
        name=str(d['name']).strip()
        if not name:raise ValueError('Thiếu tên chiến dịch')
        c.execute('INSERT INTO campaigns(group_id,name,target,actual,notes) VALUES(?,?,?,?,?) ON CONFLICT(group_id,name) DO UPDATE SET target=excluded.target,actual=excluded.actual,notes=excluded.notes',(gid,name,integer(d['target']),integer(d['actual']),str(d.get('notes',''))[:2000]));return {'ok':True}
    if path=='/api/ops/ai':
        n=integer(d.get('count',3),5)
        if n<1:raise ValueError('Chọn 1–5 bài')
        model=str(d.get('model','gemma3:4b')); installed=[x['name'] for x in ollama('/api/tags',timeout=4).get('models',[])]
        if model not in installed:raise ValueError('Model chưa cài hoặc Ollama chưa chạy')
        name=c.execute('SELECT name FROM own_groups WHERE id=?',(gid,)).fetchone()[0]; topic=str(d.get('topic','Hỏi đáp địa phương'))[:500]
        prompt=f'Viết {n} bài Facebook tiếng Việt khác biệt, ngắn, tự nhiên cho group {name}, chủ đề {topic}. Không bịa giá, tên cửa hàng, ưu đãi, đánh giá hoặc số liệu; không spam. Chỉ trả JSON {{"posts":[{{"topic":"...","body":"..."}}]}}.'
        res=ollama('/api/chat',{'model':model,'stream':False,'format':'json','messages':[{'role':'user','content':prompt}]},timeout=240)
        posts=json.loads(res['message']['content']).get('posts',[])
        if not isinstance(posts,list):raise ValueError('AI không trả danh sách hợp lệ')
        start=date.fromisoformat(d['day']); added=0
        for i,p in enumerate(posts[:n]):
            if not isinstance(p,dict):continue
            body=str(p.get('body','')).strip(); title=str(p.get('topic',topic)).strip()
            if not body or not title or len(body)>20000:continue
            if c.execute('SELECT 1 FROM content WHERE group_id=? AND body=?',(gid,body)).fetchone():continue
            c.execute('INSERT INTO content(group_id,day,hour,topic,body,source) VALUES(?,?,?,?,?,?)',(gid,(start+timedelta(days=i)).isoformat(),'19:30',title,body,'Ollama: '+model));added+=1
        return {'added':added}
    raise ValueError('Không tìm thấy chức năng')
