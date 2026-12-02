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
# Additional original prompts for the morning slot; no invented offers.
MORNING_TEMPLATES=[
  [
    "Tìm mua",
    "Ai đang cần mua đồ dùng trong nhà nhưng muốn tìm hàng gần khu mình trước khi đặt online? Ghi món cần mua và ngân sách dự kiến, hàng xóm có đồ phù hợp có thể trả lời."
  ],
  [
    "Ăn sáng",
    "Bữa sáng ngày đi làm của mọi người thường là món gì? Nếu có quán phục vụ sớm quanh Định Công mà bạn đã thử, chia sẻ địa chỉ và khoảng giá nhé."
  ],
  [
    "Thanh lý",
    "Dọn tủ cuối tuần: có món quần áo nào còn đẹp nhưng không vừa size? Đăng ảnh, số đo hoặc size thực tế, tình trạng và giá mong muốn."
  ],
  [
    "Cộng đồng",
    "Nếu cần mua gấp một món đồ trong ngày, bạn muốn người bán ghi thông tin gì để dễ quyết định? Admin đang hoàn thiện mẫu đăng bài cho chợ."
  ],
  [
    "Săn deal",
    "Bạn thích ưu đãi freeship gần nhà hay giảm trực tiếp vào giá sản phẩm? Mời người mua chia sẻ lựa chọn để các cửa hàng tham khảo."
  ],
  [
    "Dịch vụ",
    "Nhà ai đang cần thợ sửa điện nước, lắp đồ gia dụng hoặc sửa khóa? Ghi loại việc và khu vực, không cần để địa chỉ nhà cụ thể công khai."
  ],
  [
    "Giày dép",
    "Khảo sát size giày thể thao: bạn thường đi size EU nào, thích giày đi bộ hay đi làm? Nếu khó chọn size, có thể ghi chiều dài bàn chân để shop tư vấn riêng."
  ],
  [
    "An toàn",
    "Khi mua đồ điện tử đã qua sử dụng, mọi người thường kiểm tra những gì trước khi nhận hàng? Chia sẻ kinh nghiệm để người mua mới tránh mất tiền oan."
  ],
  [
    "Ăn uống",
    "Bữa cơm gia đình hôm nay thiếu món gì? Ai có món nấu sẵn hoặc đồ ăn mang về có thể giới thiệu thực đơn thật và giờ nhận hàng."
  ],
  [
    "Cộng đồng",
    "Hãy góp một ý tưởng giúp chợ online dễ tìm đồ hơn: phân chuyên mục, công khai giá hay gom bài cùng ngành hàng?"
  ],
  [
    "Đồ trẻ em",
    "Nhà nào có sách thiếu nhi đã đọc xong có thể trao đổi hoặc thanh lý. Ghi độ tuổi phù hợp, tình trạng sách và nơi nhận."
  ],
  [
    "Tìm mua",
    "Góc tìm đồ dùng cho người mới chuyển nhà: ai đang cần bàn, ghế, kệ hay dụng cụ bếp thì để lại nhu cầu cụ thể nhé."
  ],
  [
    "Đồ gia dụng",
    "Món đồ gia dụng nào bạn mua về thấy hữu ích nhất? Chia sẻ cách dùng thực tế và lưu ý khi chọn mua."
  ],
  [
    "Dịch vụ",
    "Ai có kinh nghiệm chọn nơi sửa xe máy quanh khu mình? Mời chia sẻ tiêu chí chọn và trải nghiệm đã sử dụng, không cần đăng số điện thoại riêng."
  ],
  [
    "Thanh lý",
    "Có đồ nào bạn muốn tặng lại thay vì bỏ đi? Ghi tình trạng và khu vực nhận, thống nhất lịch giao riêng với người nhận."
  ],
  [
    "Thực phẩm",
    "Mua rau quả gần nhà, mọi người quan tâm nguồn gốc, độ tươi hay giá hơn? Người bán có thể giới thiệu hàng thực tế và đơn vị tính rõ ràng."
  ],
  [
    "Thời trang",
    "Bạn thích mua quần áo tại chỗ để thử hay đặt giao tận nhà? Chia sẻ nhu cầu để người bán địa phương phục vụ phù hợp."
  ],
  [
    "Cộng đồng",
    "Nếu chỉ có một chuyên mục để theo dõi mỗi ngày, bạn sẽ chọn đồ ăn, thanh lý, tìm mua hay ưu đãi?"
  ],
  [
    "Ăn uống",
    "Có món ăn nào phù hợp cho bữa trưa nhanh trong ngày làm việc? Mời mọi người chia sẻ món và nơi đã mua, kèm giá nếu còn nhớ."
  ],
  [
    "Săn deal",
    "Góc so sánh giá: nếu thấy hai nơi bán cùng một sản phẩm, bạn kiểm tra gì ngoài giá? Chia sẻ kinh nghiệm chọn hàng đáng tiền."
  ],
  [
    "Tìm mua",
    "Ai có nhu cầu mượn, thuê hoặc mua dụng cụ sửa chữa nhỏ quanh nhà? Nêu món cần và hình thức phù hợp để tìm người có thể hỗ trợ."
  ],
  [
    "Tiểu thương",
    "Các cửa hàng mới mở quanh khu có thể tự giới thiệu ngành hàng, khu vực phục vụ và giờ hoạt động thực tế. Không cần quảng cáo quá lời."
  ],
  [
    "An toàn",
    "Trước khi chuyển khoản đặt cọc, hãy xác minh người bán và điều kiện giao dịch. Bạn có kinh nghiệm nhận biết tin bán hàng đáng ngờ không?"
  ],
  [
    "Thanh lý",
    "Đồ nội thất thanh lý nên đo kích thước trước khi đăng để người mua dễ tính chỗ đặt. Ai có món cần nhượng lại, mời ghi thêm tình trạng sử dụng."
  ],
  [
    "Cộng đồng",
    "Mọi người muốn admin tổng hợp nội dung gì mỗi tuần? Các nhu cầu tìm mua chưa được đáp ứng hay các bài thanh lý còn hàng?"
  ],
  [
    "Ăn uống",
    "Cuối ngày, bạn thường tự nấu hay mua đồ ăn gần nhà? Nếu có món ngon đã thử, giới thiệu thật ngắn gọn để hàng xóm tham khảo."
  ],
  [
    "Dịch vụ",
    "Có dịch vụ địa phương nào bạn thấy khó tìm thông tin giá? Nêu loại dịch vụ để người cung cấp có thể trả lời minh bạch."
  ],
  [
    "Tìm mua",
    "Tuần này ai cần mua đồ thể thao, đồ tập tại nhà hoặc phụ kiện? Ghi nhu cầu và mức giá dự kiến, ưu tiên trao đổi đúng chủ đề."
  ],
  [
    "Săn deal",
    "Một ưu đãi hữu ích cần có giá rõ, thời hạn và điều kiện áp dụng. Mời các cửa hàng chia sẻ nếu đang có chương trình thực tế."
  ],
  [
    "Góp ý",
    "Sau một tháng, bạn muốn chợ giữ lại chuyên mục nào và giảm loại bài nào? Góp ý cụ thể để admin điều chỉnh chất lượng nội dung."
  ]
]
CAMPAIGNS=[('Mời khách quen tại địa phương',20),('Hợp tác tiểu thương tự nguyện',20),('Chia sẻ bài hữu ích trên trang cá nhân / Threads',20),('Thành viên tự giới thiệu bạn bè',20),('Chia sẻ ở cộng đồng cho phép',20)]
STATUSES=('Nháp','Đã duyệt','Đã đăng')
PARTNER_SEED=[
  [
    "Phở Gà 190 Định Công",
    "Quán ăn",
    "190 phố Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Ph%E1%BB%9F%20G%C3%A0%20190%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20190%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJg_YxcLqtNTER7m5YNj42_S4"
  ],
  [
    "HANIA Coffee & Tea",
    "Cafe",
    "A16 lô 8, KĐT Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=HANIA%20Coffee%20%26%20Tea%20A16%20l%C3%B4%208%2C%20K%C4%90T%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJeYwh2k2tNTERXj91ElAvEyY"
  ],
  [
    "ToCoToCo 210A Định Công Hạ",
    "Trà sữa",
    "210 Định Công Hạ, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=ToCoToCo%20210A%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%E1%BA%A1%20210%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%E1%BA%A1%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJqR8AK-KtNTERAVcpmEIVWKU"
  ],
  [
    "Siêu thị Đức Thành",
    "Thực phẩm",
    "Trần Nguyên Đán, KĐT Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Si%C3%AAu%20th%E1%BB%8B%20%C4%90%E1%BB%A9c%20Th%C3%A0nh%20Tr%E1%BA%A7n%20Nguy%C3%AAn%20%C4%90%C3%A1n%2C%20K%C4%90T%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJt0ronmCsNTERLOOvd8WzkYE"
  ],
  [
    "Hair Salon Thảo Trang",
    "Salon",
    "83 Trần Nguyên Đán, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Hair%20Salon%20Th%E1%BA%A3o%20Trang%2083%20Tr%E1%BA%A7n%20Nguy%C3%AAn%20%C4%90%C3%A1n%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJPXwX_mCsNTERPg-UqS_ArkY"
  ],
  [
    "Trang Anh Quán",
    "Quán ăn",
    "Ngõ 138 ngõ 245 phố Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Trang%20Anh%20Qu%C3%A1n%20Ng%C3%B5%20138%20ng%C3%B5%20245%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJB_qRb3etNTERgv8TEOQtkWk"
  ],
  [
    "Doha Coffee",
    "Cafe",
    "Lô 20 phố Định Công, KĐT Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Doha%20Coffee%20L%C3%B4%2020%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%2C%20K%C4%90T%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJcUdPo8StNTER3H2xpOCztx8"
  ],
  [
    "ToCoToCo 81 Định Công",
    "Trà sữa",
    "81 Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=ToCoToCo%2081%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%2081%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJU4kv8gStNTER266NVUgpa6A"
  ],
  [
    "Biggreen Trần Nguyên Đán",
    "Thực phẩm",
    "79 Trần Nguyên Đán, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Biggreen%20Tr%E1%BA%A7n%20Nguy%C3%AAn%20%C4%90%C3%A1n%2079%20Tr%E1%BA%A7n%20Nguy%C3%AAn%20%C4%90%C3%A1n%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJ50raYnytNTERwmh6R_QZDJM"
  ],
  [
    "Hair Salon Bảo Anh",
    "Salon",
    "234 ngõ 192 Lê Trọng Tấn, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Hair%20Salon%20B%E1%BA%A3o%20Anh%20234%20ng%C3%B5%20192%20L%C3%AA%20Tr%E1%BB%8Dng%20T%E1%BA%A5n%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJFfsCMIusNTER6tr9kXi7-Aw"
  ],
  [
    "Cháo Lòng Bún Đậu Tuyết Mai",
    "Quán ăn",
    "25A ngõ 193 Định Công Hạ, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Ch%C3%A1o%20L%C3%B2ng%20B%C3%BAn%20%C4%90%E1%BA%ADu%20Tuy%E1%BA%BFt%20Mai%2025A%20ng%C3%B5%20193%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%E1%BA%A1%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJscI4cACtNTERZ27nB_Om1uA"
  ],
  [
    "Tut Lang Thang Tea & Coffee",
    "Cafe",
    "132 ngõ 245 phố Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Tut%20Lang%20Thang%20Tea%20%26%20Coffee%20132%20ng%C3%B5%20245%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJdxdBCp-tNTERU9zu3Co_G-w"
  ],
  [
    "ToCoToCo 32 Trần Điền",
    "Trà sữa",
    "32 Trần Điền, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=ToCoToCo%2032%20Tr%E1%BA%A7n%20%C4%90i%E1%BB%81n%2032%20Tr%E1%BA%A7n%20%C4%90i%E1%BB%81n%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJT3RTAFetNTERRvwq0TuTQtQ"
  ],
  [
    "Homefarm Định Công 1",
    "Thực phẩm",
    "85 phố Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Homefarm%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%201%2085%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJPY9zN4WtNTER-CZJkUercjg"
  ],
  [
    "Cát Tường Hair Salon",
    "Salon",
    "56 Athena Fulland, Kim Văn, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=C%C3%A1t%20T%C6%B0%E1%BB%9Dng%20Hair%20Salon%2056%20Athena%20Fulland%2C%20Kim%20V%C4%83n%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJc94UCQCtNTERzU6MJDVNTMU"
  ],
  [
    "Quán Bốt Điện",
    "Quán ăn",
    "77 ngõ 16 Định Công Hạ, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Qu%C3%A1n%20B%E1%BB%91t%20%C4%90i%E1%BB%87n%2077%20ng%C3%B5%2016%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%E1%BA%A1%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJMyrbwiGtNTERrZWr1PvDHME"
  ],
  [
    "Đảo Matcha Định Công",
    "Cafe",
    "99 Trần Nguyên Đán, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=%C4%90%E1%BA%A3o%20Matcha%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%2099%20Tr%E1%BA%A7n%20Nguy%C3%AAn%20%C4%90%C3%A1n%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJv1bbBACtNTERM4bK-3YvRbE"
  ],
  [
    "Zoa Trà Sữa - Cafe",
    "Trà sữa",
    "148 phố Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Zoa%20Tr%C3%A0%20S%E1%BB%AFa%20-%20Cafe%20148%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJmV1x8QKtNTERTqDu98sdv9M"
  ],
  [
    "Siêu thị Thanh Nga",
    "Thực phẩm",
    "230 phố Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Si%C3%AAu%20th%E1%BB%8B%20Thanh%20Nga%20230%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJZyYuhl6sNTERKR2Re1DAxWA"
  ],
  [
    "Phong BvB Định Công",
    "Salon",
    "265 phố Định Công, Hà Nội",
    "https://www.google.com/maps/search/?api=1&query=Phong%20BvB%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20265%20ph%E1%BB%91%20%C4%90%E1%BB%8Bnh%20C%C3%B4ng%20H%C3%A0%20N%E1%BB%99i&query_place_id=ChIJdfvJ2uitNTERZpY09U84mV0"
  ]
]
PARTNER_STATES=('Chưa xác minh','Đã xác minh','Đã liên hệ','Đồng ý hợp tác','Từ chối / không liên hệ')

