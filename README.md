# Sukuna vs. Jogo · Blender

## Sukuna · Phôi xám để duyệt hình thể

[![Cùng một góc nhìn của phôi tỷ lệ, đồng phục và cận mặt](docs/clay/04.jpg)](Sukuna-Clay.mp4)

[**Xem 360° trong 8 giây**](Sukuna-Clay.mp4) · [**Mở phôi xám**](Sukuna-Clay.blend)

Trong Blender 4.5 LTS, chọn **Scene** ở thanh trên cùng để đổi giữa hai phiên bản của phôi. Chọn `01 | Uniform` để xem đồng phục và `02 | Proportions` để xem tỷ lệ trong bộ đồ liền thân đơn giản. Nhấn **Space** cho camera xoay hoặc **Numpad 0** để xem tự do. Các mốc 1, 49, 97 và 145 lần lượt là mặt trước, bên trái nhân vật, sau lưng và bên phải.

| Mốc | Phần cần xem |
| --- | --- |
| [01 · Dáng cơ sở](docs/clay/01.jpg) | Độ rộng của vai, vị trí hai tay, chiều dài chân và tiếp đất. Đầu ở bước này chỉ dùng để đo tỷ lệ. |
| [02 · Đầu và tóc](docs/clay/02.jpg) | Mí mắt, đường hàm, độ nhô của mũi và gốc tóc ở bốn góc. |
| [03 · Đồng phục](docs/clay/03.jpg) | Độ dày cổ áo và mũ, nếp ở khuỷu, gối và giày. Cỡ máy giữ nguyên như mốc 01. |
| [04 · Ba góc xem đồng bộ](docs/clay/04.jpg) | Từ trái sang phải là phôi tỷ lệ, đồng phục và chân dung. Ảnh tĩnh dùng Cycles với đèn studio. Clip dùng Workbench ở 24 fps. |

Hai cảnh dùng chung đầu, tóc, bàn tay và máy quay. Chỉnh lưới chung ở một cảnh cũng thay đổi phần đó trong cảnh kia. Bấm biểu tượng con mắt cạnh `02 | Hair` hoặc `03 | Relief` trong Outliner để ẩn tóc hoặc dấu mặt. Nhấn **F12** để kết xuất một góc với ánh sáng studio.

Toàn bộ lưới dùng một vật liệu xám. Tỷ lệ dưới lớp trang phục và các góc khuất sau gáy được ước lượng theo video tham chiếu. Đây là bản dựng khối tĩnh để duyệt trước khi làm lưới biến dạng và diễn hoạt. Chỉ camera và đèn đi theo vòng xoay. Phôi màu và phim trước đó được giữ riêng.

<details>
<summary>Dựng lại phôi và kiểm tra bản lưu</summary>

Từ gốc một bản sao sạch của repo, dùng Blender 4.5 LTS, FFmpeg và zstd. Lệnh dựng sẽ ghi lại các tệp cùng tên. Thay số 1 bằng 2 hoặc 3 để xuất các ảnh trung gian khác.

```bash
blender -b --factory-startup --python-exit-code 1 -P src/clay.py -- 1
blender -b --factory-startup --python-exit-code 1 -P src/clay.py -- 4
blender -b --factory-startup Sukuna-Clay.blend --python-exit-code 1 -P src/test_clay.py -- 4 --saved
blender -b --factory-startup Sukuna-Clay.blend --python-exit-code 1 -P src/clay.py -- 4 film
blender -b --factory-startup Sukuna-Clay.blend --python-exit-code 1 -P src/clay.py -- 4 poster
```

</details>

## Sukuna · Bản duyệt nhân vật 360°

[![Toàn thân và chân dung Sukuna](docs/sukuna/05.jpg)](Sukuna-360.mp4)

[**Xem vòng xoay 8 giây**](Sukuna-360.mp4) · [**Mở phôi Blender**](Sukuna.blend) · [**So sánh trước và sau**](docs/sukuna/compare.jpg)

Tải `Sukuna.blend`, mở bằng Blender 4.5 LTS rồi nhấn **Space**. Khung 1 nhìn chính diện, 49 nhìn bên trái nhân vật, 97 nhìn sau gáy và 145 nhìn bên phải. Hai máy quay đi cùng một vòng trong 192 khung ở 24 fps. Clip đặt toàn thân bên trái và cận mặt bên phải. Nhấn **Numpad 0** để ra khỏi camera và xoay tự do.

