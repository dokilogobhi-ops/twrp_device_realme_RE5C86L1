# TWRP Device Tree for Realme P1 5G (`RE5C86L1` / `RMX3870`)

Experimental TWRP device tree generated from a live dump of **`RMX3870_15.0.0.940(EX01)`** (Android 15, realme UI 6.0).

## Verified Hardware / Layout
- **Codename:** `RE5C86L1` (`RMX3870` / `RMX3870IN`, board `RM6877`, HW `23709`)
- **Platform / SoC:** MediaTek Dimensity 7050 (`mt6877`)
- **Kernel:** `6.6.82-android15-8-o-g125f9846e4d8-4k` (GKI 2.0, `boot.img` v4, 40 MB)
- **Recovery Location:** `vendor_boot` v4 (64 MB, **NO dedicated `recovery` partition**)
  - Fragment `[0]` (`PLATFORM`, unnamed, LZ4-legacy): all 212 stock `.ko` modules + `first_stage_ramdisk/fstab.mt6877`
  - Fragment `[1]` (`RECOVERY`, name=`recovery`, LZ4-legacy): replaced with TWRP by `tools/repack_vendor_boot.py`
- **Display:** `oplus23687_samsung_ams667fk02_s6e8fc3_fhdp_dsi_vdo` (1080×2400 @ 480 dpi)
- **Touchscreen:** `focaltech,ft3658u_spi` (`oplus_bsp_tp_ft3658u_spi`)
- **Dynamic Partitions (`super`):** `system`, `system_ext`, `system_dlkm`, `vendor`, `vendor_dlkm`, `product`, `odm`, `odm_dlkm`, plus `my_*` (EROFS primary / ext4 fallback)
- **Encryption / TEE:** `f2fs` + FBE v2 (`aes-256-xts:aes-256-cts:v2+inlinecrypt_optimized`), Trustonic (`mcDrvModule.ko`)

## Cloud Build (No PC Needed!)
1. Create a **new GitHub repository** and push this tree to it.
2. Create a **Draft/Pre-release** (tag e.g. `stock-940`) and upload your dumped **`boot.img`** (40 MB) and **`vendor_boot.img`** (64 MB) as Release assets. *(Keep the repo private if you prefer, or use direct URLs.)*
3. Go to **Actions → Build TWRP (RE5C86L1) → Run workflow**:
   - `manifest_branch`: `twrp-12.1` (recommended for first bring-up)
   - `stock_boot_url`: copy download link of `boot.img` from your Release
   - `stock_vendor_boot_url`: copy download link of `vendor_boot.img` from your Release
   - `release_tag`: e.g. `v0.1-test`
4. Download **`vendor_boot-twrp.img`** and `SHA256SUMS` from the release or Actions artifacts.

## Safety First (Especially Without a PC!)
- Keep your **stock `vendor_boot.img`, `boot.img`, `init_boot.img`, and `vbmeta.img`** backed up off the phone (cloud storage or another phone).
- Have a **second Android phone with Bugjaeger + USB-C OTG cable** handy so you can run `fastboot flash vendor_boot_a vendor_boot.img` if a test build fails to boot.
- Verify checksum before flashing: `sha256sum -c SHA256SUMS`.
- **Root safety:** Flashing `vendor_boot` does NOT overwrite `init_boot` or `boot`, so your **KernelSU** root stays intact.

## Status / Roadmap
- **v0.1 (this tree):** Brings up UI, display (`ams667fk02_s6e8fc3`), touch (`ft3658u_spi`), ADB, sideload, fastbootd, backup/restore, wipe, and A/B slot switching.
- **v0.2 (planned after v0.1 boots):** Add Trustonic KeyMint/Gatekeeper HAL blobs & libs from `/vendor` for `/data` FBE decryption.
