# Offline coherent framework experiment. No device-side installation authority.
$(call inherit-product, $(SRC_TARGET_DIR)/product/generic_system_arm64.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/handheld_system_ext.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/telephony_system_ext.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/handheld_product.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/telephony_product.mk)
$(call inherit-product, device/zte/p720p01/keyboard-copy-files.mk)
PRODUCT_ARTIFACT_PATH_REQUIREMENT_ALLOWED_LIST += \
    system/usr/idc/Vendor_19d2_Product_1987.idc \
    system/usr/idc/Vendor_19d2_Product_2023.idc \
    system/usr/keychars/Vendor_19d2_Product_1987.kcm \
    system/usr/keylayout/Vendor_19d2_Product_1987.kl
PRODUCT_NAME := p720p01_a13_v2
PRODUCT_DEVICE := p720p01_v2
PRODUCT_BRAND := Android
PRODUCT_MODEL := W203DS Pixel Edition
PRODUCT_SHIPPING_API_LEVEL := 33
PRODUCT_CHARACTERISTICS := tablet
PRODUCT_BUILD_SYSTEM_IMAGE := true
PRODUCT_BUILD_SYSTEM_EXT_IMAGE := true
PRODUCT_BUILD_PRODUCT_IMAGE := true
PRODUCT_BUILD_BOOT_IMAGE := false
PRODUCT_BUILD_VENDOR_BOOT_IMAGE := false
PRODUCT_BUILD_RECOVERY_IMAGE := false
PRODUCT_BUILD_VENDOR_IMAGE := false
PRODUCT_BUILD_ODM_IMAGE := false
PRODUCT_BUILD_VENDOR_DLKM_IMAGE := false
PRODUCT_BUILD_ODM_DLKM_IMAGE := false
PRODUCT_BUILD_SUPER_PARTITION := false
PRODUCT_BUILD_SUPER_EMPTY_IMAGE := false
PRODUCT_BUILD_USERDATA_IMAGE := false
PRODUCT_BUILD_RAMDISK_IMAGE := false
# No emulator vendor inheritance, security-check bypass, or OEM signing-key reuse.

# W203DS V2.3: reviewed charger-mode only AIDL UI trigger.
PRODUCT_COPY_FILES += device/zte/p720p01_v2/w203ds-charger.rc:system/etc/init/w203ds-charger.rc
PRODUCT_ARTIFACT_PATH_REQUIREMENT_ALLOWED_LIST += system/etc/init/w203ds-charger.rc

# W203DS V2.5: DSU-only real Boot HAL startup timing candidate.
PRODUCT_COPY_FILES += device/zte/p720p01_v2/w203ds-dsu-boot-hal.rc:system/etc/init/w203ds-dsu-boot-hal.rc
PRODUCT_ARTIFACT_PATH_REQUIREMENT_ALLOWED_LIST += system/etc/init/w203ds-dsu-boot-hal.rc

# V31 input-only diagnostic candidate; no partition layout or kernel change.
PRODUCT_COPY_FILES += device/zte/p720p01_v2/himax-touchscreen.idc:system/usr/idc/himax-touchscreen.idc
PRODUCT_ARTIFACT_PATH_REQUIREMENT_ALLOWED_LIST += system/usr/idc/himax-touchscreen.idc

# V32 Pixel Edition first-boot defaults (locale and identity only).
PRODUCT_LOCALES := zh_CN $(filter-out zh_CN,$(PRODUCT_LOCALES))

# V33 original boot animation; product partition only.
PRODUCT_COPY_FILES += device/zte/p720p01_v2/bootanimation.zip:product/media/bootanimation.zip

# W203DS Pixel Edition: original default wallpaper for blank hardware color.
PRODUCT_COPY_FILES += device/zte/p720p01_v2/default_wallpaper.png:product/wallpaper/image/default_wallpaper_

# V4 development DSU only: default USB ADB, retain user-build RSA authentication.
PRODUCT_SYSTEM_PROPERTIES += persist.sys.usb.config=adb
# Product defaults load after the inherited OEM vendor defaults.
# Keep normal USB debugging authorization and persistent user choices.
PRODUCT_PRODUCT_PROPERTIES += persist.sys.usb.config=adb