Để thử khớp, chọn `Sukuna | Rig`, bật Overlays và chuyển sang Pose Mode. Chọn tất cả xương rồi dùng **Alt + R** để trở về dáng ban đầu. Bộ xương có 52 xương gồm gốc, thân, tay, chân và ba đốt cho mỗi ngón. Màu và bóng đổ được lưu trong thuộc tính `Cel` của lưới. Đèn mới sẽ không tự thay đổi những mảng màu này.

| Mốc | Nội dung đối chiếu |
| --- | --- |
| [01 · Bản trước](docs/sukuna/01.jpg) | Dáng đứng, vai và tóc của nhân vật trong cutscene |
| [02 · Chân dung](docs/sukuna/02.jpg) | Đường hàm, dấu mặt, bốn mắt và các lớp tóc |
| [03 · Toàn thân](docs/sukuna/03.jpg) | Cổ áo, nếp vải, bàn tay và giày, cùng cỡ máy với 01 |
| [04 · Thử khớp](docs/sukuna/04.jpg) | Ba tư thế để xem vai, khuỷu, gối và ngón tay |
| [05 · Phôi đã gắn xương](docs/sukuna/05.jpg) | Hai góc máy của bản xem 360°, đã chỉnh lại vai và tóc sau đầu |

Phôi này được dựng trực tiếp bằng hình học Blender từ các góc nhìn trong video tham chiếu. Tripo đang tắt lúc dựng. Các mảng tóc sau đầu được suy ra. Đây là bản duyệt tạo hình và khớp thân người, chưa có bộ điều khiển nét mặt hay mô phỏng vải. Bản cutscene ở dưới vẫn giữ nhân vật cũ.

### Tạo lại bản duyệt

Chạy từ gốc repo trên Linux, với Blender 4.5 LTS, FFmpeg và `zstd` trong PATH. Nên chạy trong bản sao riêng vì lệnh dựng sẽ ghi lại tệp cùng tên. Đổi số mốc từ 1 đến 4 để xuất từng ảnh đối chiếu. Mốc 5 tạo tệp Blender. Các ảnh tại mỗi commit giữ kết quả tại thời điểm đó.

```bash
blender -b --factory-startup --python-exit-code 1 -P src/studio.py -- 3
blender -b --factory-startup --python-exit-code 1 -P src/studio.py -- 5
blender -b --factory-startup Sukuna.blend --python-exit-code 1 -P src/test_studio.py -- 5 --saved
blender -b --factory-startup Sukuna.blend --python-exit-code 1 -P src/studio.py -- 5 film
```

## Cutscene ban đầu

[![Cảnh tụ lửa ở khung 16.831](docs/cinematic.jpg)](Preview.mp4)

[**Xem thử 11 giây**](Preview.mp4) · [**Mở cảnh chính**](Cinematic.blend) · [**Xem năm bối cảnh**](Boi-canh.blend)

Cutscene tuyến tính dựng bằng Blender 4.5 LTS. Bản dựng 3D đang trong quá trình hoàn thiện. Chuyển động, nét mặt, tiếp xúc bàn tay và lửa còn khác video tham chiếu.

## Xem và chỉnh sửa

Tải toàn bộ thư mục, mở `Cinematic.blend` rồi nhấn **Space** để phát. Nhấn **Home** khi trỏ chuột ở Timeline để thấy toàn bộ thời lượng. Nhấn **Numpad 0** khi trỏ chuột ở khung 3D để trở về camera. Chuyển tới khung 1 để xem từ đầu.

| Khung Blender | Nội dung |
| ---: | --- |
| 1 | Mở cảnh trong hành lang |
| 8.134 | Khu đổ nát |
| 9.653 | Thiên thạch |
| 11.615 | Đối thoại trên nền dung nham |
| 16.831 | Sukuna kéo lửa |
| 17.000 | Jogo tụ lửa |
| 17.874 | Bắt đầu khoảng đen |
| 18.154 | Đoạn kết trong rừng |
| 19.957 | Hết phim |

