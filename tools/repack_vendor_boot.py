#!/usr/bin/env python3
"""
Repack stock Realme P1 5G (RE5C86L1 / RMX3870) vendor_boot.img (v4) with a TWRP recovery ramdisk.

Design:
  - Preserves stock header v4 fields (page_size, load addresses, cmdline, bootconfig)
  - Preserves stock fragment [0] (PLATFORM, unnamed) BYTE-FOR-BYTE so all 212 stock
    6.6.82-android15-8-o kernel modules (display, touch, TEE, UFS, USB) and fstab.mt6877 stay intact
  - Replaces fragment [1] (RECOVERY, name='recovery') with the built TWRP recovery ramdisk
    compressed as LZ4 legacy (0x184c2102, matching stock)
  - Optionally grafts stock system/bin/mtk_plpath_utils if absent from the TWRP ramdisk
  - Preserves stock DTB byte-for-byte
  - Verifies final image fits inside the 64 MB vendor_boot partition (67108864 bytes)
"""
import argparse
import gzip
import lzma
import os
import struct
import subprocess
import sys

PARTITION_SIZE = 67108864  # 64 MB (verified on RMX3870)
RAMDISK_TYPE_PLATFORM = 1
RAMDISK_TYPE_RECOVERY = 2


def align(x: int, p: int) -> int:
    return (x + p - 1) // p * p


def pad(buf: bytes, p: int) -> bytes:
    rem = len(buf) % p
    return buf if rem == 0 else buf + b"\x00" * (p - rem)


def decompress_ramdisk(blob: bytes) -> bytes:
    if blob[:4] in (b"\x02\x21\x4c\x18", b"\x04\x22\x4d\x18"):
        proc = subprocess.run(["lz4", "-dc"], input=blob, capture_output=True)
        if proc.returncode != 0:
            sys.exit(f"ERROR: lz4 decompression failed: {proc.stderr.decode(errors='replace')}")
        return proc.stdout
    if blob[:2] == b"\x1f\x8b":
        return gzip.decompress(blob)
    if blob[:6] == b"\xfd7zXZ\x00":
        return lzma.decompress(blob)
    if blob[:6] in (b"070701", b"070702"):
        return blob
    sys.exit(f"ERROR: Unsupported ramdisk compression magic: {blob[:8].hex()}")


def compress_lz4_legacy(raw_cpio: bytes) -> bytes:
    proc = subprocess.run(["lz4", "-l", "-9", "-c"], input=raw_cpio, capture_output=True)
    if proc.returncode != 0:
        sys.exit(f"ERROR: lz4 legacy compression failed: {proc.stderr.decode(errors='replace')}")
    out = proc.stdout
    if out[:4] != b"\x02\x21\x4c\x18":
        sys.exit(f"ERROR: Expected LZ4 legacy magic 02214c18, got {out[:4].hex()}")
    return out


def parse_vendor_boot_v4(data: bytes):
    if data[:8] != b"VNDRBOOT":
        sys.exit(f"ERROR: Not a VNDRBOOT image (magic={data[:8]!r})")
    hver, ps, kaddr, raddr, vrsz = struct.unpack("<IIIII", data[8:28])
    if hver < 4:
        sys.exit(f"ERROR: Expected vendor_boot header v4, got v{hver}")
    hsz, dtbsz = struct.unpack("<II", data[2096:2104])
    tsz, tnum, tesz, bcsz = struct.unpack("<IIII", data[2112:2128])
    off_ram = align(hsz, ps)
    off_dtb = off_ram + align(vrsz, ps)
    off_tbl = off_dtb + align(dtbsz, ps)
    off_bc = off_tbl + align(tsz, ps)

    ram_blob = data[off_ram : off_ram + vrsz]
    dtb = data[off_dtb : off_dtb + dtbsz]
    bootconfig = data[off_bc : off_bc + bcsz]

    entries = []
    for i in range(tnum):
        ent = bytearray(data[off_tbl + i * tesz : off_tbl + (i + 1) * tesz])
        fsz, foff, ftype = struct.unpack("<III", ent[:12])
        fname = ent[12:44].split(b"\x00", 1)[0].decode("utf-8", "replace")
        entries.append({
            "raw_entry": ent,
            "size": fsz,
            "offset": foff,
            "type": ftype,
            "name": fname,
            "data": ram_blob[foff : foff + fsz],
        })

    return {
        "header": bytearray(data[:hsz]),
        "page_size": ps,
        "header_size": hsz,
        "dtb": dtb,
        "table_entry_size": tesz,
        "bootconfig": bootconfig,
        "entries": entries,
    }


