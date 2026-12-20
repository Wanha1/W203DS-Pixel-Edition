# Engineering system-only product; stock kernel/vendor/odm/product/system_ext retained.
# Inherit official AOSP system-only target, not the emulator full-image target.
$(call inherit-product, $(SRC_TARGET_DIR)/product/generic_system_arm64.mk)
$(call inherit-product, device/zte/p720p01/keyboard-copy-files.mk)
# Explicitly declare the four product-owned System input artifacts.
# Keep generic_system artifact enforcement enabled; no wildcard exceptions.
PRODUCT_ARTIFACT_PATH_REQUIREMENT_ALLOWED_LIST += \
    system/usr/idc/Vendor_19d2_Product_1987.idc \
    system/usr/idc/Vendor_19d2_Product_2023.idc \
    system/usr/keychars/Vendor_19d2_Product_1987.kcm \
    system/usr/keylayout/Vendor_19d2_Product_1987.kl

PRODUCT_NAME := p720p01_a13
PRODUCT_DEVICE := mainline_arm64
PRODUCT_BRAND := Android
PRODUCT_MODEL := W203DS Engineering Android 13
PRODUCT_SHIPPING_API_LEVEL := 33
PRODUCT_CHARACTERISTICS := tablet
PRODUCT_BUILD_BOOT_IMAGE := false
PRODUCT_BUILD_VENDOR_BOOT_IMAGE := false
PRODUCT_BUILD_RECOVERY_IMAGE := false
PRODUCT_BUILD_SUPER_PARTITION := false
PRODUCT_BUILD_SUPER_EMPTY_IMAGE := false
# No OEM platform key reuse, insecure debug overrides or AVB bypasses.
# Output is strictly an offline engineering system.img pending compatibility/recovery gates.