PAGE_STATES=('Chưa kiểm tra quyền','Đang hoạt động','Tạm dừng')
PAGE_TASK_TYPES=('Chuẩn bị bài trên Trang sở hữu','Cập nhật thông tin dịch vụ','Kiểm tra inbox Trang','Tổng hợp báo cáo Trang')
PAGE_TASK_STATES=('Chưa làm','Đang làm','Hoàn thành','Hủy')

def init_ops(c):
    c.executescript('''CREATE TABLE IF NOT EXISTS own_groups(id INTEGER PRIMARY KEY,name TEXT NOT NULL,url TEXT UNIQUE NOT NULL);
    CREATE TABLE IF NOT EXISTS content(id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL, day TEXT NOT NULL, hour TEXT NOT NULL, topic TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Nháp',source TEXT NOT NULL DEFAULT 'Mẫu');
    CREATE TABLE IF NOT EXISTS growth(id INTEGER PRIMARY KEY,group_id INTEGER NOT NULL,day TEXT NOT NULL,members INTEGER NOT NULL,notes TEXT,UNIQUE(group_id,day));
    CREATE TABLE IF NOT EXISTS campaigns(id INTEGER PRIMARY KEY,group_id INTEGER NOT NULL,name TEXT NOT NULL,target INTEGER NOT NULL,actual INTEGER NOT NULL DEFAULT 0,notes TEXT,UNIQUE(group_id,name));''')
    c.execute('INSERT OR IGNORE INTO own_groups(name,url) VALUES(?,?)',('Chợ Định Công – Mua Bán, Thanh Lý & Săn Deal',GROUP_URL))
    gid=c.execute('SELECT id FROM own_groups WHERE url=?',(GROUP_URL,)).fetchone()[0]
    c.execute("""CREATE TABLE IF NOT EXISTS partners(
        id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL, name TEXT NOT NULL,
        category TEXT NOT NULL, address TEXT NOT NULL, source_url TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Chưa xác minh', members INTEGER NOT NULL DEFAULT 0,
        notes TEXT NOT NULL DEFAULT '', source_date TEXT NOT NULL,
        UNIQUE(group_id,name,address))""")
    c.executemany('INSERT OR IGNORE INTO partners(group_id,name,category,address,source_url,source_date) VALUES(?,?,?,?,?,?)',
                  [(gid,n,k,a,u,'2026-12-02') for n,k,a,u in PARTNER_SEED])
    c.executemany('INSERT OR IGNORE INTO campaigns(group_id,name,target) VALUES(?,?,?)',[(gid,n,t) for n,t in CAMPAIGNS])
    c.executescript("""CREATE TABLE IF NOT EXISTS business_pages(
        id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL, page_id TEXT NOT NULL,
        name TEXT NOT NULL, brand TEXT NOT NULL, manager TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'Chưa kiểm tra quyền',
        UNIQUE(group_id,page_id));
    CREATE TABLE IF NOT EXISTS page_tasks(
        id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL, page_ref INTEGER NOT NULL,
        day TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Chưa làm',
        FOREIGN KEY(page_ref) REFERENCES business_pages(id));
    CREATE INDEX IF NOT EXISTS page_tasks_group_day ON page_tasks(group_id,day);""")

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

