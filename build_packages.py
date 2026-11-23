#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Công cụ đóng gói đa nền tảng (Windows / Linux) tạo file cài đặt chuẩn:
  1. dist/zimbra-auto-ssl_1.0.1_all.deb       (Ubuntu / Debian)
  2. dist/zimbra-auto-ssl-1.0.1-1.noarch.rpm  (CentOS 7 / RHEL / Rocky / AlmaLinux 8 & 9)

Đảm bảo:
  - 100% file script dùng chuẩn xuống dòng Unix (LF) và phân quyền POSIX (0755/0644)
  - Gói .rpm hỗ trợ đầy đủ SHA-256 (RHEL/Rocky/Alma 8 & 9) kèm SHA-1/MD5 (CentOS 7)
"""

import gzip
import hashlib
import io
import os
import struct
import tarfile
import time
from pathlib import Path

PKG_NAME = "zimbra-auto-ssl"
PKG_VERSION = "1.0.1"
PKG_RELEASE = "1"
BUILD_TIME = int(time.time())

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
DEB_DIR = ROOT_DIR / "packaging" / "debian"
DIST_DIR = ROOT_DIR / "dist"


def read_unix_bytes(path: Path) -> bytes:
    """Đọc file và chuẩn hóa toàn bộ CRLF -> LF cho Linux."""
    raw = path.read_bytes()
    return raw.replace(b"\r\n", b"\n")


# Danh sách các thư mục riêng của gói (dùng cho cả .deb và .rpm)
PACKAGE_OWNED_DIRS = [
    {"dest": "/etc/zimbra-auto-ssl", "mode": 0o755},
    {"dest": "/usr/share/zimbra-auto-ssl", "mode": 0o755},
]

# Danh sách các file sẽ đóng gói vào hệ thống Linux
PAYLOAD_FILES = [
    {
        "src": SRC_DIR / "usr" / "sbin" / "zimbra-auto-ssl",
        "dest": "/usr/sbin/zimbra-auto-ssl",
        "mode": 0o755,
        "is_config": False,
    },
    {
        "src": SRC_DIR / "etc" / "zimbra-auto-ssl" / "config.conf",
        "dest": "/etc/zimbra-auto-ssl/config.conf",
        "mode": 0o644,
        "is_config": True,
    },
    {
        "src": SRC_DIR / "usr" / "share" / "zimbra-auto-ssl" / "isrgrootx1.pem",
        "dest": "/usr/share/zimbra-auto-ssl/isrgrootx1.pem",
        "mode": 0o644,
        "is_config": False,
    },
    {
        "src": SRC_DIR / "etc" / "cron.d" / "zimbra-auto-ssl",
        "dest": "/etc/cron.d/zimbra-auto-ssl",
        "mode": 0o644,
        "is_config": True,
    },
    {
        "src": SRC_DIR / "etc" / "logrotate.d" / "zimbra-auto-ssl",
        "dest": "/etc/logrotate.d/zimbra-auto-ssl",
        "mode": 0o644,
        "is_config": True,
    },
    {
        "src": SRC_DIR / "lib" / "systemd" / "system" / "zimbra-auto-ssl.service",
        "dest": "/lib/systemd/system/zimbra-auto-ssl.service",
        "mode": 0o644,
        "is_config": False,
    },
    {
        "src": SRC_DIR / "lib" / "systemd" / "system" / "zimbra-auto-ssl.timer",
        "dest": "/lib/systemd/system/zimbra-auto-ssl.timer",
        "mode": 0o644,
        "is_config": False,
    },
]


def add_tar_bytes(tf: tarfile.TarFile, name: str, data: bytes, mode: int, is_dir: bool = False):
    ti = tarfile.TarInfo(name=name)
    ti.uid = 0
    ti.gid = 0
    ti.uname = "root"
    ti.gname = "root"
    ti.mtime = BUILD_TIME
    if is_dir:
        ti.type = tarfile.DIRTYPE
        ti.mode = 0o755
        ti.size = 0
        tf.addfile(ti)
    else:
        ti.type = tarfile.REGTYPE
        ti.mode = mode
        ti.size = len(data)
        tf.addfile(ti, io.BytesIO(data))


def make_ar_entry(filename: str, data: bytes) -> bytes:
    header = (
        f"{filename:<16}"
        f"{BUILD_TIME:<12}"
        f"{0:<6}"
        f"{0:<6}"
        f"{'100644':<8}"
        f"{len(data):<10}"
        "`\n"
    ).encode("ascii")
    pad = b"\n" if (len(data) % 2 == 1) else b""
    return header + data + pad


def build_deb_package() -> Path:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    deb_path = DIST_DIR / f"{PKG_NAME}_{PKG_VERSION}_all.deb"

    # 1. Tạo data.tar.gz và bảng md5sums
    data_tar_buf = io.BytesIO()
    md5_lines = []
    total_installed_bytes = 0

    with gzip.GzipFile(filename="", mode="wb", fileobj=data_tar_buf, mtime=BUILD_TIME) as gz:
        with tarfile.open(mode="w", fileobj=gz, format=tarfile.GNU_FORMAT) as tf:
            add_tar_bytes(tf, ".", b"", 0o755, is_dir=True)
            created_dirs = {"."}
            for item in PAYLOAD_FILES:
                rel_path = item["dest"].lstrip("/")
                parts = rel_path.split("/")
                cur = "."
                for p in parts[:-1]:
                    cur = f"{cur}/{p}"
                    if cur not in created_dirs:
                        add_tar_bytes(tf, cur, b"", 0o755, is_dir=True)
                        created_dirs.add(cur)

                content = read_unix_bytes(item["src"])
                total_installed_bytes += len(content)
                add_tar_bytes(tf, f"./{rel_path}", content, item["mode"], is_dir=False)
                md5_hex = hashlib.md5(content).hexdigest()
                md5_lines.append(f"{md5_hex}  {rel_path}\n")

    data_tar_gz = data_tar_buf.getvalue()

    # 2. Tạo control.tar.gz
    control_raw = read_unix_bytes(DEB_DIR / "control").decode("utf-8")
    installed_kb = max(1, (total_installed_bytes + 1023) // 1024)
    if "Installed-Size:" not in control_raw:
        control_raw = control_raw.replace(
            "Architecture: all\n",
            f"Architecture: all\nInstalled-Size: {installed_kb}\n",
        )
    control_bytes = control_raw.encode("utf-8")
    conffiles_bytes = read_unix_bytes(DEB_DIR / "conffiles")
    postinst_bytes = read_unix_bytes(DEB_DIR / "postinst")
    prerm_bytes = read_unix_bytes(DEB_DIR / "prerm")
    md5sums_bytes = "".join(md5_lines).encode("utf-8")

    ctrl_tar_buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=ctrl_tar_buf, mtime=BUILD_TIME) as gz:
        with tarfile.open(mode="w", fileobj=gz, format=tarfile.GNU_FORMAT) as tf:
            add_tar_bytes(tf, ".", b"", 0o755, is_dir=True)
            add_tar_bytes(tf, "./control", control_bytes, 0o644)
            add_tar_bytes(tf, "./conffiles", conffiles_bytes, 0o644)
            add_tar_bytes(tf, "./md5sums", md5sums_bytes, 0o644)
            add_tar_bytes(tf, "./postinst", postinst_bytes, 0o755)
            add_tar_bytes(tf, "./prerm", prerm_bytes, 0o755)

    control_tar_gz = ctrl_tar_buf.getvalue()

    # 3. Đóng gói chuẩn Debian ar archive
    ar_bytes = (
        b"!<arch>\n"
        + make_ar_entry("debian-binary", b"2.0\n")
        + make_ar_entry("control.tar.gz", control_tar_gz)
        + make_ar_entry("data.tar.gz", data_tar_gz)
    )
    deb_path.write_bytes(ar_bytes)
    return deb_path


# ==============================================================================
# RPM v3/v4 BINARY BUILDER (Chuẩn CPIO newc + SHA-256 cho RHEL 8/9 & CentOS 7)
# ==============================================================================
RPM_NULL_TYPE = 0
RPM_CHAR_TYPE = 1
RPM_INT8_TYPE = 2
RPM_INT16_TYPE = 3
RPM_INT32_TYPE = 4
RPM_STRING_TYPE = 6
RPM_BIN_TYPE = 7
RPM_STRING_ARRAY_TYPE = 8
RPM_I18NSTRING_TYPE = 9

PGPHASHALGO_SHA256 = 8


def build_cpio_newc_entry(name: str, data: bytes, mode: int, ino: int, nlink: int = 1) -> bytes:
    """Tạo một bản ghi SVR4 ASCII CPIO (070701)."""
    name_bytes = name.encode("utf-8") + b"\x00"
    namesize = len(name_bytes)
    filesize = len(data)
    header = (
        "070701"
        f"{ino:08X}"
        f"{mode:08X}"
        f"{0:08X}"  # uid
        f"{0:08X}"  # gid
        f"{nlink:08X}"  # nlink
        f"{BUILD_TIME:08X}"
        f"{filesize:08X}"
        f"{0:08X}"  # devmajor
        f"{1:08X}"  # devminor
        f"{0:08X}"  # rdevmajor
        f"{0:08X}"  # rdevminor
        f"{namesize:08X}"
        f"{0:08X}"  # check
    ).encode("ascii")

    out = bytearray(header + name_bytes)
    while len(out) % 4 != 0:
        out.append(0)
    out.extend(data)
    while len(out) % 4 != 0:
        out.append(0)
    return bytes(out)


def build_rpm_header_block(entries: list, region_tag: int) -> bytes:
    """
    Xây dựng RPM Header block chuẩn có Immutable Region Trailer (Tag 62 hoặc 63).
    entries: list of (tag, dtype, values)
    """
    entries_sorted = sorted(entries, key=lambda x: x[0])
    index_list = []
    store = bytearray()

    def align_store(alignment: int):
        while len(store) % alignment != 0:
            store.append(0)

    for tag, dtype, val in entries_sorted:
        if dtype == RPM_INT32_TYPE:
            align_store(4)
            offset = len(store)
            arr = val if isinstance(val, (list, tuple)) else [val]
            count = len(arr)
            for v in arr:
                store.extend(struct.pack("!I", v & 0xFFFFFFFF))
        elif dtype == RPM_INT16_TYPE:
            align_store(2)
            offset = len(store)
            arr = val if isinstance(val, (list, tuple)) else [val]
            count = len(arr)
            for v in arr:
                store.extend(struct.pack("!H", v & 0xFFFF))
        elif dtype in (RPM_STRING_TYPE, RPM_I18NSTRING_TYPE):
            offset = len(store)
            count = 1
            s_bytes = val.encode("utf-8") if isinstance(val, str) else val
            store.extend(s_bytes + b"\x00")
        elif dtype == RPM_STRING_ARRAY_TYPE:
            offset = len(store)
            count = len(val)
            for s in val:
                s_bytes = s.encode("utf-8") if isinstance(s, str) else s
                store.extend(s_bytes + b"\x00")
        elif dtype == RPM_BIN_TYPE:
            offset = len(store)
            count = len(val)
            store.extend(val)
        else:
            raise ValueError(f"Unsupported RPM dtype: {dtype}")

        index_list.append((tag, dtype, offset, count))

    total_tags_with_region = len(index_list) + 1
    region_offset = len(store)
    neg_offset = -(total_tags_with_region * 16)
    region_trailer = struct.pack("!IIiI", region_tag, RPM_BIN_TYPE, neg_offset, 16)
    store.extend(region_trailer)

    all_indexes = [(region_tag, RPM_BIN_TYPE, region_offset, 16)] + index_list

    header_magic = b"\x8e\xad\xe8\x01\x00\x00\x00\x00"
    header_counts = struct.pack("!II", len(all_indexes), len(store))
    index_bytes = b"".join(struct.pack("!IIII", t, d, o, c) for (t, d, o, c) in all_indexes)
    return header_magic + header_counts + index_bytes + bytes(store)


def build_rpm_package() -> Path:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    rpm_path = DIST_DIR / f"{PKG_NAME}-{PKG_VERSION}-{PKG_RELEASE}.noarch.rpm"

    # 1. Tạo CPIO payload và thu thập metadata (dùng SHA-256 cho FILEDIGESTS)
    cpio_buf = bytearray()
    dirnames = []
    dir_to_idx = {}
    basenames = []
    dirindexes = []
    filesizes = []
    filemodes = []
    filerdevs = []
    filemtimes = []
    filedigests = []
    filelinktos = []
    fileflags = []
    fileusernames = []
    filegroupnames = []
    filedevices = []
    fileinodes = []
    filelangs = []

    total_size = 0
    ino = 1

    rpm_items = [
        {"dest": d["dest"], "mode": d["mode"], "is_dir": True, "is_config": False, "src": None}
        for d in PACKAGE_OWNED_DIRS
    ] + [
        {"dest": f["dest"], "mode": f["mode"], "is_dir": False, "is_config": f["is_config"], "src": f["src"]}
        for f in PAYLOAD_FILES
    ]
    sorted_files = sorted(rpm_items, key=lambda x: x["dest"])

    for item in sorted_files:
        dest = item["dest"]
        is_dir = item["is_dir"]
        if is_dir:
            content = b""
            fsize = 0
            full_mode = 0o040000 | item["mode"]
            digest_str = ""
            nlink = 2
        else:
            content = read_unix_bytes(item["src"])
            fsize = len(content)
            total_size += fsize
            full_mode = 0o100000 | item["mode"]
            digest_str = hashlib.sha256(content).hexdigest()
            nlink = 1

        parent_dir = os.path.dirname(dest)
        if not parent_dir.endswith("/"):
            parent_dir += "/"
        bname = os.path.basename(dest)

        if parent_dir not in dir_to_idx:
            dir_to_idx[parent_dir] = len(dirnames)
            dirnames.append(parent_dir)

        dirindexes.append(dir_to_idx[parent_dir])
        basenames.append(bname)
        filesizes.append(fsize)
        filemodes.append(full_mode)
        filerdevs.append(0)
        filemtimes.append(BUILD_TIME)
        filedigests.append(digest_str)
        filelinktos.append("")
        # RPMFILE_CONFIG (1) | RPMFILE_NOREPLACE (16) = 17
        fileflags.append(17 if item["is_config"] else 0)
        fileusernames.append("root")
        filegroupnames.append("root")
        filedevices.append(1)
        fileinodes.append(ino)
        filelangs.append("")

        cpio_rel_name = "." + dest
        cpio_buf.extend(build_cpio_newc_entry(cpio_rel_name, content, full_mode, ino, nlink=nlink))
        ino += 1

    cpio_buf.extend(build_cpio_newc_entry("TRAILER!!!", b"", 0, 0))
    uncompressed_cpio = bytes(cpio_buf)

    gz_cpio_buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=gz_cpio_buf, compresslevel=9, mtime=BUILD_TIME) as gz:
        gz.write(uncompressed_cpio)
    compressed_cpio = gz_cpio_buf.getvalue()
    payload_sha256_hex = hashlib.sha256(compressed_cpio).hexdigest()

    # 2. Script %post và %preun
    postin_script = """chmod 755 /usr/sbin/zimbra-auto-ssl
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
echo " CÀI ĐẶT THÀNH CÔNG: zimbra-auto-ssl v1.0.1"
echo "----------------------------------------------------------------------"
echo " • Gõ lệnh:  sudo zimbra-auto-ssl          -> Mở Giao diện Menu TUI"
echo " • Gõ lệnh:  sudo zimbra-auto-ssl status   -> Xem SSL & Ngày hẹn"
echo "======================================================================"
"""

    preun_script = """if [ "$1" = "0" ]; then
    if command -v systemctl >/dev/null 2>&1; then
        systemctl stop zimbra-auto-ssl.timer >/dev/null 2>&1 || true
        systemctl disable zimbra-auto-ssl.timer >/dev/null 2>&1 || true
        rm -rf /etc/systemd/system/zimbra-auto-ssl.timer.d 2>/dev/null || true
        systemctl daemon-reload >/dev/null 2>&1 || true
    fi
    rm -f /usr/bin/zimbra-auto-ssl 2>/dev/null || true
