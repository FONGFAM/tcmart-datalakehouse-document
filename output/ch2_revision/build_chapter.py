from pathlib import Path
import math, re, html, json
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
REPORT=ROOT/'Docs/7.Tài liệu báo cáo'
OUT=REPORT/'02_Chuong_2_Nghiep_Vu_Va_Thiet_Ke_He_Thong_Da_Chinh_Sua.docx'
FIG=BASE/'figures'; FIG.mkdir(exist_ok=True)
FONT='/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
NAVY='#233b50'; GRAY='#edf0f2'

class Diagram:
    def __init__(self,n,w=1400,h=820):
        self.n=n; self.w=w; self.h=h; self.s=2
        self.im=Image.new('RGB',(w*2,h*2),'white'); self.d=ImageDraw.Draw(self.im)
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/>']
    def font(self,size=24,bold=False): return ImageFont.truetype(BOLD if bold else FONT,int(size*2))
    def wrap(self,t,width,size=24,bold=False):
        out=[]
        for raw in str(t).split('\n'):
            line=''
            for word in raw.split():
                trial=(line+' '+word).strip()
                if self.d.textlength(trial,font=self.font(size,bold))>width*2 and line:
                    out.append(line); line=word
                else: line=trial
            out.append(line)
        return out
    def text(self,x,y,t,size=24,bold=False,width=None,align='center',color='#111111'):
        lines=self.wrap(t,width or self.w,size,bold)
        for i,line in enumerate(lines):
            yy=y+i*size*1.32
            anchor='mt' if align=='center' else 'lt'
            self.d.text((x*2,yy*2),line,font=self.font(size,bold),fill=color,anchor=anchor)
            self.svg.append(f'<text x="{x}" y="{yy+size}" font-family="Arial" font-size="{size}" font-weight="{"bold" if bold else "normal"}" text-anchor="{"middle" if align=="center" else "start"}" fill="{color}">{html.escape(line)}</text>')
        return len(lines)*size*1.32
    def rect(self,x,y,w,h,fill='white',outline=NAVY,ellipse=False):
        fn=self.d.ellipse if ellipse else self.d.rectangle
        fn((x*2,y*2,(x+w)*2,(y+h)*2),fill=fill,outline=outline,width=3)
        if ellipse:self.svg.append(f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2}" ry="{h/2}" fill="{fill}" stroke="{outline}" stroke-width="1.5"/>')
        else:self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{outline}" stroke-width="1.5"/>')
    def box(self,x,y,w,h,t,size=24,bold=False,fill='white',ellipse=False):
        size = max(size, 27) if self.n not in (6,10,12,13) else size
        while size>17 and (len(self.wrap(t,w-22,size,bold))*size*1.32>h-12 or max(self.d.textlength(v,font=self.font(size,bold))/2 for v in self.wrap(t,w-22,size,bold))>w-18):
            size-=1
        self.rect(x,y,w,h,fill,ellipse=ellipse)
        lines=self.wrap(t,w-22,size,bold); hh=len(lines)*size*1.32
        self.text(x+w/2,y+(h-hh)/2,t,size,bold,w-22)
        return (x,y,w,h)
    def group(self,x,y,w,h,title):
        self.rect(x,y,w,h,outline='#8b959e'); self.rect(x,y,w,46,GRAY,outline='#8b959e')
        self.text(x+w/2,y+8,title,22,True,w-18)
    def line(self,pts,dash=False,arrow=True,label=None):
        for a,b in zip(pts,pts[1:]):
            if dash:
                dx,dy=b[0]-a[0],b[1]-a[1]; length=math.hypot(dx,dy)
                for t in range(0,int(length),15):
                    u=min(t+8,length)
                    self.d.line([(2*(a[0]+dx*t/length),2*(a[1]+dy*t/length)),(2*(a[0]+dx*u/length),2*(a[1]+dy*u/length))],fill=NAVY,width=3)
            else:self.d.line([(p[0]*2,p[1]*2) for p in (a,b)],fill=NAVY,width=3)
        if arrow:
            a,b=pts[-2:]; ang=math.atan2(b[1]-a[1],b[0]-a[0]); p=[b,(b[0]-12*math.cos(ang-.45),b[1]-12*math.sin(ang-.45)),(b[0]-12*math.cos(ang+.45),b[1]-12*math.sin(ang+.45))]
            self.d.polygon([(x*2,y*2) for x,y in p],fill=NAVY)
            self.svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in p)+f'" fill="{NAVY}"/>')
        self.svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+f'" fill="none" stroke="{NAVY}" stroke-width="1.5"'+(' stroke-dasharray="8 7"' if dash else '')+'/>')
        if label:
            x,y,t=label; self.text(x,y,t,21,width=370)
    def actor(self,x,y,label):
        self.rect(x-12,y,24,24,ellipse=True)
        self.line([(x,y+24),(x,y+70)],arrow=False); self.line([(x-25,y+40),(x+25,y+40)],arrow=False)
        self.line([(x-23,y+95),(x,y+70),(x+23,y+95)],arrow=False)
        self.text(x,y+108,label,23,True,190)
    def save(self):
        self.im.save(FIG/f'Hinh_2_{self.n:02}.png',dpi=(300,300))
        (FIG/f'Hinh_2_{self.n:02}.svg').write_text('\n'.join(self.svg+['</svg>']),encoding='utf-8')

def chain(n,items,labels=None,w=1400,h=440):
    d=Diagram(n,w,h); count=len(items); bw=(w-100-(count-1)*38)/count
    for i,t in enumerate(items):
        x=50+i*(bw+38);d.box(x,100,bw,170,t,24)
        if i<count-1:d.line([(x+bw,185),(x+bw+38,185)])
    if labels:d.text(w/2,315,labels,23,width=w-100)
    return d

# Figure 1: access model with explicit proposal boundary.
d=Diagram(1,1400,780)
d.group(20,20,1360,250,'VAI TRÒ VÀ PHẠM VI TRÁCH NHIỆM')
roles=[('Data Engineer','Hạ tầng, pipeline, giám sát'),('Data Steward','Tra cứu lỗi, sửa và tái kiểm tra'),('Quản lý / Auditor','Xem chênh lệch, xác minh'),('Business Analyst','Phân tích dữ liệu, dashboard')]
for i,(a,b) in enumerate(roles):d.box(45+i*335,95,305,135,a+'\n'+b,24)
d.group(20,305,1360,240,'KIỂM SOÁT THAO TÁC DỮ LIỆU TRONG THIẾT KẾ HIỆN TẠI')
for i,t in enumerate(['Xem snapshot lỗi\nJava + MinIO','Lưu quyết định\nedit / ignore / reject','Chạy lại kiểm tra DQ\nChỉ dữ liệu đạt vào Silver']):
    x=65+i*440; d.box(x,385,390,115,t,25)
    if i<2:d.line([(x+390,442),(x+440,442)])
d.box(40,590,1320,120,'ĐỀ XUẤT MỞ RỘNG\nXác thực tập trung • RBAC • Giới hạn theo chi nhánh\nChưa coi là chức năng đã triển khai trong ứng dụng Steward hiện tại',25,fill=GRAY)
d.save()

# Figure 2: functional decomposition, business responsibility rather than tech stack.
d=Diagram(2,1400,710);d.box(390,25,620,85,'TC MART DATA LAKEHOUSE',29,True)
names=['Thu thập dữ liệu','Chuẩn hóa và DQ','Quản trị ngoại lệ','Tổ chức dữ liệu Gold','Phân tích và đối soát']
subs=['POS theo lô\nNhập file đa nguồn\nLưu dữ liệu thô','Chuẩn hóa kiểu\nKiểm tra quy tắc\nĐối soát hóa đơn','Tra cứu vi phạm\nLưu bản sửa\nKiểm tra lại','Chiều dùng chung\nSự kiện theo grain\nCông bố từng bảng','Bán hàng và tồn kho\nCa thu ngân\nĐối soát thanh toán']
for i in range(5):
    x=20+i*278; d.box(x,220,248,95,names[i],25,True,GRAY);d.box(x,360,248,200,subs[i],25)
    d.line([(700,110),(700,165),(x+124,165),(x+124,220)])
    d.line([(x+124,315),(x+124,360)])
d.text(700,615,'Phạm vi tự động hóa POS và các module mở rộng được phân biệt trong đặc tả.',23,width=1290);d.save()

def uc(n,title,actor,items,notes=None):
    d=Diagram(n,1400,820);d.group(295,20,1080,740,title);d.actor(140,310,actor)
    for i,t in enumerate(items):
        y=95+i*125;d.box(510,y,680,90,t,25,ellipse=True)
        d.line([(175,350),(510,y+45)],arrow=False)
    if notes:d.text(830,760,notes,21,width=1050)
    d.save()
d=Diagram(3,1400,830);d.group(290,20,820,770,'RANH GIỚI HỆ THỐNG TC MART DATA LAKEHOUSE')
ucs=['Vận hành và giám sát pipeline','Xử lý bản ghi vi phạm','Tra cứu chênh lệch ca / thanh toán','Khai thác báo cáo kinh doanh']
for i,t in enumerate(ucs):d.box(405,110+i*155,590,95,t,25,ellipse=True)
d.actor(130,90,'Data Engineer');d.actor(130,340,'Data Steward');d.actor(1250,340,'Quản lý / Auditor');d.actor(1250,590,'Business Analyst')
for p in [[(165,145),(405,157)],[(165,395),(405,312)],[(1215,395),(995,467)],[(1215,645),(995,622)]]:d.line(p,arrow=False)
d.text(700,740,'Airflow và PySpark là thành phần nội bộ, không phải người dùng bên ngoài.',21,width=750);d.save()
uc(4,'PHÂN HỆ VẬN HÀNH VÀ THU THẬP DỮ LIỆU','Data Engineer',['Khởi chạy / theo dõi pipeline POS','Theo dõi lịch chạy và kết quả tác vụ','Chạy bù theo ngày xử lý','Nhập file đa nguồn bằng module riêng','Kiểm tra log và lỗi kết nối'],'Các module đa nguồn chưa được coi là đã nối đầy đủ vào DAG POS.')
uc(5,'PHÂN HỆ QUẢN TRỊ DỮ LIỆU NGOẠI LỆ','Data Steward',['Tra cứu snapshot dữ liệu vi phạm','Xem dữ liệu gốc và quy tắc lỗi','Lưu bản sửa để kiểm tra lại','Ghi quyết định ignore','Ghi quyết định reject'],'Sửa dữ liệu và ignore là hai thao tác riêng. Ignore không tự cho phép vào Silver.')

