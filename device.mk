#
# Copyright (C) 2026 The Team Win Recovery Project
#
# SPDX-License-Identifier: Apache-2.0
#

LOCAL_PATH := device/realme/RE5C86L1

# Dynamic Partitions & Virtual A/B
PRODUCT_USE_DYNAMIC_PARTITIONS := true
ENABLE_VIRTUAL_AB := true
PRODUCT_BUILD_VENDOR_BOOT_IMAGE := true
$(call inherit-product-if-exists, $(SRC_TARGET_DIR)/product/virtual_ab_ota/launch_with_vendor_ramdisk.mk)

# Shipping / board API level: device reports ro.board.api_level=30, ro.product.first_api_level=34.
# twrp-12.1 has BOARD_SYSTEMSDK_VERSIONS=32, so PRODUCT_SHIPPING_API_LEVEL must be <= 32.
PRODUCT_SHIPPING_API_LEVEL := 30

# A/B Boot Control HAL & update_engine
PRODUCT_PACKAGES += \
    android.hardware.boot@1.2-impl \
    android.hardware.boot@1.2-impl.recovery \
    android.hardware.boot@1.2-service \
    update_engine \
    update_engine_sideload \
    update_verifier

# Fastbootd & health
PRODUCT_PACKAGES += \
    fastbootd \
    android.hardware.fastboot@1.0-impl-mock \
    android.hardware.health@2.1-impl \
    android.hardware.health@2.1-service

# Dynamic partition tools & fs utilities
PRODUCT_PACKAGES += \
    e2fsck \
    make_f2fs \
    fsck.f2fs \
    sload_f2fs \
    lpadd \
    lpdump \
    lpflash \
    lpmake \
    lpunpack

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += \
    $(LOCAL_PATH)

# Copy recovery ramdisk files
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/recovery/root/init.recovery.mt6877.rc:$(TARGET_COPY_OUT_RECOVERY)/root/init.recovery.mt6877.rc \
    $(LOCAL_PATH)/recovery/root/init.recovery.usb.rc:$(TARGET_COPY_OUT_RECOVERY)/root/init.recovery.usb.rc \
    $(LOCAL_PATH)/recovery/root/system/etc/recovery.fstab:$(TARGET_COPY_OUT_RECOVERY)/root/system/etc/recovery.fstab \
    $(LOCAL_PATH)/recovery/root/system/etc/twrp.flags:$(TARGET_COPY_OUT_RECOVERY)/root/system/etc/twrp.flags \
    $(LOCAL_PATH)/recovery/root/vendor/etc/ueventd.rc:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/etc/ueventd.rc

# v0.4: Stock MTK AIDL Vibrator HAL + Trustonic KeyMint 3.0 / Gatekeeper V1 AIDL HALs
# (mcDriverDaemon, vndservicemanager, vendor/app/mcRegistry/*, and Trustonic VINTF XMLs
# are grafted directly from stock vendor_boot.img fragment [1] by repack_vendor_boot.py.)
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/recovery/root/vendor/odm/bin/hw/android.hardware.vibrator-service.mediatek:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/odm/bin/hw/android.hardware.vibrator-service.mediatek \
    $(LOCAL_PATH)/recovery/root/vendor/odm/etc/vintf/manifest/vibrator-mtk-default.xml:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/odm/etc/vintf/manifest/vibrator-mtk-default.xml \
    $(LOCAL_PATH)/recovery/root/vendor/odm/lib64/android.hardware.vibrator-V2-ndk.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/odm/lib64/android.hardware.vibrator-V2-ndk.so \
    $(LOCAL_PATH)/recovery/root/vendor/bin/hw/android.hardware.gatekeeper-service.trustonic:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/bin/hw/android.hardware.gatekeeper-service.trustonic \
    $(LOCAL_PATH)/recovery/root/vendor/bin/hw/android.hardware.security.keymint@3.0-service.trustonic_norkp:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/bin/hw/android.hardware.security.keymint@3.0-service.trustonic_norkp \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/android.hardware.gatekeeper-V1-ndk.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/android.hardware.gatekeeper-V1-ndk.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/android.hardware.security.keymint-V3-ndk.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/android.hardware.security.keymint-V3-ndk.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/android.hardware.security.rkp-V3-ndk.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/android.hardware.security.rkp-V3-ndk.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/android.hardware.security.secureclock-V1-ndk.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/android.hardware.security.secureclock-V1-ndk.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/android.hardware.security.sharedsecret-V1-ndk.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/android.hardware.security.sharedsecret-V1-ndk.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/android.system.suspend-V1-ndk.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/android.system.suspend-V1-ndk.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libMcClient.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libMcClient.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libbase.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libbase.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libc++.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libc++.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libcrypto.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libcrypto.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libcutils.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libcutils.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libhardware.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libhardware.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libhardware_legacy.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libhardware_legacy.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libhidlbase.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libhidlbase.so \
    $(LOCAL_PATH)/recovery/root/vendor/lib64/libutils.so:$(TARGET_COPY_OUT_RECOVERY)/root/vendor/lib64/libutils.so
