# Changelog

Mọi thay đổi quan trọng của dự án **Zimbra Auto-SSL Manager (`zimbra-auto-ssl`)** đều được ghi nhận tại đây.

---

## [1.1.0] - 2026-12-05

### Tính năng mới — Tách riêng từng chứng chỉ theo từng domain (Per-Domain SNI mặc định)
- **Mặc định tách riêng từng domain (`CERT_MODE="sni"`) — không gộp chung SAN**:
  - Mỗi domain được xin **1 chứng chỉ RSA-2048 độc lập** tại `/etc/letsencrypt/live/<domain>/` (không lộ tên miền của khách hàng khác trong SAN, không bị giới hạn 100 domain của Let's Encrypt).
  - Hostname chính (`$(zmhostname)`) được deploy vào `commercial.crt` qua `zmcertmgr deploycrt comm`.
  - Các domain phụ được tự động ánh xạ sang domain LDAP tương ứng trên Zimbra, tự động bật `zimbraReverseProxySNIEnabled=TRUE`, tự động gắn `zimbraVirtualHostname` nếu chưa có, lưu & xuất chứng chỉ SNI riêng vào `/opt/zimbra/conf/domaincerts/` qua `zmdomaincertmgr savecrt` + `deploycrts`.
  - Nếu chỉ cập nhật cert SNI (không thay `commercial.crt`), hệ thống chỉ chạy `zmproxyctl restart` (~5 giây, không cần khởi động lại Mailboxd/MTA/LDAP).
- **Gia hạn thông minh độc lập từng domain & Bảo vệ SSL Mua tách biệt**:
  - Khi tới ngày hẹn tự động (`cron-trigger`), chế độ `sni` **chỉ gia hạn đúng các domain sắp hết hạn** (`<= RENEW_BEFORE_DAYS`), không đụng tới các domain còn hạn dài.
  - Bảo vệ `PROTECT_COMMERCIAL_SSL` áp dụng độc lập từng domain: kể cả khi `commercial.crt` chính đang là SSL Mua trả phí, các domain phụ dùng Let's Encrypt vẫn được cấp/gia hạn SNI bình thường mà không đụng tới `commercial.crt`.
- **Tùy chọn chuyển đổi linh hoạt `CERT_MODE="sni" | "san"`**: Có thể chỉnh ngay trong TUI **Mục 4 (Cấu hình nâng cao)**, trong `/etc/zimbra-auto-ssl/config.conf`, hoặc qua cờ CLI `zimbra-auto-ssl renew -d ... --mode sni|san`.

---

## [1.0.3] - 2026-12-05

### Tối ưu tốc độ mở TUI & Trải nghiệm vận hành SSH
- **Mở giao diện TUI & `status` gần như tức thì (~0,1s thay vì 4–10s)**: `get_zimbra_hostname()` ưu tiên đọc trực tiếp `zimbra_server_hostname` từ `/opt/zimbra/conf/localconfig.xml` (mất ~0,01s) thay vì gọi `su - zimbra -c zmhostname` mỗi lần mở menu, giữ nguyên fallback về `zmhostname` và `hostname -f`.
- **Tối ưu kiểm tra trạng thái dịch vụ Zimbra (nhanh gấp 3 lần)**: `get_zimbra_services_status()` gom kiểm tra `zmproxyctl`, `zmmailboxdctl`, `zmmtactl` vào 1 phiên `su - zimbra` duy nhất.
- **Bổ sung hộp thoại chờ (`--infobox`) trong TUI**: Hiển thị thông báo trạng thái rõ ràng khi mở Mục 1 (xem chi tiết SSL & dịch vụ) hoặc Mục 2 (quét danh sách domain & DNS), tránh màn hình trống trong lúc `zmprov` chạy.
- **Tối ưu đường kẻ phân cách TUI**: Rút gọn độ dài đường kẻ menu chính xuống 58 ký tự để hiển thị đẹp, không bị rớt dòng trên các cửa sổ SSH hẹp.

---

## [1.0.2] - 2026-12-05

### Sửa lỗi từ kiểm thử thực tế trên Zimbra 10.1.20 (Ubuntu 22.04)
- **Sửa phát hiện cờ `--key-type rsa` trên Certbot (`certbot --help all`)**: Sửa điều kiện kiểm tra từ `certbot certonly --help` (vốn ẩn `--key-type` trên Certbot 1.10+/2.x/3.x) sang `certbot --help all`, đảm bảo luôn ép khóa **RSA-2048** chính xác trên Certbot 2.x/3.x.
- **Tránh sinh tên miền ảo `mail.mail.<domain>` khi quét Zimbra**: Trong `discover_zimbra_domains()`, không ghép thêm tiền tố `mail.` cho các `zimbraDomainName` đã bắt đầu bằng `mail.` hoặc trùng `zmhostname`.
- **Chống treo khi chạy `status` / `list-domains` không dùng `sudo`**: Bổ sung `require_root` cho 2 lệnh này và chỉ gọi `su - zimbra` khi đang ở quyền `root` (`id -u == 0`), tránh hiện tượng `su` đứng chờ nhập mật khẩu user `zimbra` vô thời hạn.
- **Nhận diện chứng chỉ tự ký mặc định của Zimbra mới cài (`server.crt`)**: Fallback đọc `/opt/zimbra/ssl/zimbra/server/server.crt` để hiển thị rõ `Zimbra Self-Signed` thay vì `Chưa có SSL`, đồng thời vẫn coi chứng chỉ tự ký là cần cấp Let's Encrypt ngay trong logic tính lịch tự động.
- **Validate chặt tham số CLI `set-schedule` & tối ưu `list-domains`**: Kiểm tra chặt định dạng 24h `HH:MM` và số ngày `1–85` trên `set-schedule` (chuẩn hóa 2 chữ số `HH:MM`), và bỏ lời gọi thừa `get_server_ips()` trong `list-domains`.

---

## [1.0.1] - 2026-11-23

### Khắc phục lỗi & Gia cố an toàn Production
- **Ép chuẩn khóa RSA-2048 trên Certbot 2.x/3.x**: Tự động phát hiện và truyền cờ `--key-type rsa --rsa-key-size 2048` để đảm bảo `zmcertmgr verifycrt` trên Zimbra 8.7 / 8.8.15 / 9.0 / 10.x không bị lỗi do Certbot 2.x mặc định tạo khóa ECDSA.
- **Ưu tiên đọc chứng chỉ thực tế đang chạy trên Zimbra**: `find_cert_file_for_domain()` và `run_scheduled_renewal()` ưu tiên kiểm tra `/opt/zimbra/conf/domaincerts/` và `/opt/zimbra/ssl/zimbra/commercial/commercial.crt` trước `/etc/letsencrypt/live/`, tránh bỏ sót gia hạn khi có chứng chỉ chưa deploy hoặc nhầm lẫn khi server chuyển sang dùng SSL Mua.
- **Nhận diện & bảo vệ Wildcard Paid SSL (`*.domain.com`) và Zimbra SNI (`domaincerts/`)**: Bổ sung so khớp wildcard `*.parent.tld` trong `cert_covers_domain()` và quét thư mục `/opt/zimbra/conf/domaincerts/`.
- **Tối ưu hiệu năng quét Domain Zimbra (1 tiến trình JVM duy nhất)**: Chuyển sang 1 lệnh `zmprov -l getAllDomains -v` duy nhất thay vì vòng lặp gọi `zmprov` theo từng domain, tránh tăng tải RAM/CPU trên server nhiều domain.
- **Tự động co giãn kích thước cửa sổ TUI**: Tính toán chiều rộng/cao theo `tput cols` / `tput lines`, tránh crash `dialog` trên cửa sổ PuTTY 80x24 mặc định.
- **Tương thích Systemd 219 (CentOS 7) & Systemd 237 (Ubuntu 18.04) + Chống ghi đúp Log**: Bỏ `StandardOutput=append:` trong `zimbra-auto-ssl.service`, chuyển cấu hình lịch timer sang Systemd Drop-in (`/etc/systemd/system/zimbra-auto-ssl.timer.d/schedule.conf`), và kiểm tra inode fd 1 trong `log_msg()` để chống ghi đúp log khi chạy qua Cron.
- **Chống dính Rate Limit Let's Encrypt**: Tự động tái sử dụng chứng chỉ RSA vừa cấp `< 24h` nếu đã đủ domain yêu cầu (0s dừng Proxy), bổ sung tùy chọn `--force-reissue` khi cần ép cấp mới.
- **Nâng cấp đóng gói `.deb` & `.rpm`**:
  - Gói `.deb`: Sửa `prerm` chỉ dừng/tắt timer khi `remove`/`purge` (không tắt khi `upgrade`), đưa `/etc/cron.d/zimbra-auto-ssl` & `/etc/logrotate.d/zimbra-auto-ssl` vào `conffiles`, chuyển `whiptail | dialog` sang `Recommends`, và tự khôi phục lịch trong `postinst` khi nâng cấp.
  - Gói `.rpm`: Nâng cấp đầy đủ chuẩn **SHA-256** (`RPMSIGTAG_SHA256`, `FILEDIGESTALGO=8`, `PAYLOADDIGEST` SHA-256) kèm `SHA-1`/`MD5` để cài đặt chuẩn trên cả CentOS 7 lẫn RHEL / Rocky / AlmaLinux 8 & 9.
- **Gia cố vận hành & CLI**: Thêm kiểm tra quyền `root`, kiểm tra `zmproxyctl status` & chờ nhả port 80 trước khi xét dừng `zmmailboxdctl`, tách độc lập các lệnh restart trong `RESTART_MODE="services"`, lọc ký tự shell nguy hiểm trong `save_config_value()`, sửa `auto-add` cộng dồn (dedup) và thêm lệnh `auto-remove`.

---

## [1.0.0] - 2026-11-22

### Phát hành đầu tiên
- Đóng gói hoàn chỉnh `.deb` (Ubuntu/Debian) và `.rpm` (CentOS/RHEL/Rocky/AlmaLinux) cho công cụ `zimbra-auto-ssl`.
- Tích hợp Giao diện Menu đồ họa tương tác trong SSH Terminal (TUI 5 mục: Xem thông tin SSL, Chọn Domain `[X]` Gia hạn ngay / Thêm tự động, Cài đặt lịch, Cấu hình nâng cao, Xem Log).
- Cơ chế Đặt lịch Đích danh theo Ngày hết hạn thực tế của chứng chỉ (`Expiry Date - RENEW_BEFORE_DAYS`), không quét liên tục hàng ngày.
- Cơ chế bảo vệ SSL Mua trả phí (`PROTECT_COMMERCIAL_SSL`), tích hợp sẵn chứng chỉ gốc `ISRG Root X1`, kiểm tra `zmcertmgr verifycrt`, bảo toàn `zmhostname`, giới hạn `timeout 180s`, `trap` tự bật lại `zmproxyctl` khi lỗi, và cô lập thư mục backup tại `/var/backups/zimbra-auto-ssl/`.
