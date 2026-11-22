# Auto-Renew-SSL-Zimbra-Email (`zimbra-auto-ssl` v1.0.0)

> **About**: Gói cài đặt chuẩn **`.deb`** (Ubuntu / Debian) và **`.rpm`** (CentOS / RHEL / Rocky / AlmaLinux) giúp tự động hóa việc cấp mới, cấu hình và gia hạn chứng chỉ SSL Let's Encrypt cho mọi máy chủ email **Zimbra** — tích hợp **Giao diện Menu đồ họa tương tác trong SSH Terminal (TUI)**, cơ chế **Bảo vệ tên miền dùng SSL Mua trả phí**, và **Đặt lịch Đích danh theo ngày hết hạn thực tế của chứng chỉ** (không quét ngầm liên tục hàng ngày).

---

## Tính năng nổi bật

| Tính năng | Mô tả chi tiết |
| :--- | :--- |
| **Giao diện Menu đồ họa SSH (TUI)** | Chỉ cần gõ `zimbra-auto-ssl` trong cửa sổ SSH để mở bảng điều khiển đồ họa (`whiptail` / `dialog` hoặc ANSI Menu) — xem thông tin SSL, tích chọn domain và cài đặt lịch trực quan không cần nhớ câu lệnh. |
| **Tự động quét toàn bộ Domain trên Zimbra** | Tự động phát hiện hostname chính (`zmhostname`), toàn bộ danh sách domain trên Zimbra (`zmprov -l gad` -> `mail.<domain>`) và các `zimbraVirtualHostname`, kèm kiểm tra trạng thái trỏ DNS IP. |
| **Chọn Domain `[X]` Gia hạn Ngay hoặc Tự động** | Bảng Checklist cho phép bấm phím `Space` để tích chọn `[X]` domain cần xử lý -> Hộp thoại chọn **(1) Gia hạn chứng chỉ ngay** hoặc **(2) Thêm vào lịch gia hạn tự động**. Các domain không tích chọn `[ ]` tuyệt đối không thực hiện. |
| **Tự động nhận diện & Bảo vệ SSL Mua trả phí** | Tự động đọc trường `Issuer` của chứng chỉ hiện tại. Nếu phát hiện domain đang dùng **SSL Mua trả phí** (*Sectigo, DigiCert, GlobalSign, GoDaddy...*) và còn hạn, hệ thống tự động khóa bảo vệ, bỏ tích `[ ]` và không ghi đè. |
| **Đặt lịch Đích danh theo Ngày hết hạn (Target-Date Schedule)** | Thay vì quét liên tục mỗi ngày, hệ thống đọc trực tiếp **Ngày hết hạn thực tế (`Not After`)** từ chứng chỉ SSL, trừ đi số ngày cài đặt (ví dụ trước 5 ngày: `Expiry Date - 5 ngày`) và đặt Cron / Systemd Timer **chỉ kích hoạt đúng vào ngày đó**. Sau khi gia hạn xong sẽ tự động tính và cuốn chiếu ngày hẹn cho chu kỳ 90 ngày mới. |
| **An toàn 100% cho Zimbra (Zero-Unnecessary-Downtime)** | • Có sẵn chứng chỉ gốc **Let's Encrypt ISRG Root X1** đi kèm trong gói (`/usr/share/zimbra-auto-ssl/isrgrootx1.pem`).<br>• Kiểm tra `zmcertmgr verifycrt comm` hợp lệ 100% trước khi sao lưu SSL cũ và chạy `zmcertmgr deploycrt comm`.<br>• Có `trap` bảo vệ: nếu Certbot hoặc mạng gặp sự cố khi `zmproxyctl` đang dừng, hệ thống **tự động bật lại `zmproxyctl` ngay lập tức** để không làm gián đoạn dịch vụ mail. |

---

## Minh họa Giao diện Menu đồ họa trong SSH (`zimbra-auto-ssl`)

```text
+----------------------- ZIMBRA AUTO-SSL MANAGER v1.0.0 -----------------------+
| Máy chủ Zimbra   : mail.vietnam24h.pro                                       |
| Chứng chỉ SSL    : Let's Encrypt (Hết hạn: 21/01/2027 02:30 | Còn: 60 ngày)  |
| Domain Tự động   : mail.vietnam24h.pro mail.congtya.vn                       |
| Chu kỳ cài đặt   : Tự gia hạn trước khi hết hạn 5 ngày (lúc 02:30)           |
| NGÀY HẸN KẾ TIẾP : 02:30 ngày 16/01/2027                                     |
+------------------------------------------------------------------------------+
| Chọn chức năng:                                                              |
|                                                                              |
|   1. Xem thông tin chi tiết chứng chỉ SSL & Trạng thái dịch vụ Zimbra        |
|   2. Chọn Domain [X] -> Gia hạn chứng chỉ ngay HOẶC Thêm vào lịch tự động    |
|   3. Cài đặt Lịch tự động (Giờ HH:MM & Gia hạn trước bao nhiêu ngày)         |
|   4. Cấu hình nâng cao (Bảo vệ SSL Mua, Kiểm tra DNS, Chế độ Restart)        |
|   5. Xem Nhật ký hoạt động (Log file)                                        |
|   0. Thoát (Exit)                                                            |
|                                                                              |
|                        < Chọn / OK >          < Thoát >                      |
+------------------------------------------------------------------------------+
```

