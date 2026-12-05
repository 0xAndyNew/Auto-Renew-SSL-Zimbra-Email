# Auto-Renew-SSL-Zimbra-Email (`zimbra-auto-ssl`)

![Release](https://img.shields.io/badge/release-v1.1.0-blue?style=flat-square)
![Zimbra](https://img.shields.io/badge/Zimbra-8.7%20%7C%208.8.15%20%7C%209.0%20%7C%2010.x-green?style=flat-square)
![Linux](https://img.shields.io/badge/OS-Ubuntu%20%7C%20Debian%20%7C%20CentOS%207%20%7C%20RHEL%20%7C%20Rocky%20%7C%20Alma%208--9-orange?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square)

> **About**: Gói cài đặt chuẩn **`.deb`** (Ubuntu / Debian) và **`.rpm`** (CentOS 7 / RHEL / Rocky / AlmaLinux 8 & 9) giúp tự động hóa việc cấp mới, cấu hình và gia hạn chứng chỉ SSL Let's Encrypt cho mọi máy chủ email **Zimbra** — mặc định **Tách riêng từng chứng chỉ độc lập cho từng domain (Per-Domain SNI qua `zmdomaincertmgr`, không gộp chung)**, tích hợp **Giao diện Menu đồ họa tương tác trong SSH Terminal (TUI)**, cơ chế **Bảo vệ tên miền dùng SSL Mua trả phí (gồm Wildcard `*.domain` & Zimbra SNI)**, ép chuẩn khóa **RSA-2048** cho Certbot 2.x/3.x, và **Đặt lịch Đích danh theo ngày hết hạn thực tế của chứng chỉ**.

---

## Mục lục

1. [Tính năng nổi bật](#1-tính-năng-nổi-bật)
2. [Tải & Cài đặt nhanh (`.deb` / `.rpm`)](#2-tải--cài-đặt-nhanh-deb--rpm)
3. [Hướng dẫn sử dụng Giao diện Menu TUI](#3-hướng-dẫn-sử-dụng-giao-diện-menu-tui)
4. [Danh sách lệnh CLI nhanh](#4-danh-sách-lệnh-cli-nhanh)
5. [Tham chiếu file cấu hình `/etc/zimbra-auto-ssl/config.conf`](#5-tham-chiếu-file-cấu-hình-etczimbra-auto-sslconfigconf)
6. [Cơ chế bảo vệ an toàn cho Server Zimbra Production](#6-cơ-chế-bảo-vệ-an-toàn-cho-server-zimbra-production)
7. [Cấu trúc dự án & Tự đóng gói lại](#7-cấu-trúc-dự-án--tự-đóng-gói-lại)
8. [Nâng cấp, Gỡ cài đặt & Xử lý sự cố (FAQ)](#8-nâng-cấp-gỡ-cài-đặt--xử-lý-sự-cố-faq)

---

## 1. Tính năng nổi bật

| Tính năng | Mô tả chi tiết |
| :--- | :--- |
| **Tách riêng từng domain (Per-Domain SNI mặc định)** | Mỗi domain được cấp 1 chứng chỉ RSA-2048 độc lập (`CERT_MODE="sni"`): `zmhostname` chính cài vào `commercial.crt`, các domain khác tự động bật SNI, gắn `zimbraVirtualHostname` và deploy riêng vào `/opt/zimbra/conf/domaincerts/` qua `zmdomaincertmgr` — không lộ tên miền khác trong ổ khóa SSL, không giới hạn 100 domain. |
| **Giao diện Menu đồ họa SSH (TUI)** | Gõ `sudo zimbra-auto-ssl` để mở bảng điều khiển đồ họa (`whiptail` / `dialog` hoặc ANSI Menu) — tự động đo kích thước cửa sổ (`tput cols`/`lines`), chạy mượt trên cả cửa sổ PuTTY 80x24 mặc định. |
| **Quét Domain Zimbra siêu nhẹ (1 JVM duy nhất)** | Quét toàn bộ `zmhostname`, danh sách domain và `zimbraVirtualHostname` trên Zimbra chỉ bằng **1 tiến trình `zmprov` duy nhất** (`zmprov -l getAllDomains -v`), không gây tải RAM/CPU trên server nhiều domain. |
| **Chọn Domain `[X]` Gia hạn Ngay hoặc Tự động** | Bảng Checklist cho phép bấm phím `Space` tích chọn `[X]` domain cần xử lý -> Hộp thoại chọn **(1) Gia hạn chứng chỉ ngay** hoặc **(2) Thêm vào lịch gia hạn tự động**. Các domain không tích chọn `[ ]` tuyệt đối không thực hiện. |
| **Bảo vệ tuyệt đối SSL Mua trả phí (Wildcard & SNI)** | Tự động ưu tiên kiểm tra chứng chỉ thực tế đang phục vụ trên Zimbra (`/opt/zimbra/conf/domaincerts/` và `commercial.crt`). Nhận diện cả **Wildcard SSL (`*.domain.com`)** của Sectigo / DigiCert / GlobalSign / GoDaddy... để tự động khóa bảo vệ, không ghi đè. |
| **Đặt lịch Đích danh theo Ngày hết hạn (Target-Date Schedule)** | Đọc trực tiếp **Ngày hết hạn thực tế (`Not After`)** từ chứng chỉ đang chạy trên Zimbra, trừ đi số ngày cài đặt (mặc định trước `5` ngày) và đặt Cron + Systemd Drop-in Timer **chỉ kích hoạt đúng vào ngày đó**, hoàn toàn không quét liên tục mỗi ngày. Sau khi gia hạn xong tự động tính và cuốn chiếu ngày hẹn sang chu kỳ 90 ngày mới. |
| **Tương thích hoàn hảo mọi phiên bản Zimbra & Linux** | Ép chuẩn khóa **RSA 2048** (`--key-type rsa`) trên Certbot 2.x/3.x (tương thích Zimbra 8.7 / 8.8.15 / 9.0 / 10.x), tương thích OpenSSL 1.0.2–3.x, Systemd 219 (CentOS 7) đến 255+, và gói `.rpm` chuẩn **SHA-256** cho RHEL/Rocky/AlmaLinux 8 & 9. |

---

## 2. Tải & Cài đặt nhanh (`.deb` / `.rpm`)

Tải trực tiếp gói mới nhất tại mục **[GitHub Releases (`v1.1.0`)](https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/tag/v1.1.0)**:

### Trên Ubuntu / Debian (`.deb`)
```bash
wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.1.0/zimbra-auto-ssl_1.1.0_all.deb
sudo dpkg -i zimbra-auto-ssl_1.1.0_all.deb
sudo zimbra-auto-ssl
```

### Trên CentOS 7 / RHEL / Rocky / AlmaLinux 8 & 9 (`.rpm`)
```bash
wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.1.0/zimbra-auto-ssl-1.1.0-1.noarch.rpm
sudo rpm -Uvh zimbra-auto-ssl-1.1.0-1.noarch.rpm
sudo zimbra-auto-ssl
```

> **Lưu ý khi cài đặt**: Lệnh `dpkg -i` và `rpm -Uvh` **KHÔNG dừng bất kỳ dịch vụ Zimbra nào** và **KHÔNG tự ý cấp đè chứng chỉ** cho tới khi anh mở `sudo zimbra-auto-ssl` và chủ động chọn domain cần xử lý.

---

## 3. Hướng dẫn sử dụng Giao diện Menu TUI

Chạy lệnh `sudo zimbra-auto-ssl` trong cửa sổ SSH:

```text
+----------------------- ZIMBRA AUTO-SSL MANAGER v1.1.0 -----------------------+
| Máy chủ Zimbra   : mail.vietnam24h.pro                                       |
| Chứng chỉ SSL    : Let's Encrypt (Hết hạn: 21/01/2027 02:30 | Còn: 60 ngày)  |
| Chế độ cấp SSL   : Tách riêng từng domain (SNI)                              |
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
+------------------------------------------------------------------------------+
```

### Chi tiết từng mục:
- **Mục 1 — Xem thông tin chi tiết SSL & Trạng thái Zimbra**:
  - Hiển thị đường dẫn chứng chỉ thực tế đang chạy trên Zimbra, Nhà phát hành (Issuer), Ngày cấp, Ngày hết hạn, Số ngày còn lại, danh sách SAN, trạng thái `zmproxyctl` / `zmmailboxdctl` / `zmmtactl`, và bảng chi tiết từng domain quét được.
- **Mục 2 — Chọn Domain `[X]` & Cấp / Gia hạn SSL**:
  - Dùng phím mũi tên `↑`/`↓` để di chuyển, bấm **`SPACE` (Dấu cách)** để tích chọn `[X]` các tên miền cần xử lý (tên miền có **SSL Mua** sẽ hiển thị nhãn `[BẢO VỆ]` và mặc định bỏ tích `[ ]`).
  - Nhấn **`Enter`**, hộp thoại hiện ra với 2 hành động trực tiếp:
    1. **Gia hạn chứng chỉ ngay**: Chạy cấp/gia hạn và cài đặt SSL ngay lập tức cho domain vừa tích `[X]`.
    2. **Thêm vào lịch gia hạn tự động**: Lưu danh sách domain đã tích `[X]` và tự động tính ra **Ngày hẹn kế tiếp (`Ngày hết hạn - Số ngày cài đặt`)** để ghi vào Cron & Systemd Drop-in Timer.
- **Mục 3 — Cài đặt Lịch tự động**:
  - Nhập **Giờ chạy trong ngày (`HH:MM`)** (mặc định `02:30` sáng — khung giờ thấp điểm nhất).
  - Nhập **Số ngày gia hạn trước khi chứng chỉ hết hạn** (mặc định `5` ngày; chấp nhận từ `1` đến `85` ngày).
- **Mục 4 — Cấu hình nâng cao**:
  - Bật/tắt `PROTECT_COMMERCIAL_SSL` (bảo vệ SSL mua trả phí), `VERIFY_DNS_BEFORE_CERTBOT` (kiểm tra DNS trước khi gọi Certbot), `DISCOVER_MAIL_PREFIX` (tự động quét `mail.<domain>`), chọn `RESTART_MODE` (`full` = `zmcontrol restart` hoặc `services`), thêm `EXTRA_DOMAINS`, chỉnh `ADMIN_EMAIL`.
- **Mục 5 — Xem Nhật ký hoạt động**:
  - Xem trực tiếp 80 dòng log mới nhất của `/var/log/zimbra-auto-ssl.log`.

---

## 4. Danh sách lệnh CLI nhanh

Ngoài giao diện Menu TUI, quản trị viên có thể vận hành nhanh qua dòng lệnh:

```bash
# Mở giao diện Menu đồ họa TUI
sudo zimbra-auto-ssl

# Xem tóm tắt trạng thái SSL hiện tại & Ngày hẹn gia hạn kế tiếp
sudo zimbra-auto-ssl status

# Liệt kê toàn bộ domain quét được từ Zimbra, loại SSL & trạng thái bảo vệ
sudo zimbra-auto-ssl list-domains

# Cấp / Gia hạn SSL ngay lập tức cho 1 hoặc nhiều domain chỉ định
sudo zimbra-auto-ssl renew -d mail.domain.com
sudo zimbra-auto-ssl renew -d mail.domain1.com,mail.domain2.com

# Ép Let's Encrypt cấp chứng chỉ mới ngay cả khi đã có cert < 24h (chỉ dùng khi cần thiết)
sudo zimbra-auto-ssl renew -d mail.domain.com --force-reissue

# Thêm (cộng dồn) hoặc gỡ domain khỏi lịch tự động gia hạn
sudo zimbra-auto-ssl auto-add -d mail.domain1.com,mail.domain2.com
sudo zimbra-auto-ssl auto-remove -d mail.domain2.com

# Cài đặt giờ chạy (HH:MM) và gia hạn trước khi hết hạn bao nhiêu ngày
sudo zimbra-auto-ssl set-schedule --time "02:30" --before-days 5

# Tính lại ngày hẹn kế tiếp từ chứng chỉ hiện tại
sudo zimbra-auto-ssl apply-schedule

# Cài đặt thủ công các gói phụ thuộc (certbot, openssl, whiptail, dnsutils...)
sudo zimbra-auto-ssl install-deps
```

---

## 5. Tham chiếu file cấu hình `/etc/zimbra-auto-ssl/config.conf`

| Tham số | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `SCHEDULE_TIME` | `"02:30"` | Giờ thực hiện gia hạn trong ngày (định dạng 24h `HH:MM`). |
| `RENEW_BEFORE_DAYS` | `"5"` | Số ngày gia hạn trước khi chứng chỉ hết hạn (`Expiry Date - N ngày`). |
| `NEXT_SCHEDULED_DATE` | `""` | Ngày giờ hẹn gia hạn kế tiếp do hệ thống tự động tính toán. |
| `SELECTED_DOMAINS` | `""` | Danh sách domain đã tích `[X]` để tự động gia hạn (domain không có ở đây sẽ không thực hiện). |
| `EXTRA_DOMAINS` | `""` | Các tên miền phụ nhập thêm thủ công ngoài danh sách quét từ Zimbra. |
| `EXCLUDE_DOMAINS` | `""` | Các tên miền luôn loại trừ khỏi quá trình gia hạn. |
| `PROTECT_COMMERCIAL_SSL` | `"true"` | Tự động nhận diện & chặn ghi đè các chứng chỉ SSL mua trả phí còn hạn (kể cả Wildcard & SNI). |
| `AUTO_DISCOVER_ZIMBRA_DOMAINS` | `"true"` | Bật/tắt quét tự động domain từ Zimbra (`zmprov -l getAllDomains -v`). |
| `DISCOVER_MAIL_PREFIX` | `"true"` | Tự động bổ sung `mail.<domain>` vào danh sách quét. |
| `DISCOVER_ROOT_DOMAIN` | `"false"` | Tự động bổ sung `<domain>` gốc vào danh sách quét. |
| `VERIFY_DNS_BEFORE_CERTBOT` | `"true"` | Kiểm tra bản ghi DNS A/AAAA trước khi gọi Certbot để tránh lỗi domain chưa trỏ DNS. |
| `ADMIN_EMAIL` | `""` | Email nhận thông báo từ Let's Encrypt (để trống tự lấy `admin@<domain>`). |
| `CERT_MODE` | `"sni"` | `"sni"` (mặc định): tách riêng 1 cert độc lập cho từng domain qua `zmdomaincertmgr`; `"san"`: gộp chung vào `commercial.crt`. |
| `RESTART_MODE` | `"full"` | `"full"`: chạy `zmcontrol restart`; `"services"`: chỉ restart độc lập `zmproxyctl`, `zmmailboxdctl`, `zmmtactl`. |
| `LOG_FILE` | `"/var/log/zimbra-auto-ssl.log"` | Đường dẫn lưu file nhật ký hoạt động (tự xoay vòng hàng tháng qua `logrotate`). |

---

## 6. Cơ chế bảo vệ an toàn cho Server Zimbra Production

1. **Không mất Email (SMTP Safe)**: Quá trình xin SSL chỉ dừng tạm `zmproxyctl` vài giây (Postfix MTA vẫn hoạt động). Khi chạy `zmcontrol restart` vào ban đêm (`02:30` sáng, mất ~60 giây), các mail server bên ngoài theo chuẩn RFC 5321 sẽ tự động giữ và gửi lại thư sau vài phút.
2. **Bảo toàn `$(zmhostname)` cho Zimbra LDAP / Mailboxd**: Luôn đảm bảo `$(zmhostname)` nằm ở vị trí Primary CN/SAN đầu tiên khi deploy vào `commercial.crt`, tránh lỗi xác thực TLS nội bộ của `zmldap` / `zmconfigd` / `zmmailboxd`.
3. **Ép chuẩn khóa RSA-2048 (`--key-type rsa`)**: Khắc phục lỗi Certbot 2.x/3.x mặc định tạo khóa ECDSA không tương thích với `zmcertmgr` trên Zimbra 8.8.15 / 9.0.
4. **Chống treo Proxy (`timeout 180s` + `EXIT trap`)**: Bọc `certbot` với giới hạn tối đa 180 giây; nếu mất mạng hoặc lỗi port 80, cơ chế `trap` tự động chạy `zmproxyctl start` ngay lập tức và lùi lịch thử lại vào ngày hôm sau.
5. **Chống dính Rate Limit Let's Encrypt**: Nếu đã có chứng chỉ RSA vừa cấp `< 24h` bao phủ đủ toàn bộ domain yêu cầu, hệ thống tái sử dụng trực tiếp để deploy vào Zimbra mà **0 giây dừng Proxy** và không tốn lượt gọi Let's Encrypt.
6. **Chứng chỉ gốc ISRG Root X1 tích hợp sẵn + Backup & Rollback**: Đóng gói sẵn `/usr/share/zimbra-auto-ssl/isrgrootx1.pem`, kiểm tra `zmcertmgr verifycrt comm` đạt 100% trước khi deploy, lưu tối đa 5 bản sao lưu tại `/var/backups/zimbra-auto-ssl/` và tự động khôi phục `commercial.key` cũ nếu `deploycrt` gặp lỗi.

---

## 7. Cấu trúc dự án & Tự đóng gói lại

```text
Auto-Renew-SSL-Zimbra-Email/
├── dist/
│   ├── zimbra-auto-ssl_1.1.0_all.deb            # Gói cài đặt cho Ubuntu / Debian
│   └── zimbra-auto-ssl-1.1.0-1.noarch.rpm       # Gói cài đặt cho CentOS 7 / RHEL / Rocky / Alma 8-9
├── src/
│   ├── usr/sbin/zimbra-auto-ssl                 # Chương trình chính & Giao diện Menu TUI
│   ├── etc/zimbra-auto-ssl/config.conf          # File cấu hình mặc định
│   ├── usr/share/zimbra-auto-ssl/isrgrootx1.pem # Chứng chỉ gốc Let's Encrypt ISRG Root X1
│   ├── etc/cron.d/zimbra-auto-ssl               # File lịch hẹn Cron đích danh
│   ├── etc/logrotate.d/zimbra-auto-ssl          # Cấu hình xoay vòng log hàng tháng
│   └── lib/systemd/system/                      # Systemd Service & Timer gốc
├── packaging/
│   ├── debian/                                  # Cấu hình đóng gói .deb (control, conffiles, postinst, prerm)
│   └── rpm/zimbra-auto-ssl.spec                 # Cấu hình đóng gói .rpm (rpmbuild spec)
├── build_packages.py                            # Công cụ build .deb & .rpm SHA-256 (Windows/Linux)
├── build.sh                                     # Script build nhanh trên Linux
├── CHANGELOG.md                                 # Lịch sử thay đổi các phiên bản
└── renew ssl zimbra.txt                         # Kịch bản gốc ban đầu
```

Để tự build lại cả 2 gói `.deb` và `.rpm` sau khi chỉnh sửa mã nguồn (chạy được trên cả Windows và Linux với Python 3):
```bash
python build_packages.py
```

---

## 8. Nâng cấp, Gỡ cài đặt & Xử lý sự cố (FAQ)

### Nâng cấp từ phiên bản cũ lên `v1.1.0` (Giữ nguyên toàn bộ cấu hình & lịch hẹn)
- **Ubuntu / Debian**:
  ```bash
  wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.1.0/zimbra-auto-ssl_1.1.0_all.deb
  sudo dpkg -i zimbra-auto-ssl_1.1.0_all.deb
  ```
- **CentOS / RHEL / Rocky / AlmaLinux**:
  ```bash
  wget https://github.com/0xAndyNew/Auto-Renew-SSL-Zimbra-Email/releases/download/v1.1.0/zimbra-auto-ssl-1.1.0-1.noarch.rpm
  sudo rpm -Uvh zimbra-auto-ssl-1.1.0-1.noarch.rpm
  ```

### Gỡ cài đặt gói
- **Ubuntu / Debian**: `sudo dpkg -r zimbra-auto-ssl` (hoặc `sudo dpkg -P zimbra-auto-ssl` để xóa cả config)
- **CentOS / RHEL / Rocky / AlmaLinux**: `sudo rpm -e zimbra-auto-ssl`

### Xử lý sự cố thường gặp
1. **Certbot báo lỗi `Timeout during connect` hoặc `Connection refused` trên Port 80**:
   - Đảm bảo Firewall (`ufw`, `firewalld`, `iptables`, hoặc Router NAT) đã mở cổng **`80/TCP`** từ Internet vào máy chủ Zimbra khi chạy xác thực Let's Encrypt.
2. **Muốn thay thế chứng chỉ SSL Mua cũ đã sắp hết hạn sang Let's Encrypt**:
   - Mở `sudo zimbra-auto-ssl` -> **Mục 4 (Cấu hình nâng cao)** -> Đổi `PROTECT_COMMERCIAL_SSL` sang `false` -> Quay lại **Mục 2** để cấp Let's Encrypt mới -> Bật lại `PROTECT_COMMERCIAL_SSL` về `true` nếu cần.
3. **Xem chi tiết lỗi khi gia hạn thất bại**:
   - Mở **Mục 5** trên giao diện TUI hoặc chạy: `sudo tail -n 100 /var/log/zimbra-auto-ssl.log`.

---

Xem chi tiết lịch sử thay đổi các phiên bản tại [CHANGELOG.md](CHANGELOG.md).
