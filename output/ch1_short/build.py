from pathlib import Path
from docx import Document
from docx.shared import Cm, Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import re,json

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/'Docs/7.Tài liệu báo cáo'
FIG=REPORT/'Hình ảnh/Chuong_1_Ve_Lai'
doc=Document()
s=doc.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7)
s.top_margin=Cm(2);s.bottom_margin=Cm(2);s.left_margin=Cm(3);s.right_margin=Cm(2)
for n in ['Normal','Title','Heading 1','Heading 2','Caption']:
 st=doc.styles[n];st.font.name='Times New Roman';st.font.size=Pt(13);st.font.color.rgb=RGBColor(0,0,0)
 rf=st.element.get_or_add_rPr().get_or_add_rFonts()
 for a in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+a),'Times New Roman')
 for a in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:rf.attrib.pop(qn('w:'+a),None)
 st.paragraph_format.space_after=Pt(6);st.paragraph_format.line_spacing=1.2
doc.styles['Normal'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
doc.styles['Normal'].paragraph_format.first_line_indent=Cm(.7)
doc.styles['Title'].font.size=Pt(16);doc.styles['Title'].font.bold=True
for n in ['Heading 1','Heading 2']:
 st=doc.styles[n];st.font.bold=True;st.paragraph_format.keep_with_next=True;st.paragraph_format.space_before=Pt(8)
doc.styles['Caption'].font.size=Pt(11);doc.styles['Caption'].font.italic=True
for st in doc.styles:
 for e in st.element.xpath('.//w:pBdr'):e.getparent().remove(e)

def p(t):return doc.add_paragraph(t)
def h(t,level=2):return doc.add_paragraph(t,'Heading '+str(level))
def page(t,level=2):
 x=h(t,level);x.paragraph_format.page_break_before=True
def caption(t):
 x=doc.add_paragraph(t,'Caption');x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.paragraph_format.first_line_indent=Cm(0)
 return x
def fig(path,num,title,width=6.2):
 x=doc.add_paragraph();x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.paragraph_format.keep_with_next=True
 x.paragraph_format.first_line_indent=Cm(0);x.add_run().add_picture(str(path),width=Inches(width))
 x._p.xpath('.//wp:docPr')[0].set('descr',title)
 caption(f'Hình 1.{num}. {title}')
def table(title,headers,rows,widths):
 c=caption(title);c.paragraph_format.keep_with_next=True
 t=doc.add_table(rows=1,cols=len(headers));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for col,w in zip(t.columns,widths):col.width=Cm(w)
 for c,v in zip(t.rows[0].cells,headers):c.text=v
 for row in rows:
  for c,v in zip(t.add_row().cells,row):c.text=v
 for i,row in enumerate(t.rows):
  pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if i==0:pr.append(OxmlElement('w:tblHeader'))
  for j,c in enumerate(row.cells):
   c.width=Cm(widths[j]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   cp=c._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
   for name in ['top','left','bottom','right']:
    e=OxmlElement('w:'+name);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');b.append(e)
   cp.append(b)
   if i==0:
    e=OxmlElement('w:shd');e.set(qn('w:fill'),'E7EBEE');cp.append(e)
   m=OxmlElement('w:tcMar')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:w'),'80');e.set(qn('w:type'),'dxa');m.append(e)
   cp.append(m)
   for pp in c.paragraphs:
    pp.paragraph_format.first_line_indent=Cm(0);pp.paragraph_format.line_spacing=1.05;pp.paragraph_format.space_after=Pt(4)
    pp.alignment=WD_ALIGN_PARAGRAPH.LEFT
    for r in pp.runs:r.font.name='Times New Roman';r.font.size=Pt(11);r.bold=i==0


# Page 1.
t=doc.add_paragraph('CHƯƠNG 1\nTỔNG QUAN VÀ CƠ SỞ LÝ THUYẾT','Title');t.alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Chương này trình bày những kiến thức làm nền tảng cho thiết kế TC MART Data Lakehouse: đặc trưng dữ liệu bán lẻ, kiến trúc phân tầng, mô hình dữ liệu chiều và vai trò của các công nghệ được lựa chọn. Nội dung tập trung vào các khái niệm được sử dụng trực tiếp trong hệ thống.')
h('1.1. Tổng quan phân tích dữ liệu ngành bán lẻ',1)
h('1.1.1. Quy trình vận hành và đặc trưng dữ liệu chuỗi siêu thị bán lẻ')
p('TC MART là mô hình bán lẻ giả định phục vụ đồ án. Dữ liệu khách hàng, hàng hóa, giao dịch, chứng từ kho và sao kê được sinh mô phỏng để nghiên cứu và kiểm thử; không đại diện số liệu của doanh nghiệp thực tế.')
p('Quá trình vận hành tạo dữ liệu ở nhiều bộ phận. Kho tiếp nhận hàng và kiểm kê; POS ghi hóa đơn, dòng hàng và ca thu ngân; kênh online ghi đơn hàng và sự kiện; bộ phận tài chính đối chiếu thanh toán. Hình 1.1 thể hiện mối liên hệ giữa các hoạt động này.')
fig(FIG/'Hinh_1_1_Quy_trinh_van_hanh_ban_le.png',1,'Quy trình vận hành và dữ liệu bán lẻ')
h('1.1.2. Các bài toán số liệu nghiệp vụ nhạy cảm trong bán lẻ')
p('Những yêu cầu chính gồm kiểm tra tổng tiền hóa đơn với các khoản thanh toán; tính thiếu hoặc thừa tiền mặt của ca; đối soát POS với sao kê; theo dõi chênh lệch giao nhận, kiểm kê và tỷ giá. Các sai lệch là thông tin để xác minh, chưa đủ căn cứ kết luận gian lận. Muốn phân tích đúng, hệ thống phải thống nhất khóa tham chiếu, thời gian, đơn vị và trạng thái giao dịch giữa các nguồn.')

# Page 2.
page('1.2. Quá trình phát triển kiến trúc dữ liệu từ Data Warehouse đến Data Lakehouse',1)
h('1.2.1. Kiến trúc kho dữ liệu truyền thống Data Warehouse')
p('Data Warehouse tổ chức dữ liệu đã được tích hợp theo cấu trúc xác định để phục vụ báo cáo và phân tích. Dữ liệu thường được làm sạch và chuyển đổi trước khi đưa vào mô hình đích, theo cách tiếp cận schema-on-write. Điểm mạnh là cấu trúc và quy tắc nghiệp vụ được kiểm soát; đánh đổi là cần thiết kế tích hợp và thích ứng khi nguồn thay đổi.')
h('1.2.2. Kiến trúc hồ dữ liệu Data Lake')
p('Data Lake tiếp nhận dữ liệu ở nhiều định dạng và giữ bản gốc để phục vụ các nhu cầu xử lý khác nhau. Cách tiếp cận schema-on-read cho phép áp dụng cấu trúc khi khai thác. Tuy nhiên, lưu được nhiều dữ liệu không đồng nghĩa dữ liệu đã sẵn sàng cho báo cáo; vẫn cần catalog, quy tắc chất lượng và quản lý quyền truy cập.')
fig(FIG/'Hinh_1_2_Kien_truc_DWH_Lake_Lakehouse.png',2,'Các hướng phát triển kiến trúc dữ liệu')
p('Data Lakehouse bổ sung cơ chế quản lý bảng và metadata trên nền lưu trữ của lake để kết hợp lưu trữ linh hoạt với quản trị và phân tích. Các kiến trúc cùng tồn tại; khả năng giao dịch và truy vấn phụ thuộc công nghệ cụ thể, không thể suy ra chỉ từ tên mô hình.')
table('Bảng 1.1. So sánh định hướng tổ chức dữ liệu',['Mô hình','Trọng tâm','Yêu cầu cần kiểm soát'],[
 ('Data Warehouse','Dữ liệu tích hợp, có cấu trúc, phục vụ phân tích.','Lược đồ đích và thay đổi nghiệp vụ.'),
 ('Data Lake','Lưu dữ liệu thô đa định dạng.','Khả năng tìm kiếm, chất lượng và truy vết.'),
 ('Data Lakehouse','Quản lý bảng trên lake và khai thác phân tích.','Định dạng bảng, catalog và engine xử lý.')],[3.2,6.8,6])

# Page 3.
page('1.2.3. Kiến trúc Data Lakehouse và mô hình phân tầng Medallion')
p('Theo cách tiếp cận Lakehouse được Armbrust và cộng sự trình bày tại CIDR 2021, dữ liệu trên nền lưu trữ mở có thể được bổ sung các khả năng quản lý để phục vụ nhiều nhu cầu phân tích. Trong đề tài, mô hình Medallion được dùng để phân chia trách nhiệm xử lý thành Bronze, Silver và Gold.')
fig(ROOT/'output/ch1_redraw/original/image3.png',3,'Mô hình Medallion trong Data Lakehouse (Nguồn Databricks)')
p('Bronze là vùng dữ liệu thô, giữ dữ liệu tiếp nhận cùng thông tin nguồn và lượt nạp. Khi quy tắc làm sạch thay đổi, dữ liệu gốc cho phép xử lý lại mà không phụ thuộc hoàn toàn vào việc trích xuất nguồn lần nữa. Việc bảo vệ khỏi sửa hoặc xóa còn phụ thuộc chính sách lưu trữ và quyền truy cập.')
p('Silver chứa dữ liệu đã chuẩn hóa kiểu, định danh và định dạng, đồng thời được kiểm tra theo các quy tắc đã xác định. Ví dụ, số lượng bán phải dương và tiền dòng phải phù hợp với số lượng, giá và giảm giá. Những vi phạm cần được ghi nhận để xử lý thay vì âm thầm bỏ qua.')
p('Gold tổ chức dữ liệu theo nhu cầu phân tích, thường gồm các bảng chiều, bảng sự kiện và bảng tổng hợp. Người dùng khai thác doanh thu, tồn kho hoặc chênh lệch ca từ mô hình này, thay vì tự ghép các tệp nguồn khác nhau.')
p('Ba tầng biểu thị mức độ chuẩn bị dữ liệu, không bắt buộc phải dùng ba hệ quản trị riêng. Trong thiết kế TC MART, MinIO lưu dữ liệu đối tượng, Iceberg quản lý bảng Silver và ClickHouse phục vụ Gold. Hình tham khảo minh họa nguyên lý chung; các ký hiệu streaming và Delta Lake không có nghĩa đề tài đã triển khai những thành phần đó.')

# Page 4.
page('1.3. Phương pháp luận mô hình hóa dữ liệu chiều',1)
p('Mô hình hóa dữ liệu chiều theo phương pháp Kimball bắt đầu từ quy trình kinh doanh và câu hỏi phân tích. Trình tự thiết kế gồm chọn quy trình, xác định mức chi tiết của một dòng dữ liệu, chọn các chiều mô tả và xác định số đo. Cách tiếp cận này giúp mô hình đích xuất phát từ nhu cầu sử dụng thay vì chỉ sao chép cấu trúc nguồn.')
h('1.3.1. Khái niệm bảng sự kiện Fact và bảng chiều Dimension')
p('Bảng sự kiện (Fact) lưu số đo của một hoạt động hoặc trạng thái nghiệp vụ. Bảng chiều (Dimension) cung cấp ngữ cảnh như sản phẩm, cửa hàng, khách hàng và thời gian. Chẳng hạn, số tiền bán là số đo; sản phẩm nào được bán, ở đâu và ngày nào là các chiều phân tích.')
p('Mức chi tiết, hay grain, xác định một dòng trong Fact đại diện cho gì. Với bán hàng chi tiết, một dòng có thể đại diện cho một dòng sản phẩm trên hóa đơn. Với tồn kho, một dòng có thể là số tồn của một sản phẩm tại một cửa hàng vào một ngày. Xác định grain trước giúp tránh trộn dữ liệu có mức chi tiết khác nhau.')
table('Bảng 1.2. Loại số đo và nguyên tắc tổng hợp',['Loại số đo','Ví dụ','Cách sử dụng'],[
 ('Cộng được','Số lượng bán, tiền bán.','Cộng theo các chiều phù hợp khi không trùng sự kiện và thống nhất đơn vị.'),
 ('Cộng được theo một số chiều','Tồn kho cuối ngày.','Có thể cộng giữa sản phẩm/cửa hàng; không cộng nhiều ngày để diễn giải thành tồn cuối kỳ.'),
 ('Không cộng trực tiếp','Tỷ lệ, đơn giá.','Tính lại từ các thành phần theo đúng công thức.')],[4,4.5,7.5])
p('Fact giao dịch ghi từng biến cố; Fact snapshot định kỳ ghi trạng thái ở các kỳ xác định; Fact snapshot tích lũy theo dõi các mốc của một quy trình. Loại Fact được chọn theo nhu cầu phân tích, không chỉ theo cách dữ liệu được xuất ra tệp.')
p('Dimension sử dụng khóa nghiệp vụ để nhận biết đối tượng từ nguồn và khóa thay thế để định danh bản ghi trong kho. Khi quản lý lịch sử, cùng một đối tượng có thể có nhiều khóa thay thế cho các phiên bản khác nhau; Fact cần tham chiếu phiên bản phù hợp với thời điểm sự kiện.')

# Page 5.
page('1.3.2. Mô hình hình sao Star Schema và ưu thế trong xử lý phân tích')
p('Star Schema đặt Fact ở trung tâm và liên kết trực tiếp với các Dimension. Hình 1.4 minh họa mô hình bán hàng: mỗi dòng FACT_SALES lưu số đo của một dòng hóa đơn, được mô tả theo ngày, cửa hàng, khách hàng, sản phẩm, nhân viên và voucher.')
fig(FIG/'Hinh_1_4_Mo_hinh_hinh_sao.png',4,'Cấu trúc hình sao phục vụ phân tích bán hàng')
p('Một hóa đơn có ba dòng sản phẩm tạo ba dòng tương ứng trong Fact. Tổng hợp tiền bán theo cửa hàng sử dụng khóa cửa hàng; phân tích theo nhóm hàng sử dụng chiều sản phẩm. Khi đếm hóa đơn, phải đếm mã hóa đơn riêng biệt thay vì đếm số dòng Fact.')
p('Tách dòng hàng và khoản thanh toán thành các Fact riêng giúp giữ đúng mức chi tiết. Nếu một hóa đơn có ba dòng hàng và hai khoản thanh toán, nối trực tiếp hai tập dữ liệu có thể tạo sáu dòng và làm nhân đôi số tiền. Cần tổng hợp về cùng grain trước khi đối chiếu.')
p('Khi nhiều Fact dùng chung Dimension đã được thống nhất, mô hình tạo thành Galaxy Schema. Lợi ích chính là cách hiểu nhất quán về các đối tượng và thuận tiện cho truy vấn nghiệp vụ; hiệu năng cụ thể vẫn cần được đo trên cấu hình và dữ liệu thực nghiệm.')

# Page 6.
page('1.3.3. Quản trị biến động thuộc tính lịch sử với kỹ thuật SCD')
p('Slowly Changing Dimension (SCD) là kỹ thuật quản lý thay đổi thuộc tính chiều. Type 1 ghi đè giá trị cũ khi không cần lịch sử. Type 2 đóng phiên bản cũ và tạo phiên bản mới khi cần giữ ngữ cảnh quá khứ. Ví dụ, việc phân loại lại một sản phẩm không nên làm thay đổi cách diễn giải doanh thu của các kỳ trước.')
fig(FIG/'Hinh_1_5_Co_che_SCD_Type_2.png',5,'Ví dụ quản lý phiên bản chiều bằng SCD Type 2')
p('Trong ví dụ, sản phẩm SP001 được chuyển nhóm ngày 20/11/2026. Bản cũ mang khóa 10015 kết thúc hiệu lực tại thời điểm chuyển; bản mới mang khóa 10482 bắt đầu cùng thời điểm và có cờ hiện hành bằng 1. Hai dòng cùng khóa nghiệp vụ nhưng khác khóa thay thế.')
p('Khoảng hiệu lực được hiểu là [từ, đến), nghĩa là bao gồm thời điểm bắt đầu và không bao gồm thời điểm kết thúc. Sự kiện trước ngày chuyển liên kết bản cũ; sự kiện từ thời điểm chuyển liên kết bản mới. Phiên bản chưa kết thúc có thể biểu diễn bằng mốc tối đa quy ước hoặc NULL; triển khai TC MART dùng effective_to bằng NULL cho khoảng mở.')
p('Có thể so sánh mã băm của nhóm thuộc tính cần theo dõi để nhận biết thay đổi. Mã băm hỗ trợ phát hiện khác biệt, không tự thay thế thiết kế lịch sử. Cần bảo đảm một phiên bản hiện hành cho mỗi khóa nghiệp vụ, khoảng hiệu lực không chồng lấn và quy tắc rõ cho dữ liệu đến muộn.')

# Page 7.
page('1.4. Khảo sát các công nghệ cốt lõi trong hệ thống',1)
p('Các công nghệ được lựa chọn theo trách nhiệm lưu trữ, xử lý, điều phối, phục vụ phân tích và quản trị ngoại lệ. Phần này giới thiệu vai trò và cơ sở lựa chọn; cấu hình dịch vụ và các bước triển khai được trình bày ở Chương 3.')
h('1.4.1. Hệ thống lưu trữ đối tượng MinIO')
p('MinIO cung cấp cơ chế lưu đối tượng và giao diện tương thích S3, phù hợp lưu tệp dữ liệu ở nhiều định dạng. Trong đề tài, các vùng Bronze, Silver và Quarantine được tổ chức trên nền lưu trữ này. Spark và ứng dụng Java truy cập dữ liệu qua các thư viện kết nối phù hợp.')
p('Lựa chọn MinIO giúp mô phỏng môi trường lưu trữ đối tượng trên máy trạm và tách việc lưu tệp khỏi logic tính toán. Tuy nhiên, tính tương thích giao diện không có nghĩa mọi khả năng bảo mật, hiệu năng hoặc vận hành giống nhau giữa các nhà cung cấp. Chính sách quyền, lưu giữ và bảo vệ dữ liệu gốc vẫn cần cấu hình riêng.')
h('1.4.2. Định dạng tệp lưu trữ hướng cột Apache Parquet')
p('Parquet tổ chức dữ liệu theo cột để hỗ trợ đọc các thuộc tính cần thiết trong truy vấn phân tích. Các kỹ thuật mã hóa, nén và metadata giúp giảm lượng dữ liệu phải đọc trong những trường hợp phù hợp. Lợi ích thực tế phụ thuộc kiểu dữ liệu, cách ghi tệp và điều kiện truy vấn; không giả định một tỷ lệ nén cố định.')
p('Cần phân biệt Parquet với Apache Iceberg. Parquet là định dạng tệp; Iceberg quản lý bảng thông qua metadata và snapshot trên các tệp dữ liệu. Với Silver cần cập nhật hoặc hợp nhất bản ghi, lớp quản lý bảng giúp engine nhận biết tập tệp thuộc trạng thái bảng được đọc hoặc ghi.')
table('Bảng 1.3. Vai trò của các thành phần lưu trữ',['Thành phần','Trách nhiệm','Liên hệ trong đề tài'],[
 ('MinIO','Lưu đối tượng theo bucket và key.','Hạ tầng lưu tệp và metadata.'),
 ('Parquet','Biểu diễn dữ liệu theo cột trong tệp.','Dữ liệu POS Bronze và tệp dữ liệu phân tích.'),
 ('Iceberg','Quản lý trạng thái và metadata bảng.','Bảng Silver được Spark đọc và cập nhật.')],[3,6.5,6.5])
p('Cách phân chia này tránh nhầm lưu trữ đối tượng với hệ quản trị bảng: chỉ đặt tệp Parquet lên MinIO chưa tự tạo thành bảng có cơ chế cập nhật và quản lý phiên bản. Catalog, đường dẫn lưu trữ và engine phải được cấu hình thống nhất.')

# Page 8.
page('1.4.3. Động cơ tính toán phân tán Apache Spark')
p('Apache Spark cung cấp mô hình xử lý dữ liệu bằng DataFrame và SQL. PySpark cho phép viết các bước đọc nguồn, chuẩn hóa, ghép bảng, tổng hợp và kiểm tra quy tắc bằng Python, trong khi Spark thực thi kế hoạch xử lý tương ứng.')
p('Trong TC MART, Spark thực hiện các tác vụ trích xuất POS, xử lý dữ liệu đa nguồn, kiểm tra chất lượng, dựng chiều và Fact. Khả năng mô tả chuỗi biến đổi trên bảng phù hợp bài toán cần kết hợp nhiều nguồn và áp dụng chung quy tắc dữ liệu.')
p('Bộ tối ưu truy vấn phân tích biểu thức và lược đồ, tối ưu kế hoạch logic rồi lựa chọn kế hoạch vật lý. Những cơ chế như chỉ đọc cột cần thiết hoặc đẩy điều kiện lọc có thể giảm công việc xử lý. Hiệu quả phụ thuộc truy vấn, thống kê và nguồn dữ liệu; không coi tối ưu tự động là bảo đảm mọi tác vụ chạy nhanh.')
p('Spark có khả năng vận hành phân tán, nhưng môi trường hiện tại chạy local[2] trên máy trạm. Vì vậy, đánh giá cần căn cứ cấu hình thực nghiệm và giới hạn bộ nhớ, không diễn giải như kết quả của cụm nhiều nút.')
h('1.4.4. Cơ sở dữ liệu phân tích hướng cột ClickHouse')
p('ClickHouse được chọn làm tầng phục vụ Gold. Cách lưu trữ hướng cột và thực thi truy vấn phân tích phù hợp các thao tác lọc, nhóm và tổng hợp trên bảng Fact. Dashboard sử dụng dữ liệu đã tổ chức theo nghiệp vụ thay vì truy cập trực tiếp mọi nguồn tác nghiệp.')
p('Các bảng Gold hiện dùng MergeTree và khóa sắp xếp ORDER BY. Cách sắp xếp cùng chỉ mục thưa giúp engine giới hạn phạm vi dữ liệu cần đọc khi điều kiện truy vấn phù hợp. Khóa sắp xếp không thay thế ràng buộc duy nhất; tính duy nhất của grain vẫn cần được pipeline kiểm tra.')
p('Khi nạp kết quả mới, bảng tạm được dùng để chuẩn bị và kiểm tra trước khi hoán đổi với bảng phục vụ. Đây là quyết định triển khai nhằm giảm nguy cơ báo cáo đọc dữ liệu đang nạp dở. Phạm vi nguyên tử là từng bảng; việc đồng bộ nhiều bảng cần được đánh giá riêng.')
p('ClickHouse đảm nhiệm phục vụ phân tích, còn MinIO và Iceberg đảm nhiệm các lớp lưu dữ liệu trên lake. Việc kết hợp hai vai trò cho phép giữ dữ liệu gốc và dữ liệu chuẩn hóa, đồng thời tổ chức đầu ra phù hợp báo cáo. Đánh đổi là phải vận hành và duy trì nhất quán giữa các thành phần.')

# Page 9.
page('1.4.5. Nền tảng điều phối luồng công việc Apache Airflow')
p('Airflow mô tả luồng công việc bằng đồ thị có hướng không chu trình (DAG). Scheduler xác định tác vụ sẵn sàng theo lịch và quan hệ phụ thuộc; executor thực thi; cơ sở dữ liệu metadata lưu trạng thái và lịch sử; giao diện web hỗ trợ theo dõi kết quả.')
p('Trong đề tài, Airflow gọi runner POS theo ngày xử lý; runner thực hiện các bước tuần tự dưới khóa chung. PostgreSQL lưu metadata của Airflow. Airflow chịu trách nhiệm điều phối, còn logic đọc, làm sạch và tính toán thuộc các job; sự tách biệt này giúp theo dõi lỗi và tổ chức chạy lại.')
p('Cơ chế thử lại không tự làm tác vụ trở nên lũy đẳng. Job phải được thiết kế để chạy lại cùng dữ liệu mà không nhân đôi số liệu nghiệp vụ. Khả năng này cần được kiểm tra bằng đối chiếu kết quả trước và sau khi chạy lại.')
h('1.4.6. Nền tảng trực quan hóa dữ liệu Apache Superset')
p('Superset cung cấp giao diện truy vấn, biểu đồ và dashboard. Kết nối tới ClickHouse cho phép người dùng phân tích dữ liệu Gold theo thời gian, cửa hàng, sản phẩm hoặc các chiều liên quan. Các chỉ số dùng trên nhiều biểu đồ cần có định nghĩa thống nhất.')
p('Dashboard chỉ phản ánh dữ liệu và phép tổng hợp được cung cấp. Vì vậy phải xác định rõ công thức, bộ lọc, thời điểm cập nhật và grain trước khi trực quan hóa. Caching có thể là lựa chọn tối ưu, nhưng không mặc định hệ thống hiện tại đã triển khai Redis hoặc đạt một thời gian phản hồi cụ thể.')
h('1.4.7. Ứng dụng quản trị dữ liệu cách ly với Java Spring Boot')
p('Spring Boot được sử dụng để xây dựng ứng dụng Data Steward. Người xử lý xem snapshot vi phạm trên MinIO, kiểm tra dữ liệu gốc và lưu bản sửa hoặc quyết định xử lý. Ứng dụng tách phần tiếp nhận yêu cầu, xử lý nghiệp vụ và truy cập lưu trữ để dễ bảo trì.')
p('Lưu bản sửa chưa đồng nghĩa bản ghi được chấp nhận vào Silver. Pipeline phải đọc và kiểm tra lại bản sửa; chỉ dữ liệu đạt quy tắc mới được đưa vào tập hợp lệ. Các thao tác ignore và reject có ý nghĩa riêng, không được diễn giải thành phê duyệt cưỡng bức để bỏ qua mọi kiểm tra.')

# Page 10.
page('1.4.8. Hệ sinh thái công nghệ tổng thể TC MART Data Lakehouse')
p('Hình 1.6 tóm tắt vai trò của các công nghệ theo hành trình dữ liệu. SQL Server cung cấp nguồn POS; MinIO giữ dữ liệu đối tượng; Spark xử lý; ClickHouse phục vụ phân tích; Airflow điều phối; Superset và Data Steward phục vụ các nhóm người dùng khác nhau.')
fig(FIG/'Hinh_1_10_He_sinh_thai_cong_nghe.png',6,'Hệ sinh thái công nghệ TC MART Data Lakehouse')
p('Parquet và Iceberg không phải dịch vụ tương đương SQL Server hoặc ClickHouse. Chúng lần lượt là định dạng tệp và lớp quản lý bảng, được kết hợp với lưu trữ MinIO và engine Spark. Phân biệt các vai trò giúp giải thích đúng nơi dữ liệu được lưu, nơi dữ liệu được xử lý và nơi người dùng khai thác.')
p('Kiến trúc này phù hợp mục tiêu thực nghiệm xử lý theo lô và sử dụng các thành phần có thể triển khai trên máy trạm. Điều phối tập trung, truy vết dữ liệu và quy tắc kiểm tra giúp kiểm soát luồng xử lý; khả năng chịu tải, phục hồi và hiệu năng phải được chứng minh bằng kịch bản kiểm thử cụ thể.')
h('Tóm tắt chương 1',1)
p('Chương 1 đã trình bày nhu cầu tích hợp và kiểm soát dữ liệu bán lẻ, nguyên lý phân tầng Bronze–Silver–Gold, phương pháp thiết kế Fact–Dimension và quản lý lịch sử SCD. Các công nghệ được giới thiệu theo vai trò và đánh đổi trong hệ thống, làm cơ sở cho phân tích yêu cầu và thiết kế ở Chương 2, triển khai ở Chương 3 và kiểm thử ở Chương 4.')

doc.core_properties.title='Chương 1 Tổng quan và cơ sở lý thuyết'
doc.core_properties.subject='TC MART Data Lakehouse'
out=REPORT/'01_Chuong_1_Tong_Quan_Va_Co_So_Ly_Thuyet_Rut_Gon.docx'
doc.save(out)
original=Document(REPORT/'01_Chuong_1_Tong_Quan_Va_Co_So_Ly_Thuyet_Hinh_Ve_Lai.docx')
def alltext(d):return '\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(c.text for t in d.tables for r in t.rows for c in r.cells)
old,new=alltext(original),alltext(doc)
stats={'original_words':len(old.split()),'revised_words':len(new.split()),'original_chars':len(old),'revised_chars':len(new),'figures':len(doc.inline_shapes),'tables':len(doc.tables),'font_size_pt':13}
(Path(__file__).parent/'validation.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
print(out);print(json.dumps(stats,ensure_ascii=False))
