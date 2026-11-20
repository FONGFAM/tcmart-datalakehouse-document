from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

root=Path(__file__).resolve().parents[2]
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.top_margin=Cm(2);sec.bottom_margin=Cm(2)
sec.left_margin=Cm(3);sec.right_margin=Cm(2)
for name in ['Normal','Title','Heading 1','List Bullet']:
    st=doc.styles[name];st.font.name='Times New Roman';st.font.size=Pt(13)
    st.font.color.rgb=RGBColor(0,0,0)
    fonts=st.element.get_or_add_rPr().get_or_add_rFonts()
    for key in ['ascii','hAnsi','eastAsia','cs']:fonts.set(qn('w:'+key),'Times New Roman')
    for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme','csTheme']:
        fonts.attrib.pop(qn('w:'+key),None)
    st.paragraph_format.space_after=Pt(6)
    st.paragraph_format.line_spacing=1.15
doc.styles['Normal'].paragraph_format.first_line_indent=Cm(.7)
doc.styles['Normal'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
doc.styles['Title'].font.size=Pt(16);doc.styles['Title'].font.bold=True
doc.styles['Title'].paragraph_format.space_after=Pt(12)
doc.styles['Heading 1'].font.bold=True
doc.styles['Heading 1'].paragraph_format.space_before=Pt(8)
doc.styles['Heading 1'].paragraph_format.keep_with_next=True
doc.styles['Heading 1'].paragraph_format.keep_together=True
doc.styles['List Bullet'].paragraph_format.left_indent=Cm(.5)
doc.styles['List Bullet'].paragraph_format.first_line_indent=Cm(-.25)
doc.styles['List Bullet'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY

def p(t):return doc.add_paragraph(t)
def h(t):return doc.add_paragraph(t,'Heading 1')
def bullet(t,bold_prefix=False):
    x=doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        a,b=t.split(':',1);x.add_run(a+':').bold=True;x.add_run(b)
    else:x.add_run(t)

x=doc.add_paragraph('PHẦN MỞ ĐẦU','Title');x.alignment=WD_ALIGN_PARAGRAPH.CENTER
h('1. Lý do chọn đề tài')
p('Sự phát triển của bán lẻ đa kênh làm gia tăng dữ liệu từ hệ thống bán hàng tại quầy, thương mại điện tử, kho vận và đối tác thanh toán. Dữ liệu phân tán, khác biệt về cấu trúc và chất lượng gây khó khăn cho việc tổng hợp báo cáo, kiểm soát tồn kho và đối soát tài chính.')
p('Kiến trúc Data Lakehouse kết hợp khả năng lưu trữ linh hoạt của Data Lake với quản trị dữ liệu và phân tích của Data Warehouse. Mô hình phân tầng Medallion gồm Bronze, Silver và Gold giúp tổ chức dữ liệu từ dạng thô đến dữ liệu phục vụ nghiệp vụ.')
x=p('Từ nhu cầu đó, đề tài ')
x.add_run('“Nghiên cứu, xây dựng hệ thống Data Lakehouse cho hệ thống cửa hàng TC MART bán lẻ đa kênh”').bold=True
x.add_run(' được thực hiện nhằm tích hợp dữ liệu đa nguồn, kiểm soát chất lượng và hỗ trợ phân tích hoạt động bán lẻ.')
h('2. Mục tiêu nghiên cứu')
p('Mục tiêu tổng quát là xây dựng nền tảng dữ liệu tập trung phục vụ đối soát, quản trị chất lượng và phân tích nghiệp vụ cho mô hình bán lẻ TC MART.')
p('Các mục tiêu cụ thể gồm:')
for t in [
'Nghiên cứu kiến trúc Data Lakehouse, mô hình Medallion và phương pháp mô hình hóa dữ liệu chiều Kimball.',
'Xây dựng các luồng tiếp nhận dữ liệu POS, kho vận, thương mại điện tử, sao kê thanh toán và tỷ giá.',
'Thiết lập quy tắc kiểm tra chất lượng, vùng cách ly dữ liệu lỗi và ứng dụng Data Steward.',
'Thiết kế tầng Gold trên ClickHouse phục vụ phân tích bán hàng, thanh toán, tồn kho và ca thu ngân.',
'Sử dụng Airflow để điều phối, Superset để trực quan hóa và kiểm thử để đánh giá tính đúng đắn của hệ thống.']:bullet(t)

doc.add_page_break()
h('3. Đối tượng và phạm vi nghiên cứu')
p('Đối tượng nghiên cứu gồm kiến trúc Data Lakehouse, xử lý dữ liệu bằng PySpark, mô hình dữ liệu đa chiều và quy trình quản trị dữ liệu ngoại lệ.')
p('Đề tài tập trung vào các nghiệp vụ bán hàng, nhập và kiểm kê kho, đối soát thanh toán, chênh lệch tiền mặt ca thu ngân và tỷ giá. TC MART là mô hình doanh nghiệp giả định; toàn bộ dữ liệu được sinh mô phỏng phục vụ nghiên cứu và kiểm thử, không phản ánh hoạt động của doanh nghiệp thực tế.')
p('Hệ thống sử dụng SQL Server, MinIO, Apache Spark, Apache Iceberg, ClickHouse, Airflow, Java Spring Boot và Superset. Môi trường thực nghiệm là máy trạm 16 GB RAM, triển khai bằng Docker Compose và xử lý theo lô định kỳ. Phạm vi không bao gồm hệ thống streaming thời gian thực hoặc triển khai phân tán ở quy mô doanh nghiệp.')
h('4. Phương pháp nghiên cứu')
p('Đề tài kết hợp nghiên cứu tài liệu, phân tích nghiệp vụ, thiết kế hệ thống và thực nghiệm. Các bước thực hiện gồm xác định yêu cầu, thiết kế dữ liệu nguồn và mô hình Gold, xây dựng pipeline, tạo dữ liệu mô phỏng có tình huống lỗi và triển khai kiểm thử.')
p('Việc đánh giá tập trung vào tính chính xác của số liệu, khả năng chạy lại, xử lý dữ liệu vi phạm, thời gian xử lý và mức sử dụng tài nguyên trong môi trường thử nghiệm.')
h('5. Cấu trúc báo cáo')
p('Nội dung chính gồm năm chương:')
for t in [
'Chương 1 — Tổng quan và cơ sở lý thuyết: trình bày bài toán bán lẻ, kiến trúc dữ liệu và công nghệ sử dụng.',
'Chương 2 — Phân tích nghiệp vụ và thiết kế hệ thống: xác định yêu cầu, dữ liệu nguồn, kiến trúc và mô hình dữ liệu.',
'Chương 3 — Xây dựng hạ tầng và các luồng xử lý dữ liệu: trình bày triển khai pipeline, kiểm soát chất lượng và ứng dụng Data Steward.',
'Chương 4 — Kiểm thử, đánh giá và trực quan hóa: trình bày kết quả kiểm thử, đánh giá hệ thống và dashboard.',
'Chương 5 — Kết luận và hướng phát triển: tổng kết kết quả, giới hạn và định hướng mở rộng.']:bullet(t,True)

doc.core_properties.title='Phần mở đầu'
doc.core_properties.subject='Đồ án TC MART Data Lakehouse'
for st in doc.styles:
    for border in st.element.xpath('.//w:pBdr'):
        border.getparent().remove(border)
for paragraph in doc.paragraphs:
    for border in paragraph._p.xpath('./w:pPr/w:pBdr'):
        border.getparent().remove(border)
out=root/'Docs/7.Tài liệu báo cáo/00_Phan_Mo_Dau_Rut_Gon.docx'
doc.save(out)
print(out)