fi
"""

    # 3. Xây dựng RPM Metadata Header (kèm SHA-256 File/Payload Digests cho RHEL/Rocky/Alma 8 & 9)
    header_entries = [
        (100, RPM_STRING_ARRAY_TYPE, ["C"]),  # HEADERI18NTABLE
        (1000, RPM_STRING_TYPE, PKG_NAME),  # NAME
        (1001, RPM_STRING_TYPE, PKG_VERSION),  # VERSION
        (1002, RPM_STRING_TYPE, PKG_RELEASE),  # RELEASE
        (1004, RPM_I18NSTRING_TYPE, "Automatic & Interactive Let's Encrypt SSL Manager for Zimbra"),  # SUMMARY
        (
            1005,
            RPM_I18NSTRING_TYPE,
            "Goi cai dat, cau hinh va tu dong gia han SSL Let's Encrypt cho moi may chu Zimbra "
            "kem Giao dien Menu TUI, Bao ve SSL Mua (Wildcard & SNI) va Dat lich theo Ngay het han chung chi.",
        ),  # DESCRIPTION
        (1006, RPM_INT32_TYPE, BUILD_TIME),  # BUILDTIME
        (1007, RPM_STRING_TYPE, "zimbra-build-host"),  # BUILDHOST
        (1009, RPM_INT32_TYPE, total_size),  # SIZE
        (1014, RPM_STRING_TYPE, "MIT"),  # LICENSE
        (1016, RPM_I18NSTRING_TYPE, "System Environment/Daemons"),  # GROUP
        (1021, RPM_STRING_TYPE, "linux"),  # OS
        (1022, RPM_STRING_TYPE, "noarch"),  # ARCH
        (1024, RPM_STRING_TYPE, postin_script),  # POSTIN
        (1025, RPM_STRING_TYPE, preun_script),  # PREUN
        (1028, RPM_INT32_TYPE, filesizes),  # FILESIZES
        (1030, RPM_INT16_TYPE, filemodes),  # FILEMODES
        (1033, RPM_INT16_TYPE, filerdevs),  # FILERDEVS
        (1034, RPM_INT32_TYPE, filemtimes),  # FILEMTIMES
        (1035, RPM_STRING_ARRAY_TYPE, filedigests),  # FILEDIGESTS (SHA-256 via tag 5011=8)
        (1036, RPM_STRING_ARRAY_TYPE, filelinktos),  # FILELINKTOS
        (1037, RPM_INT32_TYPE, fileflags),  # FILEFLAGS
        (1039, RPM_STRING_ARRAY_TYPE, fileusernames),  # FILEUSERNAME
        (1040, RPM_STRING_ARRAY_TYPE, filegroupnames),  # FILEGROUPNAME
        (1044, RPM_STRING_TYPE, f"{PKG_NAME}-{PKG_VERSION}-{PKG_RELEASE}.src.rpm"),  # SOURCERPM
        (1047, RPM_STRING_ARRAY_TYPE, [PKG_NAME]),  # PROVIDENAME
        (1048, RPM_INT32_TYPE, [0, 0, 0]),  # REQUIREFLAGS
        (1049, RPM_STRING_ARRAY_TYPE, ["/bin/bash", "/bin/sh", "openssl"]),  # REQUIRENAME
        (1050, RPM_STRING_ARRAY_TYPE, ["", "", ""]),  # REQUIREVERSION
        (1085, RPM_STRING_TYPE, "/bin/sh"),  # POSTINPROG
        (1087, RPM_STRING_TYPE, "/bin/sh"),  # PREUNPROG
        (1095, RPM_INT32_TYPE, filedevices),  # FILEDEVICES
        (1096, RPM_INT32_TYPE, fileinodes),  # FILEINODES
        (1097, RPM_STRING_ARRAY_TYPE, filelangs),  # FILELANGS
        (1112, RPM_INT32_TYPE, [8]),  # PROVIDEFLAGS (RPMSENSE_EQUAL)
        (1113, RPM_STRING_ARRAY_TYPE, [f"{PKG_VERSION}-{PKG_RELEASE}"]),  # PROVIDEVERSION
        (1116, RPM_INT32_TYPE, dirindexes),  # DIRINDEXES
        (1117, RPM_STRING_ARRAY_TYPE, basenames),  # BASENAMES
        (1118, RPM_STRING_ARRAY_TYPE, dirnames),  # DIRNAMES
        (1124, RPM_STRING_TYPE, "cpio"),  # PAYLOADFORMAT
        (1125, RPM_STRING_TYPE, "gzip"),  # PAYLOADCOMPRESSOR
        (1126, RPM_STRING_TYPE, "9"),  # PAYLOADFLAGS
        (5011, RPM_INT32_TYPE, PGPHASHALGO_SHA256),  # RPMTAG_FILEDIGESTALGO = SHA-256
        (5062, RPM_STRING_TYPE, "utf-8"),  # RPMTAG_ENCODING
        (5092, RPM_STRING_ARRAY_TYPE, [payload_sha256_hex]),  # RPMTAG_PAYLOADDIGEST
        (5093, RPM_INT32_TYPE, PGPHASHALGO_SHA256),  # RPMTAG_PAYLOADDIGESTALGO = SHA-256
    ]

    metadata_header = build_rpm_header_block(header_entries, region_tag=63)
    header_plus_payload = metadata_header + compressed_cpio

    # 4. Xây dựng Signature Header (Tag 62: gồm cả SHA-256 cho RHEL 9 lẫn SHA-1/MD5 cho CentOS 7)
    sha1_hex = hashlib.sha1(metadata_header).hexdigest()
    sha256_hex = hashlib.sha256(metadata_header).hexdigest()
    md5_bin = hashlib.md5(header_plus_payload).digest()
    sig_entries = [
        (269, RPM_STRING_TYPE, sha1_hex),  # RPMSIGTAG_SHA1
        (273, RPM_STRING_TYPE, sha256_hex),  # RPMSIGTAG_SHA256
        (1000, RPM_INT32_TYPE, len(header_plus_payload)),  # RPMSIGTAG_SIZE
        (1004, RPM_BIN_TYPE, md5_bin),  # RPMSIGTAG_MD5
        (1007, RPM_INT32_TYPE, len(uncompressed_cpio)),  # RPMSIGTAG_PAYLOADSIZE
    ]
    sig_header = bytearray(build_rpm_header_block(sig_entries, region_tag=62))
    while len(sig_header) % 8 != 0:
        sig_header.append(0)

    # 5. Xây dựng 96-byte RPM Lead
    pkg_full_name = f"{PKG_NAME}-{PKG_VERSION}-{PKG_RELEASE}".encode("ascii")
    pkg_full_name = pkg_full_name[:65].ljust(66, b"\x00")
    lead = struct.pack(
        "!4sBBhh66shh16s",
        b"\xed\xab\xee\xdb",  # magic
        3,  # major
        0,  # minor
        0,  # type (0 = binary)
        255,  # archnum (noarch)
        pkg_full_name,
        1,  # osnum (1 = Linux)
        5,  # signature_type (5 = Header-style)
        b"\x00" * 16,
    )

    rpm_path.write_bytes(lead + bytes(sig_header) + header_plus_payload)
    return rpm_path


def main():
    print("==================================================================")
    print(f" ĐANG ĐÓNG GÓI {PKG_NAME} v{PKG_VERSION} (.deb & .rpm)")
    print("==================================================================")
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    for old_pkg in DIST_DIR.glob(f"{PKG_NAME}*"):
        if old_pkg.suffix in (".deb", ".rpm"):
            old_pkg.unlink()

    deb_file = build_deb_package()
    print(f"[OK] Đã tạo gói Debian/Ubuntu : {deb_file} ({deb_file.stat().st_size:,} bytes)")

    rpm_file = build_rpm_package()
    print(f"[OK] Đã tạo gói RHEL/CentOS   : {rpm_file} ({rpm_file.stat().st_size:,} bytes)")
    print("==================================================================")


if __name__ == "__main__":
    main()