Khi vào **Mục 2**, tích chọn `[X]` vào tên miền cần xử lý và nhấn **Enter**:
```text
+------------------- CHỌN HÀNH ĐỘNG CHO DOMAIN ĐÃ TÍCH [X] --------------------+
| Tên miền đã chọn: mail.congtyB.com                                           |
| (Các tên miền không chọn sẽ không thực hiện)                                 |
|                                                                              |
|   1. Gia hạn chứng chỉ ngay (Chạy cấp/gia hạn SSL ngay lập tức)              |
|   2. Thêm vào lịch gia hạn tự động (Tự kích hoạt theo ngày hết hạn SSL)      |
|   3. Quay lại                                                                |
|                                                                              |
|                        < Thực hiện >          < Quay lại >                   |
+------------------------------------------------------------------------------+
```

---

## Hướng dẫn Cài đặt Nhanh (`.deb` & `.rpm`)

Anh có thể tải trực tiếp file cài đặt từ mục **[GitHub Releases (v1.0.0)](https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/tag/v1.0.0)** bằng lệnh `wget` hoặc clone từ thư mục [`dist/`](dist/):

### 1. Trên Ubuntu / Debian (`.deb`)
```bash
# Cách 1: Tải trực tiếp file .deb từ GitHub Releases (Khuyên dùng)
wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.0.0/zimbra-auto-ssl_1.0.0_all.deb
sudo dpkg -i zimbra-auto-ssl_1.0.0_all.deb

# Cách 2: Hoặc cài từ Git Clone
git clone https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email.git
cd Auto-Renew-SSL-Zimbra-Email
sudo dpkg -i dist/zimbra-auto-ssl_1.0.0_all.deb
```

### 2. Trên CentOS / RHEL / Rocky / AlmaLinux (`.rpm`)
```bash
# Cách 1: Tải trực tiếp file .rpm từ GitHub Releases (Khuyên dùng)
wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.0.0/zimbra-auto-ssl-1.0.0-1.noarch.rpm
sudo rpm -Uvh zimbra-auto-ssl-1.0.0-1.noarch.rpm

# Cách 2: Hoặc cài từ Git Clone
git clone https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email.git
cd Auto-Renew-SSL-Zimbra-Email
sudo rpm -Uvh dist/zimbra-auto-ssl-1.0.0-1.noarch.rpm
```

### 3. Khởi chạy Giao diện Quản lý
```bash
sudo zimbra-auto-ssl
```

---

## Các lệnh CLI hỗ trợ nhanh

Ngoài giao diện Menu đồ họa, công cụ hỗ trợ đầy đủ các lệnh CLI:

```bash
# Mở giao diện Menu đồ họa TUI
zimbra-auto-ssl

# Xem trạng thái chứng chỉ SSL hiện tại và Ngày hẹn gia hạn kế tiếp
zimbra-auto-ssl status

# Liệt kê toàn bộ domain quét được trên Zimbra & trạng thái bảo vệ SSL Mua
zimbra-auto-ssl list-domains

# Cấp / Gia hạn SSL ngay lập tức cho 1 hoặc nhiều domain chỉ định
zimbra-auto-ssl renew -d mail.domain.com

# Thêm domain vào lịch tự động gia hạn theo ngày hết hạn chứng chỉ
zimbra-auto-ssl auto-add -d mail.domain1.com,mail.domain2.com

# Cài đặt giờ gia hạn (HH:MM) và gia hạn trước khi hết hạn bao nhiêu ngày (vd: 5 ngày)
zimbra-auto-ssl set-schedule --time "02:30" --before-days 5
```

---

## Cấu trúc thư mục dự án

```text
Auto-Renew-SSL-Zimbra-Email/
├── dist/
│   ├── zimbra-auto-ssl_1.0.0_all.deb          # Gói cài đặt cho Ubuntu / Debian
│   └── zimbra-auto-ssl-1.0.0-1.noarch.rpm     # Gói cài đặt cho CentOS / RHEL / Rocky / Alma
├── src/
│   ├── usr/sbin/zimbra-auto-ssl               # Chương trình chính & Giao diện TUI
│   ├── etc/zimbra-auto-ssl/config.conf        # File cấu hình mặc định
│   ├── usr/share/zimbra-auto-ssl/isrgrootx1.pem # Chứng chỉ gốc Let's Encrypt ISRG Root X1
│   ├── etc/cron.d/zimbra-auto-ssl             # File lịch hẹn Cron tự động
│   ├── etc/logrotate.d/zimbra-auto-ssl        # Cấu hình xoay vòng log
│   └── lib/systemd/system/                    # Systemd Service & Timer
├── packaging/
│   ├── debian/                                # Cấu hình đóng gói .deb (control, postinst, prerm)
│   └── rpm/zimbra-auto-ssl.spec               # Cấu hình đóng gói .rpm (rpmbuild spec)
├── build_packages.py                          # Công cụ build .deb & .rpm đa nền tảng (Windows/Linux)
├── build.sh                                   # Script build nhanh trên Linux
└── renew ssl zimbra.txt                       # Kịch bản gốc ban đầu
```

---

## Tự đóng gói lại `.deb` và `.rpm` từ mã nguồn

Nếu cần chỉnh sửa mã nguồn và đóng gói lại file `.deb` / `.rpm` (chạy được trên cả Windows và Linux với Python 3):
```bash
python build_packages.py
```
