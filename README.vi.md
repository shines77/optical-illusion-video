# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | Tiếng Việt |

**Chú chó đang chạy sẽ biến mất khi bạn tạm dừng video.** Optical Illusion Video là kỹ năng dành cho tác nhân AI để tạo ảo giác về chuyển động, chiều quay, phối cảnh, màu sắc và hoa văn. Cả hai gói ngôn ngữ đều có phiên bản `1.0.0`.

**[Phát video gốc về chú chó đang chạy rồi tạm dừng](examples/GPT-6.3-Astra-running-dog.mp4)**

Trong bản mô phỏng, các nét màu di chuyển theo bộ xương của chó còn nền trôi sang trái. Hai lớp có phân bố màu sắc, kích thước và mật độ tương tự nhau. Các nét chuyển động cùng nhau làm hiện rõ hình dáng chú chó. Khi tạm dừng, dấu hiệu này biến mất.

## Bắt đầu

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Chọn một gói ngôn ngữ. Yêu cầu tác nhân đọc tệp `SKILL.md` tương ứng hoặc sao chép toàn bộ thư mục kỹ năng vào nơi lưu kỹ năng của ứng dụng, chẳng hạn `~/.codex/skills/` trên Codex. Giữ nguyên các tập lệnh, tài liệu tham khảo và ví dụ.

Cả hai kỹ năng dùng chung [video tham chiếu](skills/optical-illusion-video-en/examples/running-dog.md) trong `examples/` của không gian làm việc. Lần đầu sử dụng, chương trình kiểm tra kích thước và mã SHA-256. Bản sao đầy đủ hoạt động ngoại tuyến. Nếu thiếu tệp, chương trình tải tệp gốc mà không đăng nhập. Với yêu cầu bằng tiếng Trung giản thể, chương trình thử Gitee trước. Các trường hợp khác bắt đầu từ GitHub. Nếu nguồn đầu tiên lỗi, chương trình chuyển sang nguồn còn lại. Chỉ sau ba lần tải không thành công bằng Python, chương trình mới kiểm tra xem curl có sẵn hay không. Nếu chưa có curl, chương trình sẽ thử cài đặt rồi dùng curl để tải lại từ hai nguồn theo thứ tự ban đầu. Nếu vẫn không tải được, tác nhân sẽ cung cấp liên kết đến thư mục `examples/` của từng kho và cho biết nơi lưu tệp. Mở một trong hai thư mục và chọn `GPT-6.3-Astra-running-dog.mp4` để tải video.

Bạn cũng có thể yêu cầu tác nhân cài đặt kỹ năng.

```text
Hãy cài đặt kỹ năng tại https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en vào kho mã hoặc không gian làm việc hiện tại.
```

Thử yêu cầu sau trong một phiên hỗ trợ kỹ năng.

```text
$optical-illusion-video-en
Hãy tạo video MP4 dài 15 giây về một con ngựa phi nước đại, tỷ lệ 1:1, độ phân giải 1080x1080 và tốc độ 60 khung hình mỗi giây.
```

Bạn cũng có thể chỉ nhập tên kỹ năng. Tác nhân sẽ hỏi về **hiệu ứng và hành động, thông số video, công cụ tạo ảnh và người phụ trách nhạc nền**, giới thiệu video tham khảo cùng các lựa chọn rồi xác nhận tên và phiên bản. Bạn có thể chọn MCP, kỹ năng khác hoặc bỏ qua bước tạo ảnh. Để xem trước chuyển động, hãy thêm “Cho tôi xem bảng phân cảnh bộ xương và chờ tôi duyệt trước khi kết xuất”.

## Tỷ lệ khung hình và nhạc nền khi đăng video

Khi đăng video ảo giác kiểu này lên các nền tảng thường được xem trên điện thoại như X (Twitter, x.com), Douyin, TikTok và Xiaohongshu, bạn nên chọn khung hình vuông **1:1**. Ngay cả trên máy tính, cột hiển thị bài viết của X vẫn có chiều rộng hạn chế nên khung hình vuông giúp con vật đang chạy hiện lên lớn hơn. Nếu khán giả chủ yếu xem trên máy tính, chẳng hạn như trên Bilibili (bilibili.com), bạn nên chọn khung hình ngang **16:9**.

Nếu tác nhân sáng tác nhạc, bạn sẽ được nghe trọn từng bản trước. Tác nhân chỉ ghép bản nhạc vào video sau khi bạn duyệt. Bạn cũng có thể nhận video không có âm thanh để tự ghép nhạc.

AAC · [Chó chạy](examples/vanishing-dog-square-v1.aac) · [Ngựa phi](examples/vanishing-gallop-square-v1.aac) · [Hướng dẫn làm nhạc](skills/optical-illusion-video-en/references/bgm.md)

