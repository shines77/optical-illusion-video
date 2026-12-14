# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | Tiếng Việt |

**Chú chó đang chạy sẽ biến mất khi bạn tạm dừng video.** Optical Illusion Video là kỹ năng dành cho tác nhân AI để tạo ảo giác về chuyển động, chiều quay, phối cảnh, màu sắc và hoa văn. Cả hai gói ngôn ngữ đều có phiên bản `1.0.0`.

**[Phát video gốc về chú chó đang chạy rồi tạm dừng](skills/optical-illusion-video-en/examples/running-dog.mp4)**

Trong bản mô phỏng, các nét màu di chuyển theo bộ xương của chó còn nền trôi sang trái. Hai lớp có phân bố màu sắc, kích thước và mật độ tương tự nhau. Các nét chuyển động cùng nhau làm hiện rõ hình dáng chú chó. Khi tạm dừng, dấu hiệu này biến mất.

## Bắt đầu

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Chọn một gói ngôn ngữ. Yêu cầu tác nhân đọc tệp `SKILL.md` tương ứng hoặc sao chép toàn bộ thư mục kỹ năng vào nơi lưu kỹ năng của ứng dụng, chẳng hạn `~/.codex/skills/` trên Codex. Giữ nguyên các tập lệnh, tài liệu tham khảo và ví dụ.

Bạn cũng có thể yêu cầu tác nhân cài đặt kỹ năng.

```text
Hãy cài đặt kỹ năng tại https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en vào kho mã hoặc không gian làm việc hiện tại.
```

Thử yêu cầu sau trong một phiên hỗ trợ kỹ năng.

```text
$optical-illusion-video-en
Hãy tạo video MP4 dài 15 giây về một con ngựa phi nước đại, tỷ lệ 16:9, độ phân giải 1080p và tốc độ 60 khung hình mỗi giây.
```

Bạn cũng có thể chỉ nhập tên kỹ năng. Tác nhân sẽ hỏi về **hiệu ứng và hành động, thông số video, công cụ và mô hình tạo ảnh**, giới thiệu video tham khảo cùng các lựa chọn rồi xác nhận tên và phiên bản. Bạn có thể chọn MCP, kỹ năng khác hoặc bỏ qua bước tạo ảnh. Để xem trước chuyển động, hãy thêm “Cho tôi xem bảng phân cảnh bộ xương và chờ tôi duyệt trước khi kết xuất”.

## Từ bộ xương đến video

Trong ví dụ ngựa phi, v3 gắn nét màu vào hệ tọa độ cục bộ của từng xương. V4 cố định chiều dài xương, bổ sung động học nghịch và ràng buộc tiếp đất của móng. Bảng phân cảnh dùng cùng hàm tính tư thế với bộ kết xuất. Màu xanh ngọc chỉ phía gần, màu cam chỉ phía xa, màu trắng chỉ cột sống và đuôi. Kiểm tra cả chu kỳ trước khi gắn họa tiết, thử một đoạn ngắn và kiểm tra video hoàn chỉnh.

[Bộ xương và họa tiết cục bộ trong v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Bảng phân cảnh và điểm tiếp đất trong v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Bảng phân cảnh và điểm tiếp đất trong v4](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Cần Python 3.10 trở lên, NumPy, OpenCV, FFmpeg, ffprobe và libx264. Chạy các lệnh sau từ thư mục gốc của kho mã để kiểm tra các thành phần phụ thuộc và số phiên bản tiếp theo mà không ghi tệp. Bỏ `--check-only` để thử cài đặt các thành phần còn thiếu.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Đầu ra và phiên bản

Mỗi dự án nằm trong `output/{video_title}/`. Tài nguyên, tập lệnh có thể chạy lại, bản thử và kết quả chẩn đoán được lưu theo từng phiên bản từ `v1`. Ví dụ dưới đây minh họa đầu ra cục bộ. Video đã tạo và lịch sử sản xuất nằm ngoài kho mã.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## Kho mã dự án

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Giấy phép

Dự án của [shines77](mailto:gz_shines@msn.com) theo [giấy phép MIT](LICENSE).
