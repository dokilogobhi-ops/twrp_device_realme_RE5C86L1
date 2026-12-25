#
# Copyright (C) 2026 The Team Win Recovery Project
#
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from common AOSP / TWRP configurations
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)

# Inherit device-specific configuration
$(call inherit-product, device/realme/RE5C86L1/device.mk)

# Inherit some common TWRP stuff
$(call inherit-product, vendor/twrp/config/common.mk)

# Product identifiers (verified from odm/vendor/bootimage props, ignoring userspace spoof)
PRODUCT_DEVICE := RE5C86L1
PRODUCT_NAME := twrp_RE5C86L1
PRODUCT_BRAND := realme
PRODUCT_MODEL := RMX3870
PRODUCT_MANUFACTURER := realme

PRODUCT_GMS_CLIENTID_BASE := android-realme

PRODUCT_BUILD_PROP_OVERRIDES += \
    PRIVATE_BUILD_DESC="vnd_k6877v1_64-user 15 AP3A.240617.008 1762018389218 release-keys"

BUILD_FINGERPRINT := oplus/ossi/ossi:15/AP3A.240617.008/1762018389218:user/release-keys