def extract_twrp_ramdisk(path: str) -> bytes:
    with open(path, "rb") as f:
        blob = f.read()
    if blob[:8] == b"VNDRBOOT":
        parsed = parse_vendor_boot_v4(blob)
        rec = [e for e in parsed["entries"] if e["type"] == RAMDISK_TYPE_RECOVERY]
        if rec:
            print(f"Found RECOVERY fragment '{rec[0]['name']}' in {path} ({len(rec[0]['data'])} bytes)")
            return decompress_ramdisk(rec[0]["data"])
        print(f"No typed RECOVERY fragment in {path}; using fragment [0] ({len(parsed['entries'][0]['data'])} bytes)")
        return decompress_ramdisk(parsed["entries"][0]["data"])
    print(f"Using standalone ramdisk {path} ({len(blob)} bytes)")
    return decompress_ramdisk(blob)


def read_cpio_entries(raw: bytes):
    """Parse newc CPIO entries as list of (header_bytes, name_bytes, mode, content_bytes)."""
    pos, n = 0, len(raw)
    items = []
    while pos + 110 <= n:
        if raw[pos : pos + 6] not in (b"070701", b"070702"):
            break
        hdr = raw[pos : pos + 110]
        mode = int(hdr[14:22].decode("ascii"), 16)
        filesize = int(hdr[54:62].decode("ascii"), 16)
        namesize = int(hdr[94:102].decode("ascii"), 16)
        pos += 110
        name = raw[pos : pos + namesize].rstrip(b"\x00")
        pos = align(pos + namesize, 4)
        content = raw[pos : pos + filesize]
        pos = align(pos + filesize, 4)
        if name == b"TRAILER!!!":
            while pos + 6 <= n and raw[pos : pos + 1] == b"\x00":
                pos = align(pos + 4, 4)
            if pos + 6 <= n and raw[pos : pos + 6] in (b"070701", b"070702"):
                continue
            break
        items.append((hdr, name, mode, content))
    return items


def build_cpio_newc(items) -> bytes:
    out = bytearray()
    for hdr, name, mode, content in items:
        nb = name + b"\x00"
        h = bytearray(hdr)
        h[54:62] = f"{len(content):08x}".encode("ascii")
        h[94:102] = f"{len(nb):08x}".encode("ascii")
        out.extend(h)
        out.extend(nb)
        out.extend(b"\x00" * ((4 - len(out) % 4) % 4))
        out.extend(content)
        out.extend(b"\x00" * ((4 - len(out) % 4) % 4))
    trailer_name = b"TRAILER!!!\x00"
    trailer_hdr = (
        f"070701"
        f"{0:08x}{0:08x}{0:08x}{0:08x}{1:08x}{0:08x}{0:08x}"
        f"{0:08x}{0:08x}{0:08x}{0:08x}{len(trailer_name):08x}{0:08x}"
    ).encode("ascii")
    out.extend(trailer_hdr)
    out.extend(trailer_name)
    out.extend(b"\x00" * ((4 - len(out) % 4) % 4))
    return bytes(out)


def ensure_exec_modes(twrp_raw: bytes, exec_paths) -> bytes:
    twrp_items = read_cpio_entries(twrp_raw)
    want = set(exec_paths)
    changed = []
    updated = []
    for hdr, name, mode, content in twrp_items:
        if name in want and (mode & 0o777) != 0o755:
            new_mode = (mode & ~0o777) | 0o755
            h = bytearray(hdr)
            h[14:22] = f"{new_mode:08x}".encode("ascii")
            hdr = bytes(h)
            mode = new_mode
            changed.append(name.decode("utf-8", "replace"))
        updated.append((hdr, name, mode, content))
    if changed:
        print(f"Enforced mode 0755 on: {', '.join(changed)}")
        return build_cpio_newc(updated)
    return twrp_raw