Dùng `--asset bgm` để lấy hai bản AAC theo [hướng dẫn tải](skills/optical-illusion-video-en/examples/running-dog.md). Nếu tác nhân phụ trách phần nhạc, hãy thêm `--with-audio` khi kiểm tra môi trường để xác nhận có bộ mã hóa AAC. Số v1 của bản mẫu độc lập với phiên bản video.

Hãy chọn nhạc nền (BGM) vui tươi với nhịp điệu rõ ràng. Căn phách mạnh vào lúc chân chó hoặc móng ngựa chạm đất và giữ nhịp liền mạch khi video lặp lại.

## Từ bộ xương đến video

[Chó chạy v5](skills/optical-illusion-video-en/references/running-dog.md) giữ bộ xương v4 và dùng nét cọ vát. [Ngựa phi v5](skills/optical-illusion-video-en/references/gallop-v5.md) dùng 38 bản đồ kết cấu riêng, với chân gần che vai và hông. Mỗi móng có một vùng kết cấu cố định được chọn theo độ dịch chuyển so với nền khi chạm đất. Có thể dựng lại và kiểm tra từng ví dụ độc lập.

Theo mặc định, video lặp liền mạch. Nếu tốc độ và thời lượng xung đột, tác nhân đề xuất các thời lượng và mức thay đổi tốc độ để bạn chọn. [Bảng phân cảnh chó chạy v4](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png) cũng dùng cho v5. Năm chu kỳ, mỗi chu kỳ 180 khung hình, kéo dài 15 giây. Mỗi bộ phận trong số 31 bộ phận có kết cấu riêng. Chỉ vùng biên được làm mịn. Kiểm tra riêng đường bao, vùng che khuất, đường nối khi tạm dừng và điểm lặp sau khi giải mã.

Trong ví dụ ngựa phi, v3 gắn nét màu vào hệ tọa độ cục bộ của từng xương. V4 cố định chiều dài xương, bổ sung động học nghịch và ràng buộc tiếp đất của móng. Bảng phân cảnh dùng cùng hàm tính tư thế với bộ kết xuất. Màu xanh ngọc chỉ phía gần, màu cam chỉ phía xa, màu trắng chỉ cột sống và đuôi. Kiểm tra cả chu kỳ trước khi gắn họa tiết, thử một đoạn ngắn và kiểm tra video hoàn chỉnh.

[Bộ xương và họa tiết cục bộ trong v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Bảng phân cảnh và điểm tiếp đất trong v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Bảng phân cảnh và thứ tự lớp của ngựa phi v5](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Cần Python 3.10 trở lên, NumPy, OpenCV, FFmpeg, ffprobe và libx264. Chạy các lệnh sau từ thư mục gốc của kho mã để kiểm tra các thành phần phụ thuộc và số phiên bản tiếp theo mà không ghi tệp. Bỏ `--check-only` để thử cài đặt các thành phần còn thiếu.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Đầu ra và phiên bản

[Mục lục dự án](output/README.md) dẫn đến câu lệnh, thông số và lệnh tái tạo từng phiên bản [ngựa phi](output/vanishing-gallop/README.md) và [chó chạy](output/vanishing-dog/README.md). Chạy mã đã lưu để dựng lại phiên bản cũ hoặc sửa yêu cầu và dùng số mới để tạo biến thể. [Lời nhắc dự án phiên bản hai](docs/reverse-prompt.md#v2) trình bày bằng tiếng Trung và tiếng Anh quá trình từ phân cảnh đến hai kỹ năng. Bản đầu tiên vẫn được giữ lại.

Git lưu mục lục, README, mã nguồn từng phiên bản, tham số cần thiết và các bảng phân cảnh đã chọn. Video hoàn chỉnh, bản thử, bộ nhớ đệm và tài nguyên có thể tạo lại được giữ ở máy cục bộ. Sau khi sao chép kho, công cụ dựa vào `source/vN/` để chọn số tiếp theo. Khi tiếp tục từ bảng phân cảnh đã duyệt, hãy giữ nguyên số phiên bản.

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 (khi cần)
    └── vanishing-dog-v1.mp4       (video cục bộ)
```

## Kho mã dự án

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Giấy phép

Mã nguồn và tài liệu của [shines77](mailto:gz_shines@msn.com) dùng [giấy phép MIT](LICENSE). Hai tệp AAC dùng giấy phép [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Chủ sở hữu gốc giữ mọi quyền đối với video MP4 tham khảo. Dự án không cấp thêm quyền sử dụng video này.

[Quyền sử dụng nội dung](examples/README.md) · [Nhật ký thay đổi](CHANGELOG.md)