# V4 development lab: satisfy actual optional WindowManager library declarations.
# Do not turn on experimental extension feature flags.
PRODUCT_PACKAGES += androidx.window.extensions androidx.window.sidecar

# W203DS Pixel Edition: native Material You wallpaper and customization UI.
PRODUCT_PACKAGES += ThemePicker ThemesStub

# Pixel-style date/weather widget: normal preinstalled app, permissions opt-in.
PRODUCT_PACKAGES += W203DSGlanceLab

# Receive-only clipboard; pairing and enablement remain user-controlled.
PRODUCT_PACKAGES += W203DSClipboardLab

# Pixel tablet default navigation: AOSP mutable overlay configuration.
# Preserve static overlays and retain the user-selectable three-button mode.
PRODUCT_COPY_FILES += device/zte/p720p01_v2/overlay-config/config.xml:product/overlay/config/config.xml

# W203DS Hub mode: standard charging screensaver default, no dock emulation.
PRODUCT_PACKAGE_OVERLAYS += device/zte/p720p01_v2/overlay

# W203DS Pixel Edition RC2: Open-source geometric Pixel typography (Plus Jakarta Sans OFL).
PRODUCT_COPY_FILES += \
    device/zte/p720p01_v2/pixel-fonts/PlusJakartaSans-Variable.ttf:product/fonts/PlusJakartaSans-Variable.ttf \
    device/zte/p720p01_v2/pixel-fonts/PlusJakartaSans-Italic-Variable.ttf:product/fonts/PlusJakartaSans-Italic-Variable.ttf \
    device/zte/p720p01_v2/pixel-fonts/fonts_customization.xml:product/etc/fonts_customization.xml

# W203DS Pixel Edition RC2: Curated Pixel Tablet + KDE wallpapers & PixelOS 1275 Material You themed icons.
PRODUCT_PACKAGES += W203DSPixelWallpapers W203DSThemedIconsOverlay

# W203DS Pixel Edition RC2.1: Modern Material You CameraX (LineageOS Aperture), UI/Camera Sounds, NetworkStack Captive Portal, & Expanded PixelOS Themes.
$(call inherit-product-if-exists, frameworks/base/data/sounds/AudioPackage14.mk)

PRODUCT_PACKAGES += \
    Aperture \
    FontNotoSerifSourceOverlay \
    W203DSNetworkStackOverlay \
    IconPackCircularAndroidOverlay \
    IconPackCircularLauncherOverlay \
    IconPackCircularSettingsOverlay \
    IconPackCircularSystemUIOverlay \
    IconPackCircularThemePickerOverlay \
    IconPackFilledAndroidOverlay \
    IconPackFilledLauncherOverlay \
    IconPackFilledSettingsOverlay \
    IconPackFilledSystemUIOverlay \
    IconPackFilledThemePickerOverlay \
    IconPackKaiAndroidOverlay \
    IconPackKaiLauncherOverlay \
    IconPackKaiSettingsOverlay \
    IconPackKaiSystemUIOverlay \
    IconPackKaiThemePickerOverlay \
    IconPackRoundedAndroidOverlay \
    IconPackRoundedLauncherOverlay \
    IconPackRoundedSettingsOverlay \
    IconPackRoundedSystemUIOverlay \
    IconPackRoundedThemePickerOverlay \
    IconPackSamAndroidOverlay \
    IconPackSamLauncherOverlay \
    IconPackSamSettingsOverlay \
    IconPackSamSystemUIOverlay \
    IconPackSamThemePickerOverlay \
    IconPackVictorAndroidOverlay \
    IconPackVictorLauncherOverlay \
    IconPackVictorSettingsOverlay \
    IconPackVictorSystemUIOverlay \
    IconPackVictorThemePickerOverlay \
    W203DSIconShapeRoundedRectOverlay \
    W203DSIconShapeSquircleOverlay \
    W203DSIconShapePebbleOverlay \
    W203DSIconShapeTeardropOverlay \
    W203DSIconShapeVesselOverlay