def get_ops(c):return {t:[dict(r) for r in c.execute('SELECT * FROM '+t+' ORDER BY '+('day,hour,id' if t=='content' else 'day,id' if t=='growth' else 'id'))] for t in ('own_groups','content','growth','campaigns','partners','business_pages','page_tasks')}

def body_key(body):
    return re.sub(r'[^\w]+','',str(body).casefold())

def make_month_plan(c,gid,start,daily):
    row=c.execute('SELECT url FROM own_groups WHERE id=?',(gid,)).fetchone()
    if row[0].rstrip('/')!=GROUP_URL.rstrip('/'):
        raise ValueError('Bộ nội dung 30 ngày hiện được viết riêng cho Chợ Định Công.')
    existing=c.execute('SELECT day,hour,body FROM content WHERE group_id=?',(gid,)).fetchall()
    slots={(r[0],r[1]) for r in existing}
    bodies={body_key(r[2]) for r in existing}
    added=duplicates=occupied=0
    for i in range(30):
        when=(start+timedelta(days=i)).isoformat()
        options=[('19:30',TEMPLATES[i])]
        if daily==2:options.insert(0,('08:00',MORNING_TEMPLATES[i]))
        for hour,(topic,body) in options:
            key=body_key(body)
            if key in bodies:
                duplicates+=1;continue
            if (when,hour) in slots:
                occupied+=1;continue
            c.execute('INSERT INTO content(group_id,day,hour,topic,body,source) VALUES(?,?,?,?,?,?)',(gid,when,hour,topic,body,'Kế hoạch V2.2'))
            bodies.add(key);slots.add((when,hour));added+=1
    return {'added':added,'duplicates':duplicates,'occupied':occupied,'planned':30*daily}

