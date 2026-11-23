# Auto-Renew-SSL-Zimbra-Email (`zimbra-auto-ssl` v1.0.1)

> **About**: Gói cài đặt chuẩn **`.deb`** (Ubuntu / Debian) và **`.rpm`** (CentOS 7 / RHEL / Rocky / AlmaLinux 8 & 9) giúp tự động hóa việc cấp mới, cấu hình và gia hạn chứng chỉ SSL Let's Encrypt cho mọi máy chủ email **Zimbra** — tích hợp **Giao diện Menu đồ họa tương tác trong SSH Terminal (TUI)**, cơ chế **Bảo vệ tên miền dùng SSL Mua trả phí (gồm Wildcard `*.domain` & Zimbra SNI)**, ép chuẩn **RSA-2048** cho Certbot 2.x/3.x, và **Đặt lịch Đích danh theo ngày hết hạn thực tế của chứng chỉ** (không quét ngầm liên tục hàng ngày).

---

## Tính năng nổi bật

| Tính năng | Mô tả chi tiết |
| :--- | :--- |
| **Giao diện Menu đồ họa SSH (TUI)** | Gõ `sudo zimbra-auto-ssl` để mở bảng điều khiển đồ họa (`whiptail` / `dialog` hoặc ANSI Menu) — tự động co giãn theo mọi kích thước màn hình SSH (kể cả PuTTY 80x24 mặc định). |
| **Quét Domain Zimbra siêu nhẹ (1 JVM duy nhất)** | Quét toàn bộ `zmhostname`, danh sách domain và `zimbraVirtualHostname` trên Zimbra chỉ trong **1 tiến trình `zmprov` duy nhất**, không gây tải RAM/CPU trên server nhiều domain. |
| **Chọn Domain `[X]` Gia hạn Ngay hoặc Tự động** | Bảng Checklist cho phép bấm phím `Space` tích chọn `[X]` domain cần xử lý -> Hộp thoại chọn **(1) Gia hạn chứng chỉ ngay** hoặc **(2) Thêm vào lịch gia hạn tự động**. Các domain không tích chọn `[ ]` tuyệt đối không thực hiện. |
| **Bảo vệ tuyệt đối SSL Mua trả phí (Wildcard & SNI)** | Tự động ưu tiên kiểm tra chứng chỉ thực tế đang phục vụ trên Zimbra (`/opt/zimbra/conf/domaincerts/` và `commercial.crt`). Nhận diện cả **Wildcard SSL (`*.domain.com`)** của Sectigo / DigiCert / GlobalSign... để khóa bảo vệ, không ghi đè. |
| **Đặt lịch Đích danh theo Ngày hết hạn (Target-Date Schedule)** | Đọc trực tiếp **Ngày hết hạn thực tế (`Not After`)** của chứng chỉ đang chạy trên Zimbra, trừ đi số ngày cài đặt (mặc định trước 5 ngày) và đặt Cron + Systemd Drop-in Timer **chỉ kích hoạt đúng vào ngày đó**, không quét liên tục hàng ngày. |
| **An toàn 100% cho Zimbra Production** | • Ép chuẩn khóa **RSA 2048** (`--key-type rsa`) trên Certbot 2.x/3.x để tương thích 100% với Zimbra 8.7 / 8.8.15 / 9.0 / 10.x.<br>• Luôn giữ `$(zmhostname)` làm Primary CN/SAN để Zimbra LDAP / Mailboxd không lỗi TLS.<br>• Tái sử dụng chứng chỉ RSA vừa cấp `< 24h` nếu đủ domain (chống dính Rate Limit 5 cert/tuần của Let's Encrypt).<br>• Bọc `timeout 180s` + `trap` tự bật lại `zmproxyctl` nếu có sự cố mạng.<br>• Đóng gói sẵn chứng chỉ gốc **ISRG Root X1** và sao lưu SSL cũ tại `/var/backups/zimbra-auto-ssl/` (giữ tối đa 5 bản). |

---

## Hướng dẫn Cài đặt Nhanh (`.deb` & `.rpm` — `v1.0.1`)

Tải trực tiếp từ mục **[GitHub Releases (v1.0.1)](https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/tag/v1.0.1)**:

### 1. Trên Ubuntu / Debian (`.deb`)
```bash
wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.0.1/zimbra-auto-ssl_1.0.1_all.deb
sudo dpkg -i zimbra-auto-ssl_1.0.1_all.deb
sudo zimbra-auto-ssl
```

### 2. Trên CentOS 7 / RHEL / Rocky / AlmaLinux 8 & 9 (`.rpm`)
```bash
wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.0.1/zimbra-auto-ssl-1.0.1-1.noarch.rpm
sudo rpm -Uvh zimbra-auto-ssl-1.0.1-1.noarch.rpm
sudo zimbra-auto-ssl
```

---

## Các lệnh CLI hỗ trợ nhanh

```bash
# Mở giao diện Menu đồ họa TUI
sudo zimbra-auto-ssl

# Xem trạng thái chứng chỉ SSL hiện tại và Ngày hẹn gia hạn kế tiếp
sudo zimbra-auto-ssl status

# Liệt kê toàn bộ domain quét được trên Zimbra & trạng thái bảo vệ SSL Mua
sudo zimbra-auto-ssl list-domains

# Cấp / Gia hạn SSL ngay lập tức cho 1 hoặc nhiều domain chỉ định
sudo zimbra-auto-ssl renew -d mail.domain.com

# Thêm (cộng dồn) hoặc gỡ domain khỏi lịch tự động gia hạn
sudo zimbra-auto-ssl auto-add -d mail.domain1.com,mail.domain2.com
sudo zimbra-auto-ssl auto-remove -d mail.domain2.com

# Cài đặt giờ gia hạn (HH:MM) và gia hạn trước khi hết hạn bao nhiêu ngày (vd: 5 ngày)
sudo zimbra-auto-ssl set-schedule --time "02:30" --before-days 5
```

---

## Tự đóng gói lại `.deb` và `.rpm` từ mã nguồn

Chạy trên cả Windows và Linux (yêu cầu Python 3):
```bash
python build_packages.py
```
