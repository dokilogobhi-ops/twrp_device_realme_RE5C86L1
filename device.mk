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
    $(LOCAL_PATH)/recovery/root/system/etc/ueventd.rc:$(TARGET_COPY_OUT_RECOVERY)/root/system/etc/ueventd.rc