def post_ops(c,path,d,ollama):
    if path=='/api/ops/group':
        u=urlparse(d['url']); name=str(d['name']).strip()
        if not name or u.scheme!='https' or u.hostname not in ('facebook.com','www.facebook.com','m.facebook.com') or not re.fullmatch(r'/groups/[A-Za-z0-9._-]+/?',u.path):raise ValueError('Cần tên và link group cụ thể')
        c.execute('INSERT INTO own_groups(name,url) VALUES(?,?)',(name,'https://www.facebook.com'+u.path.rstrip('/')+'/'));return {'ok':True}
    gid=groupid(c,d)
    if path=='/api/ops/business-page':
        # Business Page metadata only. No credentials, cookies, user profiles or sessions.
        name=str(d.get('name','')).strip()[:200]
        brand=str(d.get('brand','')).strip()[:100]
        manager=str(d.get('manager','')).strip()[:100]
        state=str(d.get('status','Chưa kiểm tra quyền'))
        page_id=str(d.get('page_id','')).strip()
        if d.get('authorized') is not True:
            raise ValueError('Chỉ lưu Fanpage doanh nghiệp được phép quản lý.')
        if not name or not brand or state not in PAGE_STATES or not re.fullmatch(r'[0-9]{5,25}',page_id):
            raise ValueError('Cần tên Trang, thương hiệu, Page ID dạng số và trạng thái hợp lệ.')
        if d.get('id'):
            changed=c.execute('UPDATE business_pages SET page_id=?,name=?,brand=?,manager=?,status=? WHERE id=? AND group_id=?',
                (page_id,name,brand,manager,state,integer(d['id']),gid)).rowcount
            if not changed:raise ValueError('Không tìm thấy Trang')
        else:
            c.execute('INSERT INTO business_pages(group_id,page_id,name,brand,manager,status) VALUES(?,?,?,?,?,?)',
                (gid,page_id,name,brand,manager,state))
        return {'ok':True}
    if path=='/api/ops/page-task':
        ref=integer(d['page_ref'])
        page=c.execute('SELECT status FROM business_pages WHERE id=? AND group_id=?',(ref,gid)).fetchone()
        if not page:raise ValueError('Không tìm thấy Trang trong dự án')
        kind=str(d.get('kind','')); title=str(d.get('title','')).strip()[:300]
        state=str(d.get('status','Chưa làm')); when=day(d['day'])
        if not title or kind not in PAGE_TASK_TYPES or state not in PAGE_TASK_STATES:
            raise ValueError('Cần nội dung, loại việc và trạng thái hợp lệ')
        if page[0]!='Đang hoạt động' and state in ('Chưa làm','Đang làm'):
            raise ValueError('Kiểm tra quyền quản lý và trạng thái Trang trước khi lập việc')
        if d.get('id'):
            changed=c.execute('UPDATE page_tasks SET day=?,kind=?,title=?,status=? WHERE id=? AND group_id=? AND page_ref=?',
                (when,kind,title,state,integer(d['id']),gid,ref)).rowcount
            if not changed:raise ValueError('Không tìm thấy công việc')
        else:
            c.execute('INSERT INTO page_tasks(group_id,page_ref,day,kind,title,status) VALUES(?,?,?,?,?,?)',
                (gid,ref,when,kind,title,state))
        return {'ok':True}
    if path=='/api/ops/partner':
        if d.get('id'):
            state=str(d.get('status',''))
            if state not in PARTNER_STATES:raise ValueError('Trạng thái không hợp lệ')
            members=integer(d.get('members',0))
            changed=c.execute('UPDATE partners SET status=?,members=?,notes=? WHERE id=? AND group_id=?',
                (state,members,str(d.get('notes',''))[:2000],integer(d['id']),gid)).rowcount
            if not changed:raise ValueError('Không tìm thấy đối tác')
        else:
            name=str(d.get('name','')).strip()[:200]
            category=str(d.get('category','')).strip()[:100]
            address=str(d.get('address','')).strip()[:300]
            source=str(d.get('source_url','')).strip()[:2000]
            u=urlparse(source)
            if not all((name,category,address)) or u.scheme!='https' or not u.hostname or u.username or u.password:
                raise ValueError('Cần tên, ngành, địa chỉ và link nguồn HTTPS')
            c.execute('INSERT OR IGNORE INTO partners(group_id,name,category,address,source_url,source_date) VALUES(?,?,?,?,?,?)',
                      (gid,name,category,address,source,date.today().isoformat()))
        return {'ok':True}
    if path=='/api/ops/plan':
        daily=integer(d.get('daily',2),2)
        if daily not in (1,2):raise ValueError('Chọn 1 hoặc 2 bài mỗi ngày')
        # Acquire write lock before reading slots, avoiding duplicate concurrent plans.
        c.execute('BEGIN IMMEDIATE')
        return make_month_plan(c,gid,date.fromisoformat(d['day']),daily)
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