Timeline có 156 cú máy ở 60 fps. Trong Outliner, mở `CAST | Sukuna` hoặc `CAST | Jogo`. Các đối tượng điều khiển như `Sukuna.head`, `Jogo.hand.L` và các ngón dùng keyframe góc xoay. Xương đi theo bộ điều khiển. Dùng biểu tượng Overlays trong khung 3D để hiện bộ điều khiển.

Màu xem nhanh dùng Solid với ánh sáng Flat và màu Vertex. Bản MP4 dùng thêm shader tạo viền, ánh lửa và quầng sáng trong `src/`. F12 hiển thị bản xem nhanh của Blender.

## Gắn âm thanh cục bộ

Bản trên GitHub mở độc lập và không kèm âm thanh. Dùng video nguồn tương ứng dài 19.957 khung ở 60 fps. Cần Blender và FFmpeg có trong PATH. Chạy tại thư mục dự án, thay giá trị của biến `SOURCE` bằng đường dẫn tới video trên máy.

```bash
SOURCE="/path/to/reference.mp4"
mkdir -p media work
ffmpeg -n -i "$SOURCE" -map 0:a:0 -vn -ac 2 -ar 48000 -c:a pcm_s16le media/Original.wav
blender -b --factory-startup Cinematic.blend --python-exit-code 1 -P src/soundtrack.py -- attach Cinematic-audio.blend
```

Mở `Cinematic-audio.blend` và giữ thư mục `media` bên cạnh tệp này. Bản sao có âm thanh bắt đầu từ khung 1. Phụ đề tiếng Anh ở `media/English.srt` là một track riêng cho bản xuất đầy đủ.

## Kiểm tra và xuất phim

Blender mở trực tiếp tệp dự án, không cần cài Python ngoài. Để kiểm tra tệp không tiếng và kiểm tra chuyển động khớp, chạy các lệnh sau.

```bash
mkdir -p work
blender -b --factory-startup Cinematic.blend --python-exit-code 1 -P src/verify.py -- --silent
blender -b --factory-startup --python-exit-code 1 -P src/check_hero.py
```

Quy trình xuất MP4 đã dùng Linux, Python 3.12, EGL, FFmpeg với VAAPI trên `/dev/dri/renderD128` và font DejaVu Sans. Sau khi gắn âm thanh, chạy trong một bản sao mới của dự án. Các đoạn MP4 đã có trong `work/parts` sẽ được dùng lại. Khi sửa chuyển động, chuyển các đoạn cũ ra khỏi thư mục này trước khi xuất lại.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
CACHE=hero blender -b --factory-startup Cinematic-audio.blend --python-exit-code 1 -P src/export.py
CACHE=hero python src/render.py 1920 16830 16999
CACHE=hero python src/encode.py 3840 0:561 561:1835 1835:3349 3349:4387 4387:5571 5571:6965 6965:8133 8133:9652 9652:10833 10833:11614 11614:13162 13162:14533 14533:15769 15769:16715 16715:17060 17060:17873 17873:18153 18153:19957
python src/assemble.py ready game full
```

Sau khi xuất `Game.mp4` và `Full.mp4`, chạy lệnh sau để kiểm tra cả ba tệp nếu bạn giữ nguyên `Preview.mp4` không tiếng từ GitHub.

```bash
python src/verify.py --silent
```

Nếu bạn đã xuất lại `Preview.mp4` có âm thanh, chạy `python src/verify.py`. Cả hai lệnh đều kiểm tra âm thanh AAC của `Game.mp4` và `Full.mp4`.

`Game.mp4` gồm 17.873 khung phim và 15 khung đen, 1920 × 1080, 60 fps, H.264 và AAC. `Full.mp4` gồm 19.957 khung, 3840 × 2160, 60 fps, có phụ đề bật tắt được và đoạn kết trong rừng. Số khung trong mã xuất bắt đầu từ 0, khoảng `a:b` gồm khung a và dừng trước b.

`src/shotlist.py` chứa mốc cắt, `src/motion.py` điều khiển tư thế, `src/direct.py` đặt camera và diễn hoạt. `src/hero_actors.py` và `src/finish.py` tạo nhân vật chi tiết và màu xem trước. `src/hero.py` dựng lại toàn bộ cảnh và ghi tệp `Cinematic.blend`. Chỉ chạy trong bản sao riêng nếu muốn giữ các chỉnh sửa bằng tay.
