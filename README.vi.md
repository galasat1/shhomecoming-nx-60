# shhomecoming-nx-60

Bản tối ưu **Silent Hill: Homecoming** cho Nintendo Switch đời đầu, làm trên bản port [gerisson1996/SHH-NX-PORT](https://github.com/gerisson1996/SHH-NX-PORT).

Người tối ưu: **Ninh Trần** · [English](README.md)

> Đây là mã nguồn để tham khảo, chưa phải bản cài sẵn. Chưa thử dựng lại từ kho này.

## Đã tối ưu và cải thiện

| Phần | Trước | Sau |
|---|---|---|
| Khu nặng, fps thật | 24,8–26,9 | **29,6–30,0** |
| fps hiển thị (LSFG x2) | 24,8–26,9 | **59,2–59,9** |
| GPU cùng một cảnh | 32,9 ms | **30,2 ms** |

- **Rung HD:** rung theo từng cú đánh và theo tiếng động trong game, dùng cả hai motor ([hd-rumble-nx](https://github.com/galasat1/hd-rumble-nx)).
- Dịch sẵn 17.834 biến thể shader (trước có 1.753), nên lúc chơi không phải dịch shader nữa.
- Sửa lỗi văng khi tay cầm ngắt rồi nối lại: hai luồng cùng dựng danh sách tay cầm mà không có khoá.
- Hiện fps thật/hiển thị trong Status Monitor.

Có ép xung khi cầm tay: GPU 614, RAM 1600 MHz. Cảnh vẽ ở 600p. Số đo trên một máy Switch V1, ở các cảnh đã ghi; chưa chơi trọn game.

fps hiển thị có tính khung do LSFG sinh ra. Độ trễ bấm nút vẫn theo fps thật.

## Trong kho có gì

- `src/`: script vá và mã viết thêm.
- `patches/`: thay đổi dạng patch so với bản port gốc.

Đây là phần sửa thêm, không phải bản port đầy đủ. Bạn cần mã của [gerisson1996/SHH-NX-PORT](https://github.com/gerisson1996/SHH-NX-PORT), bản game của riêng mình và thư viện [lsfg-nx-x3](https://github.com/galasat1/lsfg-nx-x3). Script lấy từ máy phát triển nên phải sửa lại đường dẫn.

**Không có file game, NRO hay `Lossless.dll`.**

## Ghi công

- Bản port gốc: [gerisson1996/SHH-NX-PORT](https://github.com/gerisson1996/SHH-NX-PORT) (GPL-3.0). Đưa game lên Switch là công của họ.
- LSFG là công nghệ của Lossless Scaling (THS); nguồn mã xem ở lsfg-nx-x3.

## Giấy phép

Copyright (C) 2026 Ninh Trần, cho phần mã viết thêm. GPL-3.0-or-later. Phần của bản port gốc giữ giấy phép GPL-3.0.

## Bản quyền và miễn trừ trách nhiệm

- Phần mã do dự án này viết thuộc bản quyền của Ninh Trần. **Ai dùng lại phần mã này đều phải ghi danh "Ninh Trần" kèm link https://github.com/galasat1/shhomecoming-nx-60**, giữ tệp [NOTICE](NOTICE) và tuân theo GPL-3.0 (điều khoản bổ sung theo mục 7b).
- Tên game, hình ảnh, âm thanh, nội dung và nhãn hiệu thuộc về chủ sở hữu tương ứng. Dự án không liên kết và không được bảo trợ bởi các hãng game, Nintendo hay Lossless Scaling.
- Kho này không cung cấp game và không ủng hộ vi phạm bản quyền. Chỉ dùng với bản game bạn sở hữu hợp pháp, và tự kiểm tra luật nơi bạn sống.
- Mã được cung cấp nguyên trạng, **không có bất kỳ bảo hành nào**. Chạy homebrew hoặc ép xung có thể gây treo máy, mất dữ liệu, hỏng máy hoặc bị khoá tài khoản. Bạn tự chịu rủi ro; trong phạm vi luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh.
- Nếu bạn là chủ bản quyền và thấy nội dung cần gỡ, hãy mở Issue để được xem xét.
