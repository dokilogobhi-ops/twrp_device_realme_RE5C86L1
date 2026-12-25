#!/usr/bin/env python3
"""Extract prebuilt kernel and DTB from stock RMX3870 boot.img & vendor_boot.img (header v4)."""
import argparse
import os
import struct
import sys


def align(x: int, p: int) -> int:
    return (x + p - 1) // p * p


def extract_kernel(boot_img: str, out_kernel: str) -> None:
    with open(boot_img, "rb") as f:
        hdr = f.read(4096)
    if hdr[:8] != b"ANDROID!":
        sys.exit(f"ERROR: {boot_img} is not a valid ANDROID! boot image (magic={hdr[:8]!r})")
    kernel_size, ramdisk_size, os_ver, header_size = struct.unpack("<IIII", hdr[8:24])
    header_version = struct.unpack("<I", hdr[40:44])[0]
    if header_version < 3:
        sys.exit(f"ERROR: Expected boot header v3/v4, got v{header_version}")
    if kernel_size == 0:
        sys.exit(f"ERROR: {boot_img} has kernel_size=0 (did you pass init_boot.img instead of boot.img?)")
    page_size = 4096
    off = align(header_size, page_size)
    with open(boot_img, "rb") as f:
        f.seek(off)
        kernel = f.read(kernel_size)
    if len(kernel) != kernel_size:
        sys.exit(f"ERROR: Short read extracting kernel ({len(kernel)} != {kernel_size})")
    os.makedirs(os.path.dirname(out_kernel), exist_ok=True)
    with open(out_kernel, "wb") as f:
        f.write(kernel)
    print(f"Extracted kernel: {out_kernel} ({kernel_size} bytes, boot header v{header_version})")


def extract_dtb(vendor_boot_img: str, out_dtb: str) -> None:
    with open(vendor_boot_img, "rb") as f:
        hdr = f.read(4096)
    if hdr[:8] != b"VNDRBOOT":
        sys.exit(f"ERROR: {vendor_boot_img} is not a valid VNDRBOOT image (magic={hdr[:8]!r})")
    hver, ps, kaddr, raddr, vrsz = struct.unpack("<IIIII", hdr[8:28])
    hsz, dtbsz = struct.unpack("<II", hdr[2096:2104])
    if dtbsz == 0:
        sys.exit(f"ERROR: {vendor_boot_img} has dtb_size=0")
    off_ram = align(hsz, ps)
    off_dtb = off_ram + align(vrsz, ps)
    with open(vendor_boot_img, "rb") as f:
        f.seek(off_dtb)
        dtb = f.read(dtbsz)
    if len(dtb) != dtbsz:
        sys.exit(f"ERROR: Short read extracting DTB ({len(dtb)} != {dtbsz})")
    os.makedirs(os.path.dirname(out_dtb), exist_ok=True)
    with open(out_dtb, "wb") as f:
        f.write(dtb)
    print(f"Extracted DTB: {out_dtb} ({dtbsz} bytes, vendor_boot v{hver}, page_size={ps})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", required=True, help="Path to stock boot.img")
    ap.add_argument("--vendor-boot", required=True, help="Path to stock vendor_boot.img")
    ap.add_argument("--out-dir", required=True, help="Output directory (e.g. prebuilt)")
    args = ap.parse_args()

    extract_kernel(args.boot, os.path.join(args.out_dir, "kernel"))
    extract_dtb(args.vendor_boot, os.path.join(args.out_dir, "dtb", "mt6877.dtb"))


if __name__ == "__main__":
    main()