def graft_missing_stock_files(twrp_raw: bytes, stock_raw: bytes, want_paths, want_prefixes=()) -> bytes:
    twrp_items = read_cpio_entries(twrp_raw)
    have = {name for _, name, _, _ in twrp_items}
    want_set = set(want_paths)
    added = []
    for hdr, name, mode, content in read_cpio_entries(stock_raw):
        if name in have:
            continue
        if name in want_set or any(name.startswith(p) for p in want_prefixes):
            twrp_items.append((hdr, name, mode, content))
            have.add(name)
            added.append(name.decode("utf-8", "replace"))
    if added:
        print(f"Grafted {len(added)} stock items into TWRP ramdisk (sample: {', '.join(added[:8])}{'...' if len(added) > 8 else ''})")
        return build_cpio_newc(twrp_items)
    return twrp_raw


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stock-vendor-boot", required=True, help="Stock vendor_boot.img (v4)")
    ap.add_argument("--twrp-input", required=True, help="Built TWRP ramdisk-recovery.img or vendor_boot.img")
    ap.add_argument("--output", required=True, help="Output vendor_boot-twrp.img path")
    ap.add_argument("--pad", action="store_true", help="Pad output to full 64 MB partition size")
    ap.add_argument("--graft-plpath", action="store_true", default=True, help="Copy stock helpers & Trustonic assets if missing")
    args = ap.parse_args()

    with open(args.stock_vendor_boot, "rb") as f:
        stock_bytes = f.read()

    vb = parse_vendor_boot_v4(stock_bytes)
    ps = vb["page_size"]
    entries = vb["entries"]

    rec_idx = next((i for i, e in enumerate(entries) if e["type"] == RAMDISK_TYPE_RECOVERY), None)
    if rec_idx is None:
        sys.exit("ERROR: Stock vendor_boot.img has no RECOVERY fragment to replace")

    twrp_raw = extract_twrp_ramdisk(args.twrp_input)
    if args.graft_plpath:
        stock_rec_raw = decompress_ramdisk(entries[rec_idx]["data"])
        twrp_raw = graft_missing_stock_files(
            twrp_raw,
            stock_rec_raw,
            [
                b"system/bin/mtk_plpath_utils",
                b"vendor/bin/mcDriverDaemon",
                b"vendor/bin/vndservice",
                b"vendor/bin/vndservicemanager",
                b"vendor/app",
                b"vendor/app/mcRegistry",
                b"vendor/etc/vintf",
                b"vendor/etc/vintf/manifest",
                b"vendor/etc/vintf/manifest/android.hardware.gatekeeper-service.trustonic.xml",
                b"vendor/etc/vintf/manifest/android.hardware.security.keymint-service.trustonic_norkp.xml",
                b"vendor/etc/vintf/manifest/android.hardware.security.secureclock-service.trustonic.xml",
                b"vendor/etc/vintf/manifest/android.hardware.security.sharedsecret-service.trustonic.xml",
            ],
            want_prefixes=(b"vendor/app/mcRegistry/",),
        )
    twrp_raw = ensure_exec_modes(
        twrp_raw,
        [
            b"vendor/bin/mcDriverDaemon",
            b"vendor/bin/hw/android.hardware.gatekeeper-service.trustonic",
            b"vendor/bin/hw/android.hardware.security.keymint@3.0-service.trustonic_norkp",
            b"vendor/odm/bin/hw/android.hardware.vibrator-service.mediatek",
        ],
    )

    twrp_lz4 = compress_lz4_legacy(twrp_raw)
    print(f"Compressed TWRP recovery ramdisk: {len(twrp_raw)} -> {len(twrp_lz4)} bytes (LZ4 legacy)")

    entries[rec_idx]["data"] = twrp_lz4

    # Rebuild vendor_ramdisk blob & table entries
    ramdisk_out = bytearray()
    table_out = bytearray()
    for i, e in enumerate(entries):
        off = len(ramdisk_out)
        sz = len(e["data"])
        ramdisk_out.extend(e["data"])
        ent = bytearray(e["raw_entry"])
        struct.pack_into("<II", ent, 0, sz, off)
        table_out.extend(ent)
        print(f"  Fragment [{i}] type={e['type']} name={e['name']!r}: offset={off} size={sz}")

    # Update header fields
    hdr = bytearray(vb["header"])
    struct.pack_into("<I", hdr, 24, len(ramdisk_out))  # vendor_ramdisk_size
    struct.pack_into("<I", hdr, 2112, len(table_out))  # vendor_ramdisk_table_size

    out = bytearray()
    out.extend(pad(bytes(hdr), ps))
    out.extend(pad(bytes(ramdisk_out), ps))
    out.extend(pad(vb["dtb"], ps))
    out.extend(pad(bytes(table_out), ps))
    out.extend(pad(vb["bootconfig"], ps))

    if len(out) > PARTITION_SIZE:
        sys.exit(f"ERROR: Repacked vendor_boot ({len(out)} bytes) exceeds partition limit ({PARTITION_SIZE} bytes)!")

    if args.pad:
        out.extend(b"\x00" * (PARTITION_SIZE - len(out)))

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "wb") as f:
        f.write(out)

    print(
        f"SUCCESS: Wrote {args.output} ({len(out)} bytes / {PARTITION_SIZE} max, "
        f"{(PARTITION_SIZE - len(out)) / (1024*1024):.2f} MB headroom)"
    )


if __name__ == "__main__":
    main()
