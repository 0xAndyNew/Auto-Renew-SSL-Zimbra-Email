Name:           zimbra-auto-ssl
Version:        1.0.2
Release:        1
Summary:        Automatic & Interactive Let's Encrypt SSL Manager for Zimbra
License:        MIT
Group:          System Environment/Daemons
BuildArch:      noarch
Requires:       bash, openssl

%description
Goi cai dat, cau hinh va tu dong gia han SSL Let's Encrypt cho moi may chu Zimbra:
- Giao dien Menu do hoa tuong tac trong SSH Terminal (TUI)
- Tu dong quet toan bo domain tren Zimbra (1 tien trinh zmprov duy nhat)
- Chon domain gia han ngay hoac them vao lich gia han tu dong
- Tu dong nhan dien va bao ve SSL Mua (ke ca Wildcard & Zimbra SNI)
- Ep RSA-2048 cho Certbot 2.x/3.x & dat lich theo ngay het han thuc te

%install
mkdir -p %{buildroot}/usr/sbin
mkdir -p %{buildroot}/etc/zimbra-auto-ssl
mkdir -p %{buildroot}/usr/share/zimbra-auto-ssl
mkdir -p %{buildroot}/etc/cron.d
mkdir -p %{buildroot}/etc/logrotate.d
mkdir -p %{buildroot}/lib/systemd/system

install -m 0755 %{_sourcedir}/usr/sbin/zimbra-auto-ssl %{buildroot}/usr/sbin/zimbra-auto-ssl
install -m 0644 %{_sourcedir}/etc/zimbra-auto-ssl/config.conf %{buildroot}/etc/zimbra-auto-ssl/config.conf
install -m 0644 %{_sourcedir}/usr/share/zimbra-auto-ssl/isrgrootx1.pem %{buildroot}/usr/share/zimbra-auto-ssl/isrgrootx1.pem
install -m 0644 %{_sourcedir}/etc/cron.d/zimbra-auto-ssl %{buildroot}/etc/cron.d/zimbra-auto-ssl
install -m 0644 %{_sourcedir}/etc/logrotate.d/zimbra-auto-ssl %{buildroot}/etc/logrotate.d/zimbra-auto-ssl
install -m 0644 %{_sourcedir}/lib/systemd/system/zimbra-auto-ssl.service %{buildroot}/lib/systemd/system/zimbra-auto-ssl.service
install -m 0644 %{_sourcedir}/lib/systemd/system/zimbra-auto-ssl.timer %{buildroot}/lib/systemd/system/zimbra-auto-ssl.timer

%files
%defattr(-,root,root,-)
%dir %attr(0755,root,root) /etc/zimbra-auto-ssl
%dir %attr(0755,root,root) /usr/share/zimbra-auto-ssl
%attr(0755,root,root) /usr/sbin/zimbra-auto-ssl
%config(noreplace) %attr(0644,root,root) /etc/zimbra-auto-ssl/config.conf
%attr(0644,root,root) /usr/share/zimbra-auto-ssl/isrgrootx1.pem
%config(noreplace) %attr(0644,root,root) /etc/cron.d/zimbra-auto-ssl
%config(noreplace) %attr(0644,root,root) /etc/logrotate.d/zimbra-auto-ssl
%attr(0644,root,root) /lib/systemd/system/zimbra-auto-ssl.service
%attr(0644,root,root) /lib/systemd/system/zimbra-auto-ssl.timer

%post
chmod 755 /usr/sbin/zimbra-auto-ssl
ln -sf /usr/sbin/zimbra-auto-ssl /usr/bin/zimbra-auto-ssl 2>/dev/null || true
touch /var/log/zimbra-auto-ssl.log 2>/dev/null || true
chmod 640 /var/log/zimbra-auto-ssl.log 2>/dev/null || true
mkdir -p /var/backups/zimbra-auto-ssl 2>/dev/null || true
if command -v systemctl >/dev/null 2>&1; then
    systemctl daemon-reload >/dev/null 2>&1 || true
fi
if [ -f /etc/zimbra-auto-ssl/config.conf ]; then
    if grep -qE '^SELECTED_DOMAINS="[^"]+' /etc/zimbra-auto-ssl/config.conf 2>/dev/null; then
        /usr/sbin/zimbra-auto-ssl apply-schedule >/dev/null 2>&1 || true
    fi
fi
echo "======================================================================"
echo " CÀI ĐẶT THÀNH CÔNG: zimbra-auto-ssl v1.0.2"
echo "----------------------------------------------------------------------"
echo " • Gõ lệnh:  sudo zimbra-auto-ssl          -> Mở Giao diện Menu TUI"
echo " • Gõ lệnh:  sudo zimbra-auto-ssl status   -> Xem SSL & Ngày hẹn"
echo "======================================================================"

%preun
if [ "$1" = "0" ]; then
    if command -v systemctl >/dev/null 2>&1; then
        systemctl stop zimbra-auto-ssl.timer >/dev/null 2>&1 || true
        systemctl disable zimbra-auto-ssl.timer >/dev/null 2>&1 || true
        rm -rf /etc/systemd/system/zimbra-auto-ssl.timer.d 2>/dev/null || true
        systemctl daemon-reload >/dev/null 2>&1 || true
    fi
    rm -f /usr/bin/zimbra-auto-ssl 2>/dev/null || true
fi
