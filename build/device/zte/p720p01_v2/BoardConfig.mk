# P720P01 offline engineering board: preserve upstream mainline ABI and policy.
include build/make/target/board/mainline_arm64/BoardConfig.mk
# Original W203DS fstab only accepts EROFS for these two partitions.
BOARD_PRODUCTIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_SYSTEM_EXTIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_EROFS_USE_LEGACY_COMPRESSION := true
BOARD_EROFS_COMPRESSOR := lz4hc,9
BOARD_EROFS_PCLUSTER_SIZE := 4096
# No bootloader, kernel, or vendor image generation; no AVB bypass.

# Restore the exact W203DS optional HAL declarations verified in V31/V32.
DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE := device/zte/p720p01/compatibility_matrix.xml
DEVICE_PRODUCT_COMPATIBILITY_MATRIX_FILE := device/zte/p720p01_v2/product_compatibility_matrix.xml