# Figure 6 source model: actual table names, PK and all outgoing foreign keys.
entities=[('Store','PK store_id\nUQ store_code'),('Employees','PK employee_id\nFK store_id → Store'),('CashierShift','PK shift_id\nFK store_id → Store\nFK employee_id → Employees'),('Customers','PK customer_id\nUQ customer_code'),('Category','PK category_id'),('Supplier','PK supplier_id'),('Product','PK product_id\nFK category_id → Category\nFK supplier_id → Supplier'),('ProductBarcode','PK barcode\nFK product_id → Product'),('Inventory','PK inventory_id\nFK store_id → Store\nFK product_id → Product'),('PriceBook','PK price_book_id\nFK store_id → Store\nFK product_id → Product'),('Voucher','PK voucher_id\nUQ voucher_code'),('PaymentMethod','PK payment_method_id'),('Orders','PK order_id\nFK customer_id, employee_id\nFK store_id, voucher_id, shift_id'),('OrderDetail','PK order_detail_id\nFK order_id → Orders\nFK product_id → Product'),('OrderPayment','PK order_payment_id\nFK order_id → Orders\nFK payment_method_id'),('LoyaltyPointHistory','PK loyalty_history_id\nFK customer_id → Customers\nFK order_id → Orders')]
d=Diagram(6,1500,1160)
for i,(name,body) in enumerate(entities):
    x=25+(i%4)*375;y=25+(i//4)*265
    d.box(x,y,345,52,name,23,True,GRAY);d.box(x,y+52,345,175,body,26)
d.text(750,1090,'Mô hình khóa rút gọn 16 bảng • PK: khóa chính • FK: khóa ngoại • UQ: duy nhất\nQuan hệ cha–con suy ra từ FK; kiểu dữ liệu và thuộc tính đầy đủ nằm trong DDL nguồn.',23,width=1430);d.save()

d=Diagram(7,1400,790)
schemas=[('KHO VẬN / Excel + CSV','GRN_HEADER: grn_number\nGRN_DETAILS: grn_number + line_no\nWarehouse audit: audit_id, warehouse_id'),('FINTECH / CSV','partner_transaction_id, partner_code\npos_reference_id, transaction_time\ngross_amount, fee_amount, net_amount, status'),('THƯƠNG MẠI ĐIỆN TỬ / JSONL','event_id, user_id, customer_phone\nevent_type, event_timestamp\norder_payload → items[]'),('TỶ GIÁ VÀ THỜI TIẾT / JSON','rates: currency, effective_date, rate\nweather: store_id, date, nhiệt độ, mưa\nNguồn mô phỏng trong bộ sinh dữ liệu')]
for i,(t,b) in enumerate(schemas):
    x=30+(i%2)*700;y=30+(i//2)*360;d.group(x,y,670,320,t);d.text(x+335,y+85,b,25,width=615)
d.save()

# Figure 8 architecture, compact left-to-right data path.
d=Diagram(8,1500,1060)
d.group(20,20,1460,220,'NGUỒN DỮ LIỆU VÀ VÙNG NHẬP FILE')
d.box(55,100,400,100,'SQL Server POS\n16 bảng tác nghiệp',26)
d.box(550,100,870,100,'Excel / CSV / JSONL / JSON → data/.../drop/\nKho vận • Fintech • TMĐT • Tỷ giá và thời tiết mô phỏng',25)
d.group(20,285,1460,380,'LUỒNG DỮ LIỆU VÀ XỬ LÝ')
blocks=['Extract\nPython / PySpark','BRONZE\nMinIO\nDữ liệu thô','Transform\nChuẩn hóa\nKiểm tra DQ','SILVER\nIceberg / MinIO','Build Gold\nTra khóa chiều','GOLD\nClickHouse']
for i,t in enumerate(blocks):
    x=45+i*240;d.box(x,405,210,145,t,25)
    if i<5:d.line([(x+210,477),(x+240,477)])
d.line([(255,200),(255,260),(150,260),(150,405)])
d.line([(980,200),(980,270),(150,270),(150,405)])
d.text(750,345,'Airflow điều phối runner POS; các module đa nguồn có phạm vi thực thi riêng.',24,width=1400)
d.box(30,745,360,140,'QUARANTINE\nLedger Iceberg + snapshot MinIO\nQuyết định được lưu trên MinIO',23)
d.box(510,745,350,140,'DATA STEWARD\nJava Spring Boot\nXem lỗi và lưu quyết định',24)
d.box(1030,745,410,140,'APACHE SUPERSET\nDashboard từ ClickHouse\nNgười dùng nghiệp vụ',25)
d.line([(630,550),(630,700),(210,700),(210,745)],label=(375,665,'Dữ liệu vi phạm'))
d.line([(390,790),(510,790)],label=(450,750,'Xem lỗi'))
d.line([(510,850),(390,850)],label=(450,890,'Quyết định'))
d.line([(30,800),(10,800),(10,380),(585,380),(585,405)],dash=True)
d.line([(1350,550),(1350,745)])
d.text(750,990,'Nét liền: luồng dữ liệu / trao đổi thông tin • Nét đứt: đọc quyết định khi chạy lại',22,width=1420);d.save()

# Figure 9: explicit operational semantics, no fictitious automatic transitions.
d=Diagram(9,1400,880)
d.box(480,25,440,90,'OPEN\nBản ghi đang vi phạm',27,True)
d.box(40,260,390,140,'edit\nLưu bản sửa và dữ liệu gốc\nChờ pipeline kiểm tra lại',25)
d.box(505,260,390,140,'ignore / reject\nLưu quyết định xử lý\nKhông tự đưa vào Silver',25)
d.box(970,260,390,140,'EXPIRED / OUTDATED\nCó hàm đánh giá\nChưa nối vào runner chính',25,fill=GRAY)
for x in [235,700]:d.line([(700,115),(700,180),(x,180),(x,260)])
d.line([(700,115),(700,180),(1165,180),(1165,260)],dash=True)
d.box(40,490,390,100,'Pipeline đọc và áp dụng bản sửa\nKiểm tra lại toàn bộ quy tắc',24)
d.line([(235,400),(235,490)])
d.box(40,710,390,100,'Không đạt\nTiếp tục cách ly',26)
d.box(505,710,390,100,'Đạt\nSilver + resolve vi phạm cũ',26)
d.line([(235,590),(235,710)])
d.line([(235,590),(235,650),(700,650),(700,710)])
d.text(1150,560,'Nét đứt biểu thị phần\nchưa tích hợp vào luồng chính.\nKhông có hàng đợi RE_ENQUEUE\nđược giả định trong sơ đồ.',23,width=400);d.save()

# Figure 10 bus matrix faithfully captures actual Gold logical FK references.
d=Diagram(10,1500,790)
cols=['DATE','STORE','PRODUCT','CUSTOMER','EMPLOYEE','PAYMENT\nMETHOD','VOUCHER']
rows=[('FACT_SALES',[1,1,1,1,1,0,1]),('FACT_PAYMENT',[1,1,0,1,0,1,0]),('FACT_INVENTORY',[1,1,1,0,0,0,0]),('FACT_LOYALTY',[1,1,0,1,0,0,0]),('FACT_CASHIER_SHIFT',[1,1,0,0,1,0,0])]
d.box(20,30,350,110,'BẢNG SỰ KIỆN',25,True,GRAY)
for j,c in enumerate(cols):d.box(370+j*158,30,158,110,'DIM_\n'+c,20,True,GRAY)
for i,(name,flags) in enumerate(rows):
    y=140+i*95;d.box(20,y,350,95,name,24,True)
    for j,flag in enumerate(flags):d.box(370+j*158,y,158,95,'●' if flag else '—',29)
d.text(750,665,'Galaxy Schema: nhiều bảng sự kiện dùng chung các chiều đã hợp nhất.\n●: có khóa tham chiếu logic trong DDL • Không biểu thị ràng buộc FK vật lý của ClickHouse.',24,width=1420)
d.save()

d=chain(11,['POS Customers\nĐịnh danh và chi tiêu','Chuẩn hóa\nSố điện thoại','Ghép dữ liệu\nPOS + online','Tổng hợp\nChi tiêu và hạng','Silver\ndim_customer_360'],h=650)
d.box(50,360,450,100,'Online orders\nSố điện thoại và chi tiêu',27)
d.line([(500,410),(700,410),(700,270)])
d.text(700,500,'Module mở rộng: cần kiểm chứng schema đầu vào; chưa khẳng định có CUSTOMER_360 trên Gold.',25,width=1300)
d.text(700,570,'total_clv hiện là tổng chi tiêu quan sát; chưa phải mô hình dự báo giá trị vòng đời.',25,width=1300);d.save()

def sequence(n,actors,events,foot,h=1100):
    d=Diagram(n,1500,h);left=80;dx=(1340)/(len(actors)-1);xs=[left+i*dx for i in range(len(actors))]
    for x,t in zip(xs,actors):d.box(x-72,20,144,90,t,21,True,GRAY);d.line([(x,110),(x,h-100)],dash=True,arrow=False)
    for i,(a,b,t) in enumerate(events):
        y=160+i*(h-300)/max(len(events),1)
        if a==b:
            d.line([(xs[a],y),(xs[a]+45,y),(xs[a]+45,y+25),(xs[a],y+25)])
            d.text(xs[a]+60,y-20,f'{i+1}. '+t,21,width=390,align='left')
        else:
            label=f'{i+1}. '+t
            width=max(abs(xs[b]-xs[a])-16,180)
            size=25
            hh=len(d.wrap(label,width,size))*size*1.32
            d.line([(xs[a],y+65),(xs[b],y+65)])
            d.text((xs[a]+xs[b])/2,y+55-hh,label,size,width=width)
    d.text(750,h-70,foot,22,width=1420);d.save()
sequence(12,['Airflow','Runner\nkhóa chung','Extract','Bronze','DQ / Silver','GoldPublish','ClickHouse'],[(0,1,'Gọi runner'),(1,2,'Khóa; extract'),(2,3,'Ghi batch thô'),(1,4,'Chuẩn hóa và kiểm tra DQ'),(4,3,'Đọc Bronze'),(1,5,'Dựng chiều / Fact từ Silver'),(5,6,'Nạp staging'),(5,6,'Kiểm tra khóa'),(5,6,'EXCHANGE TABLES'),(5,6,'Dọn staging'),(1,0,'Nhả khóa')],'Khóa bận: tác vụ thất bại để Airflow thử lại • Mỗi bảng Gold được công bố độc lập.',h=1400)
sequence(13,['Kỹ sư dữ liệu','Job đối soát','Silver POS','Bronze\nsao kê','Silver kết quả','Quarantine'],[(0,1,'Khởi chạy module đối soát'),(1,2,'Đọc OrderPayment'),(1,3,'Đọc sao kê CSV'),(1,1,'Chuẩn hóa khóa tham chiếu'),(1,1,'Full outer join; so tiền / trạng thái'),(1,4,'Ghi payment_reconciliation'),(1,5,'Ghi các giao dịch sai lệch')],'Module riêng; cần kiểm soát khóa trùng và giới hạn fallback demo trước khi tự động hóa.',h=1100)

# Document authoring. Original report is the layout/style authority.
src=REPORT/'02_Chuong_2_Nghiep_Vu_Va_Thiet_Ke_He_Thong.docx'
doc=Document(src)
body=doc._element.body
for el in list(body):
    if el.tag!=qn('w:sectPr'):body.remove(el)
sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.top_margin=Cm(2);sec.bottom_margin=Cm(2)
sec.left_margin=Cm(3);sec.right_margin=Cm(2)
for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Caption']:
    st=doc.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
    st.font.size=Pt(13 if name!='Title' else 16)
    st.paragraph_format.space_after=Pt(6)
    if name.startswith('Heading') or name=='Title':
        st.font.bold=True;st.paragraph_format.keep_with_next=True
        pp=st.element.find(qn('w:pPr'))
        if pp is not None:
            for x in list(pp):
                if x.tag==qn('w:pBdr'):pp.remove(x)
doc.styles['Normal'].paragraph_format.line_spacing=1.15
doc.styles['Normal'].paragraph_format.first_line_indent=Cm(.7)
doc.styles['Normal'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
doc.styles['Caption'].font.size=Pt(11);doc.styles['Caption'].font.italic=True

def p(t,bold=False):
    x=doc.add_paragraph(t)
    if bold:
        for r in x.runs:r.bold=True
    return x
def h(t,level=2):return doc.add_paragraph(t,f'Heading {level}')
def page(title,level=2):
    if len(doc.paragraphs):doc.add_page_break()
    h(title,level)
def cap(t):
    x=doc.add_paragraph(t,'Caption');x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.paragraph_format.first_line_indent=Cm(0);return x
def fig(n,title,width=6.25):
    x=doc.add_paragraph();x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.paragraph_format.first_line_indent=Cm(0)
    x.paragraph_format.keep_with_next=True;x.add_run().add_picture(str(FIG/f'Hinh_2_{n:02}.png'),width=Inches(width))
    cap(f'Hình 2.{n}. {title}')
    inline=x._p.xpath('.//wp:docPr')
    if inline:inline[0].set('descr',title)
def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    if widths:
        for c,w in zip(t.columns,widths):c.width=Cm(w)
    for i,v in enumerate(headers):t.rows[0].cells[i].text=v
    for row in rows:
        for c,v in zip(t.add_row().cells,row):c.text=str(v)
    for i,row in enumerate(t.rows):
        trPr=row._tr.get_or_add_trPr()
        if i==0:repeat=OxmlElement('w:tblHeader');trPr.append(repeat)
        no=OxmlElement('w:cantSplit');trPr.append(no)
        for j,c in enumerate(row.cells):
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if widths:c.width=Cm(widths[j])
            cp=c._tc.get_or_add_tcPr();bor=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');bor.append(el)
            cp.append(bor);m=OxmlElement('w:tcMar')
            for edge in ['top','left','bottom','right']:
                el=OxmlElement('w:'+edge);el.set(qn('w:w'),'75');el.set(qn('w:type'),'dxa');m.append(el)
            cp.append(m)
            if i==0:
                sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E7EBEE');cp.append(sh)
            for pp in c.paragraphs:
                pp.paragraph_format.first_line_indent=Cm(0);pp.paragraph_format.space_after=Pt(3);pp.paragraph_format.space_before=Pt(2);pp.paragraph_format.line_spacing=1.05;pp.alignment=WD_ALIGN_PARAGRAPH.LEFT
                for r in pp.runs:r.font.name='Times New Roman';r.font.size=Pt(11);r.bold=i==0
    doc.add_paragraph().paragraph_format.space_after=Pt(0)
    return t
def equation(t):
    x=doc.add_paragraph();x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.paragraph_format.first_line_indent=Cm(0)
    om=OxmlElement('m:oMath');rr=OxmlElement('m:r');tt=OxmlElement('m:t');tt.text=t;rr.append(tt);om.append(rr);x._p.append(om)
    return x
def bullets(items):
    for item in items:
        x=doc.add_paragraph('• '+item);x.paragraph_format.first_line_indent=Cm(0);x.paragraph_format.left_indent=Cm(.3)

title=doc.add_paragraph('CHƯƠNG 2\nPHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ HỆ THỐNG','Title');title.alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Chương này xác định bài toán bán lẻ đa nguồn, yêu cầu chức năng, cấu trúc dữ liệu và các quyết định thiết kế của TC MART Data Lakehouse. Trọng tâm là tính nhất quán số liệu giữa nguồn POS, các tệp nghiệp vụ và tầng phân tích; đồng thời kiểm soát dữ liệu vi phạm trước khi phục vụ báo cáo.')
h('2.1. Phân tích yêu cầu chức năng và phân quyền hệ thống',1)
h('2.1.1. Khảo sát hiện trạng và định hướng giải pháp')
p('TC MART được sử dụng như bối cảnh bán lẻ mô phỏng trong phạm vi đồ án. Dữ liệu mẫu và các tình huống bất thường được xây dựng để kiểm chứng thiết kế; các tên đối tác, nhà cung cấp và địa điểm trong bộ sinh dữ liệu không được coi là bằng chứng khảo sát vận hành tại doanh nghiệp.')
p('Bối cảnh đặt ra bốn vấn đề: dữ liệu phân tán theo định dạng và nguồn; khó kiểm tra tính cân đối giữa hóa đơn với thanh toán; thiếu công cụ đối chiếu tiền mặt cuối ca; và cần quy trình xử lý bản ghi vi phạm mà vẫn giữ được dữ liệu gốc. Nền tảng tích hợp phục vụ phân tích, không thay thế chức năng tác nghiệp của POS hoặc các đối tác thanh toán.')
cap('Bảng 2.0. Vấn đề nghiệp vụ và định hướng giải pháp')
table(['Vấn đề','Định hướng giải pháp','Giới hạn'],[
('Dữ liệu phân tán','Bronze lưu thô; Silver chuẩn hóa; Gold tổ chức đa chiều.','Xử lý theo lô; không khẳng định streaming.'),
('Sai lệch hóa đơn','Đối soát dòng hàng và các khoản thanh toán thành công.','Phát hiện sai lệch, không tự kết luận gian lận.'),
('Thiếu / thừa tiền ca','Tính tiền mặt kỳ vọng và chênh lệch của ca đã đóng.','Phạm vi hiện tại chưa mô hình hóa đầy đủ hoàn tiền.'),
('Dữ liệu vi phạm','Quarantine, bản sửa của Steward và tái kiểm tra DQ.','Ignore không đồng nghĩa chấp nhận dữ liệu.')],[3,7,6])
p('Phạm vi hiện thực được phân biệt với phạm vi đề xuất. Pipeline POS có runner điều phối; các module kho vận, Fintech, thương mại điện tử và dữ liệu tham chiếu có mã riêng nhưng chưa được coi là đã tích hợp đầy đủ vào một luồng tự động duy nhất. Kết quả kiểm thử thực nghiệm được trình bày tại chương kiểm thử, không suy ra chỉ từ sự tồn tại của mã nguồn.')

page('2.1.2. Tác nhân và mô hình phân quyền theo vai trò')
p('Hệ thống có bốn nhóm người dùng bên ngoài. Airflow, Spark và các job là thành phần nội bộ trong ranh giới toàn hệ thống. Hình 2.1 mô tả trách nhiệm và kiểm soát thao tác; xác thực tập trung, RBAC xuyên dịch vụ và giới hạn theo chi nhánh được xác định là thiết kế mở rộng.')
fig(1,'Vai trò người dùng và phạm vi kiểm soát thao tác dữ liệu')
cap('Bảng 2.1. Ma trận trách nhiệm và chính sách truy cập đề xuất')
table(['Vai trò','Thao tác nghiệp vụ','Phạm vi đề xuất'],[
('Data Engineer','Cấu hình hạ tầng, chạy và theo dõi pipeline.','Dịch vụ và log kỹ thuật; cấp quyền tối thiểu cần thiết.'),
('Data Steward','Xem vi phạm, lưu bản sửa hoặc quyết định xử lý.','Quarantine và quyết định; không sửa trực tiếp Gold.'),
('Quản lý / Auditor','Xem chênh lệch và xác minh chứng từ.','Báo cáo được phân công theo đơn vị.'),
('Business Analyst','Khai thác chỉ số và dashboard.','Dữ liệu Gold phục vụ phân tích.')],[3,7,6])
p('Ma trận trên là chính sách thiết kế. Ứng dụng Steward hiện cung cấp giao diện và API xử lý dữ liệu; chưa coi JWT, đăng nhập tập trung và kiểm tra quyền chi nhánh là chức năng đã triển khai. Kiểm soát trạng thái bản ghi là điều kiện nghiệp vụ, cần phân biệt với xác thực danh tính.')

page('2.1.3. Sơ đồ phân cấp chức năng')
p('Chức năng được phân rã theo trách nhiệm nghiệp vụ thay vì theo tên công nghệ. Thu thập dữ liệu chịu trách nhiệm tiếp nhận và lưu thô; chuẩn hóa chịu trách nhiệm dữ liệu hợp lệ; quản trị ngoại lệ ghi nhận quyết định; tầng Gold tổ chức dữ liệu phân tích; và báo cáo phục vụ người dùng cuối.')
fig(2,'Phân cấp chức năng của TC MART Data Lakehouse')
p('Khối quản trị ngoại lệ không làm thay chức năng kiểm tra dữ liệu. Khi có bản sửa, pipeline vẫn kiểm tra lại trước khi cập nhật Silver. Khối tổ chức Gold nhận dữ liệu đã chuẩn hóa và thực hiện tra khóa chiều theo thời điểm sự kiện.')
cap('Bảng 2.2. Ranh giới chức năng chính và đầu ra')
table(['Khối chức năng','Đầu ra','Điều kiện kiểm soát'],[
('Thu thập','Batch Bronze hoặc tệp gốc trên MinIO.','Lỗi đọc nguồn phải được ghi nhận; không coi dữ liệu thiếu là thành công.'),
('Chuẩn hóa và DQ','Bảng Silver và bản ghi vi phạm.','Một thực thể có thể vi phạm nhiều quy tắc.'),
('Quản trị ngoại lệ','Quyết định edit / ignore / reject.','Quyết định được gắn với dữ liệu và quy tắc cụ thể.'),
('Gold và phân tích','Chiều, Fact và dashboard.','Công bố từng bảng; không giả định giao dịch chung toàn kho.')],[3.5,5.5,7])

page('2.1.4. Sơ đồ Use Case tổng quát và các sơ đồ phân hệ chi tiết')
h('a) Sơ đồ Use Case tổng quát',3)
p('Hình 2.3 thể hiện mục tiêu tương tác của người dùng với toàn hệ thống. Các tiến trình chạy theo lịch là cơ chế thực thi nội bộ. Việc tra cứu báo cáo chênh lệch cung cấp dấu hiệu để xác minh, không thay thế kết luận kiểm toán.')
fig(3,'Use Case tổng quát với ranh giới hệ thống thống nhất',width=6.05)
p('Kỹ sư dữ liệu vận hành pipeline; Data Steward xử lý ngoại lệ; quản lý và kiểm toán khai thác số liệu sai lệch; nhà phân tích sử dụng dữ liệu tổng hợp. Quyền truy cập cụ thể được thiết kế theo ma trận tại Bảng 2.1 và cần cơ chế thực thi khi mở rộng hệ thống.')

page('b) Phân hệ Ingestion và vận hành dữ liệu',3)
p('Hình 2.4 tập trung vào mục tiêu vận hành của kỹ sư dữ liệu. Thu thập POS được thực hiện theo lịch hoặc kích hoạt thủ công thông qua runner. Thu thập file đa nguồn là các module riêng; không mặc định mọi nguồn được DAG POS gọi.')
fig(4,'Use Case chi tiết của phân hệ thu thập và vận hành',width=6.1)
p('Dữ liệu SQL Server được trích xuất qua JDBC và lưu theo batch. Các file CSV, Excel, JSONL và JSON có thể giữ định dạng gốc tại Bronze. Vì vậy, chức năng dùng chung được hiểu là lưu dữ liệu thô, không đồng nhất mọi nguồn thành Parquet ngay khi tiếp nhận.')
p('Thiết kế vận hành cần phân biệt ngày xử lý, thời điểm trích xuất và ngày nghiệp vụ. Chạy bù phải có phạm vi xác định; việc không cho chạy đồng thời được thực hiện bằng khóa runner để tránh các tiến trình POS chồng lấn.')

page('c) Phân hệ quản trị chất lượng và cách ly lỗi',3)
p('Data Steward có thể xem vi phạm và lưu các quyết định độc lập. Sửa dữ liệu không bắt buộc bỏ qua quy tắc. Quyết định ignore hoặc reject không làm bản ghi tự động trở thành dữ liệu hợp lệ trong Silver.')
fig(5,'Use Case chi tiết của phân hệ quản trị dữ liệu ngoại lệ',width=6.1)
p('Quyết định edit giữ dấu vết dữ liệu gốc và bản sửa. Pipeline áp dụng bản sửa khi còn phù hợp với phiên bản dữ liệu quan sát, sau đó kiểm tra lại quy tắc. Nếu nguồn đã thay đổi, quyết định cũ không được tự động ghi đè phiên bản mới.')
p('Thiết kế xác thực người thao tác và nhật ký phê duyệt có định danh được đặt trong phạm vi mở rộng. Không khẳng định lịch sử kiểm toán bất biến hoặc nhận diện người duyệt đầy đủ khi cơ chế hiện tại chưa cung cấp bằng chứng tương ứng.')

page('2.1.5. Các đặc tả Use Case nghiệp vụ trọng tâm')
cap('Bảng 2.3. UC01 Trích xuất và nạp dữ liệu POS theo ngày')
table(['Thuộc tính','Nội dung'],[
('Tác nhân / khởi tạo','Kỹ sư dữ liệu; Airflow là thành phần khởi chạy theo lịch nội bộ.'),
('Tiền điều kiện','Nguồn và đích truy cập được; cấu hình kết nối hợp lệ; khóa runner khả dụng.'),
('Luồng chính','1. DAG @daily gọi runner theo ngày xử lý.\n2. Chiếm khóa chung.\n3. Trích xuất bằng timestamp hoặc snapshot theo bảng.\n4. Ghi Bronze; làm sạch, áp dụng bản sửa và DQ.\n5. Cập nhật Silver; dựng chiều và các Fact trong runner.\n6. Kiểm tra staging và công bố từng bảng Gold.\n7. Kiểm tra độ bao phủ thực thể; giải phóng khóa.'),
('Ngoại lệ','Khóa bận hoặc job lỗi: kết thúc không thành công; Airflow được cấu hình thử lại một lần sau 5 phút. Bảng đã công bố trước đó không được rollback theo giao dịch chung.'),
('Hậu điều kiện','Các bước hoàn thành theo log; kết quả nghiệp vụ chạy lại cần được đối chiếu bằng kiểm thử. Không đồng nhất timestamp incremental với CDC log-based.')],[3,13])
cap('Bảng 2.4. UC02 Đối soát tiền mặt ca thu ngân')
table(['Thuộc tính','Nội dung'],[
('Người sử dụng','Quản lý cửa hàng / Auditor tra cứu kết quả.'),
('Tiền điều kiện','Ca đã đóng, có closing_cash; có thanh toán CASH thành công thuộc đơn COMPLETED.'),
('Luồng chính','1. Lấy ca đã đóng.\n2. Tổng hợp tender_amount_vnd của thanh toán CASH hợp lệ theo shift_id.\n3. Tính chênh lệch so với opening_cash và closing_cash.\n4. Tra khóa Store và Employee theo thời điểm ca.\n5. Công bố FACT_CASHIER_SHIFT.'),
('Ngoại lệ / giới hạn','Ca chưa đóng chưa được tạo chênh lệch giả định. Khoản hoàn tiền và cảnh báo ngưỡng trọng yếu chưa được coi là đã xử lý đầy đủ trong module hiện tại.'),
('Hậu điều kiện','Có số liệu chênh lệch để điều tra; chênh lệch chưa chứng minh gian lận hoặc trách nhiệm cá nhân.')],[3,13])

page('Đặc tả xử lý ngoại lệ và công bố dữ liệu',3)
cap('Bảng 2.5. UC03 Xử lý dữ liệu cách ly')
table(['Thuộc tính','Nội dung'],[
('Người sử dụng','Data Steward qua ứng dụng Java Spring Boot.'),
('Tiền điều kiện','Có snapshot vi phạm truy cập được trên MinIO; bản ghi và quy tắc tồn tại.'),
('Luồng sửa dữ liệu','1. Xem dữ liệu gốc, mã lỗi và thông điệp.\n2. Nhập JSON object sửa hợp lệ.\n3. Lưu quyết định edit cùng dữ liệu gốc và phiên bản quan sát.\n4. Pipeline đọc lại và áp dụng khi còn phù hợp.\n5. Chạy lại DQ; đạt thì cập nhật Silver và resolve vi phạm cũ.'),
('Luồng khác','Ignore / reject lưu quyết định xử lý riêng. Ignore không miễn trừ DQ để chấp nhận vào Silver. EXPIRED / OUTDATED có hàm đánh giá nhưng chưa nối vào runner chính.'),
('Hậu điều kiện','Quyết định được lưu hoặc trả lỗi rõ ràng; dữ liệu chưa qua kiểm tra không được mặc định hợp lệ.')],[3,13])
cap('Bảng 2.6. UC04 Công bố một bảng Gold bằng staging')
table(['Thuộc tính','Nội dung'],[
('Khởi tạo','Job dựng chiều hoặc Fact gọi GoldPublish.'),
('Tiền điều kiện','Database ClickHouse dùng Atomic; bảng đích tồn tại; dữ liệu đủ cột và có khóa grain.'),
('Luồng chính','1. Chuẩn bị và materialize dữ liệu.\n2. Tạo staging cùng cấu trúc đích, tên riêng cho lượt chạy.\n3. Nạp staging qua JDBC.\n4. So số dòng, số khóa duy nhất và khóa null.\n5. EXCHANGE TABLES.\n6. Dọn staging.'),
('Ngoại lệ','Lỗi chuẩn bị, kiểm tra hoặc exchange: không xóa bảng phục vụ trước. Lỗi dọn sau exchange được ghi log; không diễn giải thành công bố thất bại.'),
('Hậu điều kiện','Công bố nguyên tử ở phạm vi một bảng; không bảo đảm giao dịch nguyên tử trên toàn bộ mô hình Gold.')],[3,13])

page('2.1.6. Yêu cầu phi chức năng')
p('Yêu cầu phi chức năng được diễn đạt theo phạm vi có thể kiểm chứng. Mục tiêu chất lượng không được xem là kết quả đo lường khi chưa có log và điều kiện thử nghiệm tương ứng.')
cap('Bảng 2.7. Yêu cầu phi chức năng và tiêu chí kiểm chứng')
table(['Mã','Yêu cầu','Tiêu chí kiểm chứng'],[
('NFR01','Lũy đẳng về số liệu nghiệp vụ.','Chạy lại cùng dữ liệu; số thực thể, khóa và tổng tiền Gold không đổi. Metadata thời gian xử lý được đánh giá riêng.'),
('NFR02','An toàn khi công bố một bảng.','Gây lỗi trước exchange; bảng phục vụ giữ nguyên. Kiểm tra thành công exchange và dọn staging.'),
('NFR03','Kiểm soát tài nguyên.','Cấu hình giới hạn Docker; đo RAM thực tế và thời gian chạy trong kịch bản xác định.'),
('NFR04','Truy vết nguồn và vi phạm.','Có batch, thời điểm nạp, định danh nguồn, quy tắc và quyết định; kiểm tra đường đi của thực thể.'),
('NFR05','Xử lý lỗi minh bạch.','Lỗi kết nối/đọc không bị diễn giải là tập dữ liệu rỗng hợp lệ; fallback demo phải được nhận biết.'),
('NFR06','Kiểm soát truy cập khi mở rộng.','Kiểm thử người dùng sai vai trò hoặc khác chi nhánh; đây là yêu cầu đề xuất, chưa nghiệm thu hiện tại.')],[1.6,5.2,9.2])
p('Bronze được tổ chức nhằm giữ batch dữ liệu gốc phục vụ tái xử lý. Việc ghi theo batch không tự chứng minh có Object Lock hoặc chính sách lưu giữ bất biến. Tương tự, snapshot và quyết định trên MinIO chưa đồng nghĩa nhật ký kiểm toán bất biến có định danh người thao tác.')
p('Khả năng chuyển lên đám mây là hướng phát triển. Sử dụng giao thức tương thích S3 giúp giảm phụ thuộc kết nối, nhưng chuyển sang môi trường khác vẫn cần xác minh catalog, quyền truy cập, mạng, tài nguyên và đặc tính vận hành.')

page('2.2. Khảo sát chi tiết 5 nguồn dữ liệu đầu vào và các bài toán nghiệp vụ',1)
h('2.2.1. Nguồn cơ sở dữ liệu bán lẻ POS')
p('Nguồn retail_pos_db trên SQL Server gồm 16 bảng. Hình 2.6 trình bày mô hình khóa rút gọn theo DDL hiện tại; danh sách FK là quan hệ tham chiếu, không thay cho đặc tả đầy đủ các thuộc tính.')
fig(6,'Mô hình khóa rút gọn của 16 bảng nguồn POS',width=6.25)
p('Orders liên kết cửa hàng, nhân viên, khách hàng, voucher và ca thu ngân; OrderDetail mô tả từng dòng hàng; OrderPayment ghi từng khoản thanh toán. ProductBarcode dùng barcode làm khóa chính. LoyaltyPointHistory tham chiếu khách hàng và đơn hàng. Inventory thuộc cửa hàng, không mặc định cùng định danh với kho phân phối.')

page('Chiến lược thu thập và hợp đồng dữ liệu POS',3)
p('Trích xuất tăng trưởng hiện dùng chiến lược kết hợp. Những bảng có timestamp phù hợp được lọc theo khoảng ngày; những bảng có thể thay đổi nhưng thiếu timestamp cập nhật tin cậy được lấy toàn bộ snapshot. Không mô tả chiến lược này là CDC đọc transaction log.')
cap('Bảng 2.8. Chiến lược trích xuất nguồn POS')
table(['Nhóm bảng','Điều kiện / chiến lược','Lý do'],[
('Category, Supplier, Product, Voucher, Store, Employees, Customers, PaymentMethod, Orders','created_at hoặc updated_at trong ngày run_date.','Theo dõi tạo mới hoặc thay đổi có timestamp.'),
('LoyaltyPointHistory','created_at trong ngày.','Dữ liệu lịch sử phát sinh.'),
('Inventory','last_updated_at trong ngày.','Theo dõi thay đổi tồn kho nguồn.'),
('ProductBarcode, PriceBook, OrderDetail, OrderPayment, CashierShift','Full snapshot.','Tránh bỏ sót thay đổi không có timestamp cập nhật đáng tin cậy.')],[6,6,4])
p('Thiết kế cần giữ riêng ngày nghiệp vụ, ngày trích xuất và thời điểm xử lý. Khi sửa giao dịch của ngày cũ, nguồn có updated_at phù hợp có thể được lấy trong lượt chạy mới; với trường hợp thiếu timestamp hoặc bỏ sót lịch chạy, cần chạy bù có kiểm soát.')
p('Khóa ngoại của nguồn được khai báo tại SQL Server. Quy tắc DQ ở pipeline là lớp kiểm soát bổ sung; không khẳng định mọi khóa ngoại đều đã được kiểm tra lại bằng một quy tắc chung tại Silver. Tính đúng của phép tra chiều còn được kiểm tra khi dựng Gold.')

page('2.2.2. Nguồn chứng từ kho vận, TMĐT và Fintech')
p('Bốn nhóm nguồn ngoài POS gồm kho vận, Fintech, thương mại điện tử và dữ liệu tham chiếu tỷ giá/thời tiết. CSV và Excel là định dạng tệp; JSONL là định dạng bán cấu trúc, không tự chứng minh hệ thống có cơ sở dữ liệu NoSQL hoặc streaming.')
fig(7,'Cấu trúc khóa và trường chính của các nguồn ngoài POS')
cap('Bảng 2.9. Đặc điểm tiếp nhận các nhóm nguồn')
table(['Nguồn','Định dạng / đầu vào','Điểm kiểm soát'],[
('Kho vận','Excel hai sheet GRN; CSV kiểm kê.','Khóa chứng từ–dòng, cân đối số lượng, định danh kho.'),
('Fintech','CSV sao kê trong thư mục nhập.','Khóa tham chiếu, đối tác, tiền gross/net và trạng thái.'),
('TMĐT','JSONL, order_payload chứa items.','Schema lồng nhau, khóa sự kiện/đơn, chuẩn hóa định danh.'),
('Tham chiếu','JSON tỷ giá và thời tiết do generator tạo.','Ngày hiệu lực, tiền tệ, đơn vị và nguồn mô phỏng.')],[3,6,7])

page('Đặc tả chứng từ kho vận',3)
p('Phiếu nhập kho gồm GRN_HEADER và GRN_DETAILS liên kết theo grn_number. Grain dòng hàng là grn_number kết hợp line_no; dữ liệu chi tiết có product_id và sku để định danh sản phẩm. Kho tiếp nhận dùng destination_warehouse_id.')
cap('Bảng 2.10. Trường dữ liệu chính của chứng từ kho vận')
table(['Đối tượng','Trường định danh và tham chiếu','Trường đo lường'],[
('GRN_HEADER','grn_number, po_reference_number, supplier_id, destination_warehouse_id, delivery_date.','Thông tin nhà cung cấp, kho và người nhận.'),
('GRN_DETAILS','grn_number, line_no, product_id, sku.','ordered_qty, delivered_qty, accepted_qty, rejected_qty, unit_cost.'),
('Warehouse audit','audit_id, warehouse_id, audit_date; định danh sản phẩm theo schema nguồn.','system_qty, physical_counted_qty, variance_qty và lý do.')],[3,7,6])
equation('delivered_qty = accepted_qty + rejected_qty')
equation('variance_qty = physical_counted_qty − system_qty')
p('Ví dụ minh họa hợp lệ: đặt 720 đơn vị, giao 708, nhận 638 và từ chối 70; số giao bằng số nhận cộng số từ chối. Nếu tồn sổ sách 785 và kiểm đếm 775, chênh lệch là −10 đơn vị. Đây là ví dụ số học phục vụ đặc tả, không phải kết quả đo vận hành.')
p('Chỉ số đáp ứng số lượng được xác định là accepted_qty / ordered_qty đối với lượng đặt dương. Chỉ số hàng bị từ chối được xác định từ rejected_qty / delivered_qty khi lượng giao dương. Các chỉ số này không tự đo được giao đúng hạn vì chưa có thời điểm giao cam kết.')
p('Tồn kho cửa hàng và tồn kho tổng kho có grain khác nhau. Module dựng FACT_INVENTORY hiện lấy dữ liệu Inventory của POS; chuyển dữ liệu kiểm kê kho sang chiều cửa hàng cần ánh xạ nghiệp vụ rõ ràng, không đồng nhất warehouse_id với store_id.')

page('Đặc tả sao kê, sự kiện online và dữ liệu tham chiếu',3)
p('Sao kê Fintech chứa partner_transaction_id, partner_code, pos_reference_id, terminal_id, transaction_time, gross_amount, fee_rate, fee_amount, net_amount, status và checksum. Đầu vào hiện tại là tệp CSV; sFTP là phương án tích hợp tương lai, không được coi là đã hiện thực chỉ từ mô tả nghiệp vụ.')
equation('net_amount = gross_amount − fee_amount')
p('Nếu fee_rate là tỷ lệ thập phân và chính sách phí không có thành phần khác, fee_amount = gross_amount × fee_rate. Khi đối soát POS cần so tiền khách thanh toán với gross_amount; không so trực tiếp với net_amount sau phí.')
p('Sự kiện online dùng event_id và event_timestamp; ORDER_PLACED chứa online_order_code, total_amount và items. Mỗi phần tử items có line_no, sku, quantity và unit_price. Ví dụ hai dòng 3 × 32.000 và 2 × 380.000 cho tổng 856.000 đồng nếu không có khoản cộng/trừ bổ sung.')
cap('Bảng 2.11. Đặc tả dữ liệu tham chiếu mô phỏng')
table(['Nhóm','Trường chính','Ý nghĩa / giới hạn'],[
('Tỷ giá','base_currency, effective_date, fetched_at, provider, rates.','rates ánh xạ tiền tệ sang số VND trên một đơn vị ngoại tệ. Tên provider trong file không chứng minh dữ liệu được lấy trực tiếp từ đơn vị đó.'),
('Thời tiết','date, provider, stores[].store_id, nhiệt độ, lượng mưa, độ ẩm.','Nhiệt độ °C, mưa mm và độ ẩm %. Bộ sinh hiện tạo dữ liệu mô phỏng theo cửa hàng.')],[3,6,7])
p('Ngày hiệu lực tỷ giá cần được đối chiếu với ngày giao dịch; khi mở rộng phải xác định chính sách cho ngày thiếu tham chiếu và loại tỷ giá sử dụng. Dữ liệu thiếu không được tự thay bằng số 0 vì có thể làm sai kiểm toán hoặc gây chia cho 0.')

page('2.2.3. Đặc tả 4 bài toán nghiệp vụ trọng tâm')
h('a) Thanh toán chia tách nhiều phương thức',3)
p('Mỗi OrderDetail ghi giá trị dòng sau giảm giá. Mỗi OrderPayment ghi một khoản thanh toán và trạng thái. Với đơn COMPLETED, quy tắc hiện tại kiểm tra tổng tiền đơn bằng tổng line_total và bằng tổng tender_amount_vnd của thanh toán SUCCESS; giảm giá đầu đơn bằng tổng giảm giá dòng khi có đủ trường.')
equation('total_amount = Σ line_total = Σ successful_payment_vnd')
p('Voucher giảm giá làm giảm số phải trả và không được cộng lại như một khoản tiền thanh toán. Khi có hình thức voucher lưu trữ giá trị, cần mô hình nghiệp vụ riêng để tránh nhầm với phiếu giảm giá hiện tại.')
h('b) Chênh lệch tiền mặt ca và cảnh báo tỷ giá',3)
equation('expected_cash = opening_cash + Σ successful_cash_receipts')
equation('variance_amount = closing_cash − expected_cash')
p('Đây là công thức phạm vi hiện tại của ca đã đóng, dựa trên thanh toán CASH thành công thuộc đơn COMPLETED. Khi bổ sung hoàn tiền hoặc rút/nộp két, phải bổ sung dữ liệu nguồn và công thức tương ứng. Chênh lệch dương/âm là dấu hiệu cần xác minh, không tự kết luận nguyên nhân.')
equation('variance_pct = |applied_rate − benchmark_rate| / benchmark_rate × 100')
p('Module tỷ giá hiện phân loại CLEAN_FX khi độ lệch ≤1,5%; WARNING_FX khi >1,5% và ≤3%; SUSPICIOUS_FX khi >3%. Đây là ngưỡng mô phỏng trong code, không phải quy định tài chính. Cần kiểm chứng ngày hiệu lực tham chiếu trước khi sử dụng ngoài demo.')
h('c) Tiếp nhận và kiểm kê kho',3)
p('Theo dõi mức đáp ứng lượng đặt, hàng bị từ chối và chênh lệch kiểm kê theo kho. Đánh giá giao đúng hạn hoặc công nợ cần dữ liệu cam kết và chứng từ tài chính bổ sung. Không tự gộp số liệu kho vào snapshot cửa hàng.')
h('d) Đối soát POS với Fintech',3)
p('Đối soát dùng full outer join trên khóa tham chiếu chuẩn hóa. Phân biệt MATCHED_CLEAN, AMOUNT_MISMATCH, STATUS_CONFLICT, MISSING_IN_POS và MISSING_IN_GATEWAY; trường hợp không phân loại được có nhánh UNKNOWN. Thiếu bản ghi chỉ là trạng thái đối soát tại thời điểm dữ liệu được cung cấp, cần xét độ trễ và kỳ quyết toán.')

page('2.3. Thiết kế kiến trúc tổng thể và ngân sách tài nguyên',1)
h('2.3.1. Sơ đồ kiến trúc tổng thể hệ thống')
p('Kiến trúc tách nguồn, xử lý và lưu trữ, quản trị ngoại lệ và khai thác dữ liệu. Bronze lưu dữ liệu thô trên MinIO; Silver dùng Iceberg trên MinIO với Hadoop catalog; Gold phục vụ phân tích trên ClickHouse. Spark hiện chạy local[2], không mô tả như cụm phân tán đã triển khai.')
fig(8,'Kiến trúc tổng quan và phạm vi luồng xử lý dữ liệu')
p('Airflow gọi runner POS để thực thi tuần tự các bước. PostgreSQL phục vụ metadata Airflow, không phải kho dữ liệu nghiệp vụ. Superset kết nối ClickHouse. Java Steward trao đổi snapshot và quyết định qua MinIO; pipeline đọc quyết định khi chạy lại.')
p('Lựa chọn này phù hợp môi trường thực nghiệm giới hạn tài nguyên và giúp tách xử lý khỏi phục vụ báo cáo. Đánh đổi là nhiều thành phần cần vận hành, tính nhất quán xuyên nhiều bảng chưa được bảo đảm bởi một giao dịch chung và mở rộng đa nguồn cần hoàn thiện điều phối.')

page('2.3.2. Thiết kế vùng cách ly dữ liệu lỗi và vòng đời bản ghi')
h('a) Quy tắc kiểm soát chất lượng dữ liệu',3)
p('DQ POS được thực thi bằng biểu thức PySpark đọc từ YAML. Mỗi điều kiện được xử lý để giá trị NULL không bị bỏ qua như dữ liệu đạt. Một bản ghi có thể vi phạm nhiều quy tắc; số dòng vi phạm không đồng nghĩa số thực thể lỗi.')
cap('Bảng 2.12. Quy tắc DQ tiêu biểu theo mã triển khai')
table(['Mã / nhóm','Điều kiện chính','Xử lý'],[
('DQ_PRIMARY_KEY','Khóa chính của thực thể không NULL.','Ghi vi phạm, loại khỏi tập hợp lệ.'),
('DQ_CUST_01','Khách hàng có phone hoặc email.','Cách ly để bổ sung hoặc xác minh.'),
('DQ_OD_01–05','Số lượng >0; giá và tiền dòng không âm; giảm giá hợp lệ; line_total đúng công thức.','Loại dòng vi phạm; tiếp tục kiểm tra cân đối đơn.'),
('DQ_ORD_01–03','Tổng tiền, giảm giá không âm; trạng thái thuộc danh mục.','Ghi vi phạm theo đơn.'),
('DQ_PAY_01–02','Tiền VND không âm; trạng thái SUCCESS, FAILED hoặc PENDING.','Cách ly khoản vi phạm.'),
('DQ_RECON_01','Đơn COMPLETED khớp tổng dòng, tiền SUCCESS và giảm giá.','Ghi vi phạm ORDERS_RECONCILIATION; loại cha không hợp lệ.'),
('DQ_INV_01 / DQ_PB_01','Tồn không âm / giá bán lẻ dương.','Loại khỏi tập hợp lệ.'),
('DQ_PROCUREMENT_01','Ràng buộc dữ liệu và cân đối nhận hàng trong module kho.','Quarantine theo grain chứng từ/dòng.'),
('DQ_FX_FRAUD_01','Độ lệch tỷ giá thuộc nhóm >3%.','Ghi cảnh báo nghi vấn, cần xác minh.')],[3.5,7.5,5])
p('Quarantine POS có khóa logic gồm source_table, source_id và rule_code. Ledger lưu trong Iceberg; snapshot JSONL và quyết định Steward được trao đổi trên bucket Quarantine của MinIO. Việc đọc và ghi quyết định lỗi phải được báo rõ, không giả định quyết định đã lưu thành công.')

page('b) Vòng đời và tái kiểm tra bản ghi cách ly',3)
fig(9,'Luồng xử lý vi phạm và giới hạn tích hợp vòng đời')
p('Trạng thái open được sử dụng trong payload hiện tại; tập trạng thái hỗ trợ còn nhận các giá trị tương thích như OPEN hoặc PENDING. Không coi tên hiển thị trạng thái và hành động edit/ignore/reject là cùng một loại đối tượng.')
p('Sau edit, bản sửa được lưu bền vững cùng dữ liệu gốc và dữ liệu quan sát. Pipeline chỉ áp dụng khi không ghi đè một phiên bản nguồn mới ngoài phạm vi quyết định. Bản sửa được kiểm tra lại; đạt mới được cập nhật vào Silver, còn vi phạm tiếp tục được ghi nhận.')
p('Các hàm đánh giá EXPIRED, OUTDATED và APPROVED_WITH_EXCEPTION thể hiện một phần thiết kế vòng đời, nhưng chưa được nối đầy đủ vào runner chính. Vì vậy sơ đồ không khẳng định có tiến trình tự hết hạn sau 30 ngày, hàng đợi tái nạp riêng hoặc kho lưu trữ lạnh đã vận hành.')
p('Quyết định ignore có thể làm thay đổi danh sách hiển thị trong Steward nhưng không miễn trừ quy tắc để dữ liệu lỗi đi vào Silver. Nếu muốn hỗ trợ ngoại lệ được phê duyệt, cần thiết kế riêng phạm vi rule, người phê duyệt, thời hạn, phiên bản dữ liệu và dấu vết quyết định.')

page('2.3.3. Bảng phân bổ hạn mức tài nguyên bộ nhớ cho máy trạm 16 GB RAM')
p('Bảng 2.13 tổng hợp cấu hình mem_limit và mem_reservation hiện tại trong ba tệp Docker Compose. Quy đổi sử dụng 1 GiB = 1024 MiB; đây là ngân sách cấu hình, không phải kết quả đo mức tiêu thụ thực tế.')
cap('Bảng 2.13. Ngân sách bộ nhớ theo cấu hình Docker Compose')
table(['Dịch vụ','Vai trò','Limit MiB','Reservation MiB'],[
('SQL Server','Nguồn POS','1536','1024'),('MinIO','Lưu dữ liệu đối tượng','512','256'),('ClickHouse','Gold / OLAP','1536','1024'),('Airflow','Scheduler, web và tiến trình job','1536','1024'),('PostgreSQL','Metadata Airflow','256','128'),('Data Steward','Ứng dụng Java','512','256'),('Superset','Trực quan hóa','768','512'),('Tổng','Giới hạn cấu hình cộng gộp','6656','4224')],[3,6.5,3.25,3.25])
p('Tổng giới hạn tương đương 6,50 GiB; tổng reservation là 4,125 GiB. Các giá trị này không bao gồm hệ điều hành, Docker VM, trình soạn thảo hoặc tiến trình Spark chạy ngoài container. Reservation không chứng minh RAM vật lý đã được dành sẵn và tổng limit không chứng minh không có nguy cơ thiếu bộ nhớ.')
p('Spark được cấu hình local[2], driver/executor memory 512m, một executor core và bốn shuffle partitions. Cần đo RSS và bộ nhớ container khi thực thi thực tế; thông số heap JVM không đại diện toàn bộ bộ nhớ của tiến trình và Python worker.')
p('Vận hành theo pha: dựng nguồn và sinh dữ liệu; chạy pipeline; sau đó khai thác BI theo ngân sách tài nguyên. Không sử dụng tổng giới hạn để suy ra mọi dịch vụ có thể chạy đồng thời ổn định. Kịch bản đo cần ghi kích thước dữ liệu, số dịch vụ hoạt động, thời gian xử lý và mức RAM đỉnh.')

page('2.4. Thiết kế mô hình dữ liệu đa chiều tầng Gold',1)
p('Mô hình Gold trong DDL hiện tại gồm bảy chiều và năm Fact. Hình 2.10 biểu diễn Galaxy Schema bằng ma trận liên kết: nhiều Fact dùng chung chiều ngày, cửa hàng, khách hàng và các chiều chuyên biệt. Ký hiệu liên kết là tham chiếu logic trong mô hình phân tích, không phải ràng buộc FK vật lý tự thực thi tại ClickHouse.')
fig(10,'Galaxy Schema biểu diễn bằng ma trận liên kết Fact và Dimension')
p('Năm Fact đúng theo DDL là FACT_SALES, FACT_PAYMENT, FACT_INVENTORY, FACT_LOYALTY và FACT_CASHIER_SHIFT. payment_reconciliation thuộc kết quả xử lý Silver của module Fintech; không giả định có FACT_DAILY_RECONCILIATION hoặc CUSTOMER_360 trong DDL Gold hiện tại.')
p('Database gold dùng Atomic; các bảng được tạo bằng MergeTree và ORDER BY. DDL hiện chưa khai báo phân vùng tháng như một số thiết kế mở rộng. Quyết định bổ sung PARTITION BY phải dựa vào quy mô, mẫu truy vấn và chiến lược lưu giữ, không mô tả như cấu hình đã có.')
p('Mô hình ưu tiên các grain độc lập để tránh nhân đôi doanh thu khi ghép nhiều dòng hàng với nhiều khoản thanh toán. Tổng hợp doanh thu từ FACT_SALES, tổng hợp thanh toán từ FACT_PAYMENT; chỉ ghép sau khi đã đưa về grain phù hợp.')

page('2.4.1. Đặc tả 7 bảng chiều và cơ chế quản trị lịch sử')
cap('Bảng 2.14. Khóa và thuộc tính của các bảng chiều Gold')
table(['Bảng','Khóa thay thế / nghiệp vụ','Thuộc tính tiêu biểu'],[
('DIM_DATE','date_key / full_date','Ngày, tháng, quý, năm, tuần, ngày lễ.'),
('DIM_STORE','store_key / store_id','store_code, store_name, địa chỉ, city, region, status.'),
('DIM_PRODUCT','product_key / product_id','product_code, tên, category, supplier, unit, status.'),
('DIM_CUSTOMER','customer_key / customer_id','customer_code, full_name, phone, email, điểm và hạng nếu có.'),
('DIM_EMPLOYEE','employee_key / employee_id','full_name, position, store_id, status.'),
('DIM_PAYMENT_METHOD','payment_method_key / payment_method_id','method_code, method_name, provider, status.'),
('DIM_VOUCHER','voucher_key / voucher_id','Mã, tên, loại/giá trị giảm, giới hạn và ngày áp dụng.')],[4.5,5.5,6])
p('DIM_DATE là chiều tĩnh. Runner hiện gọi cơ chế SCD Type 2 cho sáu chiều còn lại, bao gồm Payment Method và Voucher. Chú thích Type 1 trong DDL của hai chiều này chưa đồng bộ với lời gọi triển khai; mô tả ở đây căn cứ luồng code, không kết luận chỉ từ chú thích SQL.')
p('Lịch sử dùng effective_from, effective_to, is_current và row_hash. Phép tra khóa dựa trên khoảng hiệu lực [effective_from, effective_to); khoảng cuối mở khi effective_to là NULL. Thiết kế kiểm tra khóa thay thế trùng, nhiều phiên bản hiện hành và khoảng hiệu lực chồng lấn.')
p('Thuộc tính được theo dõi phải được xác định theo từng chiều; có cột trong DDL không đồng nghĩa cột đó là tác nhân tạo phiên bản mới. Code hiện theo dõi các nhóm thuộc tính đã cấu hình, cần mở rộng nếu muốn lưu lịch sử thay đổi các thuộc tính khác.')
p('Thành viên chưa xác định có khóa 0 được dùng cho tham chiếu nghiệp vụ cho phép thiếu. Với khóa nghiệp vụ không NULL nhưng không tìm được phiên bản chiều có hiệu lực, job báo lỗi thay vì tự sinh khóa suy đoán. Thay đổi đến muộn hoặc ngoài thứ tự cần quy trình hiệu chỉnh lịch sử riêng.')

page('2.4.2. Đặc tả 5 bảng sự kiện tầng Gold')
cap('Bảng 2.15. Grain, chỉ số và khóa sắp xếp của các bảng Fact')
table(['Fact / grain','Chỉ số chính','ORDER BY hiện tại'],[
('FACT_SALES\nMột dòng hàng trên đơn.','quantity, unit_price, gross_amount, discount_amount, net_amount.','date_key, store_key, sales_key'),
('FACT_PAYMENT\nMột khoản thanh toán.','payment_amount, exchange_rate, amount_original, currency_code, status.','date_key, store_key, payment_key'),
('FACT_INVENTORY\nMột sản phẩm tại cửa hàng theo ngày snapshot.','quantity_on_hand, quantity_reserved, reorder_point, last_updated.','date_key, store_key, product_key'),
('FACT_LOYALTY\nMột biến động điểm thành viên.','points_change, points_balance, transaction_type, reference_order_id.','date_key, customer_key, loyalty_key'),
('FACT_CASHIER_SHIFT\nMột ca làm việc.','opening_cash, closing_cash, variance_amount, opened_at, closed_at.','date_key, store_key, shift_key')],[5.2,6.5,4.3])
p('FACT_SALES, FACT_CASHIER_SHIFT và FACT_INVENTORY nằm trong runner POS hiện tại. FACT_PAYMENT có module dựng riêng; FACT_LOYALTY có DDL nhưng chưa thấy bước nạp tương ứng trong runner. Cần phân biệt có bảng được thiết kế, có module và đã được điều phối tự động.')
p('Snapshot tồn kho giữ các ngày trước và thay thế snapshot cùng ngày theo khóa nghiệp vụ cửa hàng–sản phẩm. Không cộng tồn qua nhiều ngày để diễn giải thành tổng tồn. Với điểm thành viên, points_change là biến động còn points_balance là số dư; hai loại chỉ số có quy tắc tổng hợp khác nhau.')
p('Gold hiện chưa có trường diện tích cửa hàng hoặc giá vốn trong FACT_SALES như một số KPI định hướng. Vì vậy doanh thu/m² và lợi nhuận gộp chưa được coi là chỉ số đã tính được đầy đủ nếu thiếu dữ liệu bổ sung. Tương tự, chưa suy ra vòng quay tồn kho chỉ từ số lượng tồn.')

page('Ánh xạ dữ liệu và truy vết yêu cầu',3)
cap('Bảng 2.16. Ánh xạ nguồn tới mô hình phân tích')
table(['Nguồn / biến đổi','Đích','Kiểm soát và phạm vi'],[
('Store, Employees, Customers; chuẩn hóa thuộc tính và SCD.','DIM_STORE, DIM_EMPLOYEE, DIM_CUSTOMER.','Tra khóa theo thời điểm; một phiên bản hiện hành.'),
('Product + Category + Supplier; làm giàu thuộc tính.','DIM_PRODUCT.','Thay đổi thuộc tính danh mục cần phản ánh vào lịch sử.'),
('PaymentMethod, Voucher; cấu hình thuộc tính theo dõi.','DIM_PAYMENT_METHOD, DIM_VOUCHER.','Luồng triển khai hiện sử dụng SCD2.'),
('Orders + OrderDetail; chỉ đơn hợp lệ, tra chiều.','FACT_SALES.','Grain dòng hàng; tiền dòng đã sau giảm giá.'),
('CashierShift + Orders + OrderPayment + PaymentMethod.','FACT_CASHIER_SHIFT.','Chỉ CASH SUCCESS của đơn COMPLETED và ca đã đóng.'),
('Inventory; ngày lấy từ last_updated_at.','FACT_INVENTORY.','Giữ lịch sử snapshot; kho cần ánh xạ riêng.'),
('OrderPayment; quy đổi và tra chiều.','FACT_PAYMENT.','Module riêng, chưa thuộc chuỗi runner POS.'),
('LoyaltyPointHistory.','FACT_LOYALTY.','Đã có DDL; bước nạp tự động cần hoàn thiện.'),
('Sao kê + POS; join tham chiếu, so tiền/trạng thái.','Silver payment_reconciliation.','Kiểm tra dữ liệu trùng và giới hạn module demo.'),
('Online + POS Customers; chuẩn hóa số điện thoại.','Silver dim_customer_360.','Module mở rộng, cần kiểm chứng schema đầu vào.')],[6.3,4.2,5.5])
p('Đối với nghiệm thu, yêu cầu cân đối hóa đơn được truy tới DQ_RECON_01 và số tiền FACT_SALES; yêu cầu đối soát ca được truy tới variance_amount; yêu cầu xử lý ngoại lệ được truy tới quyết định Steward và kết quả tái kiểm tra; yêu cầu công bố an toàn được truy tới staging validation và EXCHANGE TABLES. Log và kết quả kiểm thử được bổ sung tại chương đánh giá.')

page('2.4.3. Bảng phân tích hợp nhất chân dung khách hàng đa kênh')
p('Customer 360 là module mở rộng để liên kết dữ liệu khách hàng POS và online. Luồng hiện có chuẩn hóa số điện thoại, ghép dữ liệu và tính các chỉ số chi tiêu. Đầu ra được ghi tại vùng Silver dim_customer_360; chưa khẳng định có bảng CUSTOMER_360 riêng trong Gold.')
fig(11,'Luồng hợp nhất khách hàng và ranh giới của module hiện tại')
p('Các trường đầu ra gồm unified_phone, is_omnichannel_customer, total_offline_spend, total_online_spend, total_clv và unified_loyalty_tier. total_clv hiện là tổng chi tiêu quan sát từ hai kênh, không phải giá trị vòng đời dự báo hoặc mô hình churn.')
p('Nguồn POS Customers hiện không cung cấp đầy đủ trường tổng chi tiêu mà module mở rộng mong đợi. Khi hoàn thiện cần tổng hợp chi tiêu từ giao dịch hợp lệ và kiểm chứng schema; không dùng dữ liệu fallback giả lập để khẳng định kết quả tích hợp nguồn thật.')
p('Số điện thoại chuẩn hóa là khóa ghép ứng viên, không phải bằng chứng định danh duy nhất tuyệt đối. Cần xử lý số dùng chung, số tái sử dụng, thiếu số và trùng dữ liệu. AOV chỉ được tính khi xác định rõ tổng số đơn hợp lệ; dự báo rời bỏ cần dữ liệu thời gian và phương pháp riêng.')

page('2.5. Thiết kế luồng xử lý dữ liệu và kịch bản tuần tự',1)
h('2.5.1. Sơ đồ tuần tự Pipeline nạp dữ liệu theo ngày')
p('Hình 2.12 mô tả thứ tự thực thi runner POS và cơ chế công bố từng bảng. Sơ đồ rút gọn các bước dựng chiều/Fact nhưng giữ điểm kiểm soát khóa, dữ liệu thô, DQ và staging.')
fig(12,'Tuần tự pipeline POS và công bố bảng Gold',width=6.05)
p('Khóa bận gây thất bại tác vụ để Airflow thử lại theo cấu hình. Trong Docker, đường dẫn khóa được truyền qua TCMART_PIPELINE_LOCK; giá trị mặc định của runner chỉ áp dụng khi không có cấu hình ghi đè. Chạy lại cần kiểm tra số liệu nghiệp vụ, không yêu cầu metadata thời gian xử lý phải giữ nguyên.')

page('2.5.2. Sơ đồ tuần tự quy trình đối soát chéo POS và Fintech')
p('Hình 2.13 trình bày module đối soát riêng. Khóa POS được lấy từ transaction_code hoặc TXN-order_id; đối chiếu với pos_reference_id của sao kê. Không ghép pos_reference_id với partner_transaction_id như hai trường có cùng ý nghĩa.')
fig(13,'Tuần tự module đối soát POS với sao kê Fintech',width=6.05)
p('Full outer join giữ các bản ghi chỉ có ở một phía. Sau đó so gross amount và trạng thái để phân loại. Trước khi tự động hóa, cần lọc đúng nhóm phương thức thanh toán, kiểm tra khóa trùng theo đối tác/giao dịch và thống nhất kỳ đối soát để tránh kết quả nhiều–nhiều hoặc cảnh báo sai do dữ liệu đến muộn.')
p('Module hiện có fallback tạo dữ liệu mô phỏng khi không đọc được POS. Đây là giới hạn cần kiểm soát khi dùng ngoài demo; lỗi đọc nguồn phải được tách khỏi trạng thái không có giao dịch. Luồng này không giả định có Notification & Audit Service, giao thức sFTP hoặc bảng Fact đối soát Gold đã triển khai.')

page('Tóm tắt chương 2',1)
p('Chương 2 xác định TC MART là bối cảnh mô phỏng để thiết kế nền tảng phân tích bán lẻ đa nguồn. Các bài toán trọng tâm gồm cân đối thanh toán, chênh lệch ca thu ngân, theo dõi giao nhận/kiểm kê và đối soát POS–Fintech. Mỗi kết quả sai lệch được diễn giải là thông tin cần xác minh, không tự động trở thành kết luận gian lận.')
p('Thiết kế sử dụng Bronze trên MinIO, Silver với Iceberg và Gold trên ClickHouse. DQ POS được thực hiện bằng PySpark và YAML; Steward lưu quyết định và bản sửa để pipeline kiểm tra lại. Công bố Gold sử dụng staging và EXCHANGE TABLES ở phạm vi từng bảng. Bảy chiều và năm Fact được mô tả theo DDL và luồng code hiện tại, có phân biệt phần thiết kế và phạm vi điều phối.')
p('Những giới hạn cần tiếp tục hoàn thiện gồm xác thực/phân quyền tập trung, tích hợp đầy đủ các nguồn vào điều phối, xử lý vòng đời EXPIRED/OUTDATED, bảo đảm nhất quán xuyên nhiều bảng, hoàn thiện Customer 360 và loại bỏ sự phụ thuộc fallback demo trong luồng nghiệp vụ. Các yêu cầu này được đặt làm cơ sở cho triển khai và kiểm thử ở các chương tiếp theo.')
cap('Bảng 2.17. Tóm tắt phạm vi hiện thực và phần cần hoàn thiện')
table(['Thành phần','Phạm vi được mô tả','Phần cần hoàn thiện'],[
('POS','Runner, incremental kết hợp snapshot, DQ, chiều và ba Fact trong chuỗi chính.','Chạy bù, phục hồi và đánh giá định lượng theo kịch bản.'),
('Đa nguồn','Có module thu thập và xử lý riêng.','Điều phối thống nhất; schema và kiểm soát fallback.'),
('Steward','Snapshot, edit/ignore/reject, tái kiểm tra bản sửa.','Danh tính, quyền, lịch sử kiểm toán và vòng đời tự động.'),
('Gold','7 chiều, 5 Fact theo DDL; công bố từng bảng.','Luồng nạp Loyalty, KPI mở rộng, nhất quán xuyên bảng.'),
('BI / vận hành','Cấu hình Superset và giới hạn tài nguyên.','Ảnh minh chứng dashboard, log và số đo thực nghiệm.')],[3,7,6])

# Keep template header/footer and original page-number mechanisms; sanitize heading colors.
for pp in doc.paragraphs:
    if pp.text and re.search(r'Bảng 2\.\d+',pp.text):
        for rr in pp.runs:
            rr.text=re.sub(r'Bảng 2\.(\d+)',lambda m:'Bảng 2.'+str(int(m.group(1))+1),rr.text)
    for rr in pp.runs:
        rr.font.name='Times New Roman';rr.font.color.rgb=RGBColor(0,0,0)
    if pp.style.name.startswith('Heading') or pp.style.name=='Title':
        pp.paragraph_format.first_line_indent=Cm(0)
        ppPr=pp._p.get_or_add_pPr();bord=ppPr.find(qn('w:pBdr'))
        if bord is not None:ppPr.remove(bord)
doc.core_properties.title='Chương 2 Phân tích nghiệp vụ và thiết kế hệ thống TC MART Data Lakehouse'
doc.core_properties.subject='Phân tích yêu cầu và thiết kế theo phạm vi mã nguồn hiện tại'
doc.save(OUT)
print(OUT)
print('paragraphs',len(doc.paragraphs),'tables',len(doc.tables),'figures',len(doc.inline_shapes))
