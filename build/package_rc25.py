#!/usr/bin/env python3
"""
W203DS Pixel Edition Android 13 RC2 鈥?Deterministic Packager & Offline Gate Verifier.

Architecture (Option 3 鈥?Cleanest Minimal-Change Permanent Install):
- UNCHANGED 100% FACTORY STOCK partitions (never modified):
    vbmeta_a (stock ZTE root key + DHTB), boot_a (clean stock non-Magisk),
    vendor_boot_a, dtbo_a, vendor_a, odm_a, vendor_dlkm_a,
    vbmeta_vendor_a, vbmeta_odm_a, vbmeta_system_ext_a
- CHANGED partitions ONLY (3 logical + 2 child vbmetas):
    system_a (ext4 + AVB hashtree), system_ext_a (erofs + AVB hashtree),
    product_a (erofs + AVB hashtree),
    vbmeta_system_a (flags=0, RSA-4096), vbmeta_product_a (flags=0, RSA-4096)
"""
import gzip
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import zipfile

WROOT = pathlib.Path(os.environ["W203DS_BUILD_ROOT"]).expanduser().resolve()
AOSP = pathlib.Path(os.environ.get("W203DS_AOSP", str(WROOT / "aosp13"))).expanduser().resolve()
OUT_PROD = AOSP / "out-p720p01-v29-user-policy/target/product/p720p01_v2"
HBIN = AOSP / "out-p720p01-v29-user-policy/host/linux-x86/bin"
STOCK_BACKUP = pathlib.Path(os.environ.get("W203DS_STOCK_BACKUP", str(WROOT / "stock"))).expanduser().resolve()
STOCK_EXTRACTED = pathlib.Path(os.environ.get("W203DS_STOCK_EXTRACTED", str(WROOT / "stock-extracted"))).expanduser().resolve()
STOCK_HW_UNPACKED = pathlib.Path(os.environ.get("W203DS_STOCK_HW_UNPACKED", str(WROOT / "stock-hw-unpacked"))).expanduser().resolve()
GMS_DIR = pathlib.Path(os.environ.get("W203DS_GMS_DIR", str(WROOT / "upstream/pixel-gms-a13"))).expanduser().resolve()
LTR_APK = pathlib.Path(os.environ.get("W203DS_LTR_APK", str(WROOT / "inputs/LauncherThemeRouting.apk"))).expanduser().resolve()

KEY_DIR = WROOT / "keys"
AVB_KEY = pathlib.Path(os.environ.get("W203DS_AVB_KEY", str(KEY_DIR / "w203ds_rc2_avb_rsa4096.pem"))).expanduser().resolve()

WORK = WROOT / "work-rc25-public"
RELEASE = WROOT / "release-rc25-local"

SUPER_SIZE = 6677331968
GROUP_MAX = 6673137664

def run(cmd, cwd=None, check=True, timeout=300):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        print("STDOUT:", r.stdout[-1500:])
        print("STDERR:", r.stderr[-1500:])
        raise RuntimeError(f"Command failed (rc={r.returncode}): {cmd[0]}")
    return r

def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def ensure_avb_key():
    if not AVB_KEY.is_file():
        raise RuntimeError('Provide your own compatible AVB key explicitly; never publish it.')
    print(f"[KEY] Using RSA-4096 AVB key: {AVB_KEY}")

def copy_tree_clean(src: pathlib.Path, dst: pathlib.Path):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True)

def safe_output(root, rel):
    out = (root / rel).resolve()
    if not out.is_relative_to(root.resolve()):
        raise ValueError(f'Archive path escapes staging root: {rel}')
    return out

def stage_mindthegapps(sys_ext_stage: pathlib.Path, prod_stage: pathlib.Path):
    mtg = GMS_DIR / "MindTheGapps-13.0.0-arm64-20231025_200931.zip"
    with zipfile.ZipFile(mtg) as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            # Use standard Velvet.apk (already runtime-proven in W203DS A13 DSU); skip VelvetTitan
            if "VelvetTitan" in name:
                continue
            if name.startswith("system/system_ext/"):
                rel = name[len("system/system_ext/"):]
                out = safe_output(sys_ext_stage, rel)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(zf.read(name))
            elif name.startswith("system/product/"):
                rel = name[len("system/product/"):]
                out = safe_output(prod_stage, rel)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(zf.read(name))
    # Per MindTheGapps update-binary: remove Provision when SetupWizard is present
    prov = sys_ext_stage / "priv-app/Provision"
    if (sys_ext_stage / "priv-app/SetupWizard/SetupWizard.apk").exists() and prov.exists():
        shutil.rmtree(prov)
        print("[MTG] Removed system_ext/priv-app/Provision (replaced by SetupWizard)")
    sm = sys_ext_stage / "priv-app/StorageManager"
    if sm.exists():
        shutil.rmtree(sm)
        print("[MTG] Removed system_ext/priv-app/StorageManager (replaced by StorageManagerGoogle)")
    # Copy LauncherThemeRouting.apk
    if LTR_APK.exists():
        dst_ltr = prod_stage / "overlay/LauncherThemeRouting.apk"
        dst_ltr.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(LTR_APK, dst_ltr)
    print("[MTG] Staged MindTheGapps into system_ext and product")

def decode_nik_path(entry: str) -> str:
    # NikGapps uses ___ as path separator inside AppSet inner zips
    parts = entry.split("/")
    out_parts = []
    for p in parts:
        out_parts.extend([seg for seg in p.split("___") if seg])
    return "/".join(out_parts)

def stage_nikgapps_pixel_apps(prod_stage: pathlib.Path):
    # Selected verified NikGapps-Addon-13 packages to deliver a tablet-oriented Google app configuration
    selected = [
        ("NikGapps-Addon-13-GBoard-20260204-signed.zip", ["GBoard.zip"]),
        ("NikGapps-Addon-13-GoogleChrome-20260204-signed.zip", ["GoogleChrome.zip", "WebViewGoogle.zip", "TrichromeLibrary.zip"]),
        ("NikGapps-Addon-13-GoogleClock-20260204-signed.zip", ["GoogleClock.zip"]),
        ("NikGapps-Addon-13-GoogleCalendar-20260204-signed.zip", ["GoogleCalendar.zip"]),
        ("NikGapps-Addon-13-GoogleContacts-20260204-signed.zip", ["GoogleContacts.zip"]),
        ("NikGapps-Addon-13-GoogleCalculator-20260204-signed.zip", ["GoogleCalculator.zip"]),
        # Full Google Files suite: FilesPrebuilt + DocumentsUIGoogle (replaces AOSP DocumentsUI) + StorageManagerGoogle (replaces AOSP StorageManager)
        ("NikGapps-Addon-13-GoogleFiles-20260204-signed.zip", ["GoogleFiles.zip", "DocumentsUIGoogle.zip", "StorageManager.zip"]),
        ("NikGapps-Addon-13-GoogleSounds-20260204-signed.zip", ["GoogleSounds.zip"]),
        ("NikGapps-Addon-13-DigitalWellbeing-20260204-signed.zip", ["DigitalWellbeing.zip"]),
        ("NikGapps-Addon-13-Gmail-20260204-signed.zip", ["Gmail.zip"]),
        ("NikGapps-Addon-13-Drive-20260204-signed.zip", ["Drive.zip"]),
    ]

    installed_count = 0
    for zname, allow_inners in selected:
        zp = GMS_DIR / zname
        with zipfile.ZipFile(zp) as outer:
            for inn_name in outer.namelist():
                if not inn_name.startswith("AppSet/") or not inn_name.endswith(".zip"):
                    continue
                if pathlib.Path(inn_name).name not in allow_inners:
                    continue
                with zipfile.ZipFile(io.BytesIO(outer.read(inn_name))) as inner:
                    for entry in inner.namelist():
                        if entry.endswith("/") or entry in ("installer.sh", "uninstaller.sh"):
                            continue
                        # Skip -Stub APKs when full .apk.gz is present (keep PixelDocumentsUIGoogleOverlay to style & hide DocumentsUIGoogle launcher icon)
                        if "-Stub/" in entry:
                            continue
                        rel = decode_nik_path(entry)
                        data = inner.read(entry)
                        if rel.endswith(".apk.gz"):
                            rel = rel[:-3]
                            data = gzip.decompress(data)
                        # Flatten overlay/<Name>/<Name>.apk if needed -> overlay/<Name>.apk or keep clean path
                        out = safe_output(prod_stage, rel)
                        out.parent.mkdir(parents=True, exist_ok=True)
                        out.write_bytes(data)
                        installed_count += 1

    # Remove obsolete ancient AOSP apps cleanly replaced by Google apps above
    obsolete = [
        "app/Browser2",
        "app/Calendar",
        "app/DeskClock",
          "app/Camera2",
          "app/Gallery2",
        "app/LatinIME",
        "app/Music",
        "app/QuickSearchBox",
        "app/webview",
        "priv-app/Contacts",
        "priv-app/Dialer",
        "priv-app/AndroidAutoStub",
    ]
    for rel in obsolete:
        p = prod_stage / rel
        if p.exists():
            shutil.rmtree(p)
            print(f"[NIK] Removed obsolete AOSP product/{rel}")

    # Update product/overlay/config/config.xml to include all NikGapps overlays as enabled static overlays
    oc = prod_stage / "overlay/config/config.xml"
    oc_txt = oc.read_text()
    extra_overlays = [
        "com.google.android.overlay.googlewebview",
        "com.nikgapps.overlay.googleclock",
        "com.nikgapps.overlay.contacts",
        "com.nikgapps.overlay.files",
        "com.google.android.documentsui.theme.pixel",
        "com.nikgapps.overlay.sounds",
        "com.nikgapps.overlay.wellbeing",
    ]
    lines = oc_txt.splitlines()
    insert_idx = next((i for i, l in enumerate(lines) if "org.w203ds.overlay.themedicons" in l), 4) + 1
    for pkg in extra_overlays:
        if pkg not in oc_txt:
            lines.insert(insert_idx, f'  <overlay package="{pkg}" enabled="true" mutable="false" />')
            insert_idx += 1
    oc.write_text("\n".join(lines) + "\n")
    print(f"[NIK] Staged {installed_count} Google Pixel app files & updated overlay config.xml")

def write_fs_config_and_contexts(stage_dir: pathlib.Path, mount_point: str, fs_cfg: pathlib.Path, fc_file: pathlib.Path):
    """Generate clean, deterministic fs_config and file_contexts matching AOSP EROFS packaging."""
    mp = mount_point.strip("/")
    fs_lines = [f"/ 0 0 0755 capabilities=0x0", f"{mp} 0 0 0755 capabilities=0x0"]
    fc_lines = ["/ u:object_r:system_file:s0", f"/{re.escape(mp)} u:object_r:system_file:s0"]

    for root_s, dirs, files in os.walk(stage_dir):
        dirs.sort()
        files.sort()
        root_p = pathlib.Path(root_s)
        rel_dir = root_p.relative_to(stage_dir)
        for d in dirs:
            dp = (rel_dir / d).as_posix().lstrip("./")
            full_dp = f"{mp}/{dp}"
            fs_lines.append(f"{full_dp} 0 0 0755 capabilities=0x0")
            fc_lines.append(f"{re.escape('/' + full_dp)} u:object_r:system_file:s0")
        for f in files:
            fp = (rel_dir / f).as_posix().lstrip("./")
            full_fp = f"{mp}/{fp}"
            full_p = root_p / f
            if full_p.is_symlink():
                mode = "0777"
            elif fp.startswith("bin/") or fp.startswith("xbin/"):
                mode = "0755"
            else:
                mode = "0644"
            fs_lines.append(f"{full_fp} 0 0 {mode} capabilities=0x0")
            if fp.endswith(".so") and ("lib/" in fp or "lib64/" in fp) and not fp.startswith(("app/", "priv-app/")):
                ctx = "u:object_r:system_lib_file:s0"
            else:
                ctx = "u:object_r:system_file:s0"
            fc_lines.append(f"{re.escape('/' + full_fp)} {ctx}")

    fs_cfg.write_text("\n".join(fs_lines) + "\n")
    fc_file.write_text("\n".join(fc_lines) + "\n")

def build_erofs_image(stage_dir: pathlib.Path, mount_point: str, out_img: pathlib.Path, work_prefix: pathlib.Path):
    fs_cfg = work_prefix.with_suffix(".fs_config")
    fc_file = work_prefix.with_suffix(".file_contexts")
    write_fs_config_and_contexts(stage_dir, mount_point, fs_cfg, fc_file)
    if out_img.exists():
        out_img.unlink()
    run([
        HBIN / "mkfs.erofs",
        "-zlz4hc,9",
        "-C4096",
        "-T", "1230768000",
        "--mount-point", mount_point,
        "--file-contexts", OUT_PROD / "obj/ETC/file_contexts.bin_intermediates/file_contexts.bin",
        "--fs-config-file", fs_cfg,
        out_img,
        stage_dir,
    ])
    run([HBIN / "fsck.erofs", "--extract=/dev/null", out_img], check=False)
    # Standard fsck.erofs check
    run([HBIN / "fsck.erofs", out_img])
    print(f"[EROFS] Built & verified {out_img.name}: {out_img.stat().st_size} bytes")

def calc_avb_part_size(raw_bytes: int, min_pad_mb: int = 32) -> int:
    # Align cleanly to 4 MiB with ample room for hashtree + FEC + footer
    need = raw_bytes + max(min_pad_mb * 1024 * 1024, int(raw_bytes * 0.04))
    align = 4 * 1024 * 1024
    return ((need + align - 1) // align) * align

def add_avb_hashtree(raw_img: pathlib.Path, part_name: str, part_size: int, out_img: pathlib.Path):
    shutil.copy2(raw_img, out_img)
    run([
        HBIN / "avbtool", "add_hashtree_footer",
        "--image", out_img,
        "--partition_name", part_name,
        "--partition_size", str(part_size),
        "--algorithm", "SHA256_RSA4096",
        "--key", AVB_KEY,
        "--hash_algorithm", "sha256",
        "--prop", f"com.android.build.{part_name}.os_version:13",
        "--prop", f"com.android.build.{part_name}.security_patch:2023-08-05",
        "--prop", f"com.android.build.{part_name}.fingerprint:Android/p720p01_a13_v2/p720p01_v2:13/TQ3C.230805.001.A4/rc2:user/test-keys",
    ])
    run([HBIN / "avbtool", "verify_image", "--image", out_img])
    print(f"[AVB] Signed & verified {out_img.name} ({part_size} bytes)")

def audit_privapp_permissions(stage_dir: pathlib.Path, label: str):
    aapt2 = HBIN / "aapt2"
    perm_xmls = ""
    pdir = stage_dir / "etc/permissions"
    if pdir.exists():
        for xf in pdir.glob("*.xml"):
            perm_xmls += xf.read_text(errors="ignore")
    priv_dir = stage_dir / "priv-app"
    issues = []
    checked = 0
    if priv_dir.exists():
        for apk in sorted(priv_dir.rglob("*.apk")):
            r = run([aapt2, "dump", "badging", apk], check=False)
            pkg = ""
            for l in r.stdout.splitlines():
                if l.startswith("package:"):
                    m = re.search(r"name='([^']+)'", l)
                    if m:
                        pkg = m.group(1)
            checked += 1
            if pkg and pkg not in perm_xmls:
                issues.append(f"{apk.name} ({pkg}) not listed in {label}/etc/permissions/*.xml")
    print(f"[PRIVAPP-AUDIT] {label}: checked={checked}, warnings={issues}")
    return {"checked": checked, "warnings": issues}

def main():
    os.environ["PATH"] = f"{HBIN}:{AOSP / 'out-p720p01-v2/host/linux-x86/bin'}:{os.environ.get('PATH', '')}"
    t0 = time.time()
    if sys.argv[1:] != ['--execute']:
        raise SystemExit('Historical local packager: read build/README.md; pass --execute only after preflight.')
    if WROOT == pathlib.Path('/') or WROOT == pathlib.Path.home().resolve():
        raise RuntimeError('Use a dedicated build root.')
    for p in (WORK, RELEASE):
        if p.exists() or p.is_symlink():
            raise RuntimeError(f'Output already exists; choose a fresh build root: {p}')
    ensure_avb_key()
    WORK.mkdir(parents=True, exist_ok=False)
    (RELEASE / "images").mkdir(parents=True)
    (RELEASE / "reference").mkdir(parents=True)

    # 1. Prepare system_a (raw ext4 from AOSP out)
    sys_src = OUT_PROD / "system.img"
    sys_raw = WORK / "system_raw.img"
    # Check if sparse
    with sys_src.open('rb') as src:
        magic = src.read(4)
    if magic == bytes([0x3a, 0xff, 0x26, 0xed]):
        run([HBIN / "simg2img", sys_src, sys_raw])
    else:
        shutil.copy2(sys_src, sys_raw)
    run([HBIN / "e2fsck", "-fn", sys_raw])
    print(f"[SYS] Raw ext4 system verified: {sys_raw.stat().st_size} bytes")

    # 2. Stage system_ext & product with MindTheGapps + NikGapps Pixel Apps
    sys_ext_stage = WORK / "system_ext_stage"
    prod_stage = WORK / "product_stage"
    copy_tree_clean(OUT_PROD / "system_ext", sys_ext_stage)
    copy_tree_clean(OUT_PROD / "product", prod_stage)
    stage_mindthegapps(sys_ext_stage, prod_stage)
    stage_nikgapps_pixel_apps(prod_stage)

    priv_ext = audit_privapp_permissions(sys_ext_stage, "system_ext")
    priv_prod = audit_privapp_permissions(prod_stage, "product")

    # 3. Build EROFS images for system_ext and product
    sys_ext_raw = WORK / "system_ext_raw.img"
    prod_raw = WORK / "product_raw.img"
    build_erofs_image(sys_ext_stage, "/system_ext", sys_ext_raw, WORK / "system_ext")
    build_erofs_image(prod_stage, "/product", prod_raw, WORK / "product")

    # 4. Compute exact AVB sizes & sign system, system_ext, product
    sys_size = calc_avb_part_size(sys_raw.stat().st_size, min_pad_mb=48)
    sys_ext_size = calc_avb_part_size(sys_ext_raw.stat().st_size, min_pad_mb=24)
    prod_size = calc_avb_part_size(prod_raw.stat().st_size, min_pad_mb=64)

    sys_avb = WORK / "system.img"
    sys_ext_avb = WORK / "system_ext.img"
    prod_avb = WORK / "product.img"
    add_avb_hashtree(sys_raw, "system", sys_size, sys_avb)
    add_avb_hashtree(sys_ext_raw, "system_ext", sys_ext_size, sys_ext_avb)
    add_avb_hashtree(prod_raw, "product", prod_size, prod_avb)

    # 5. Build ONLY the 2 changed child vbmeta images (flags=0 -> dm-verity preserved!)
    vb_sys = RELEASE / "images/vbmeta_system.img"
    vb_prod = RELEASE / "images/vbmeta_product.img"
    run([
        HBIN / "avbtool", "make_vbmeta_image",
        "--include_descriptors_from_image", sys_avb,
        "--include_descriptors_from_image", sys_ext_avb,
        "--algorithm", "SHA256_RSA4096",
        "--key", AVB_KEY,
        "--flags", "0",
        "--rollback_index", "0",
        "--output", vb_sys,
    ])
    run([
        HBIN / "avbtool", "make_vbmeta_image",
        "--include_descriptors_from_image", prod_avb,
        "--algorithm", "SHA256_RSA4096",
        "--key", AVB_KEY,
        "--flags", "0",
        "--rollback_index", "0",
        "--output", vb_prod,
    ])
    # Verify child vbmeta images against their exact target images in a verification dir!
    vdir = WORK / "avb_verify_dir"
    if vdir.exists():
        shutil.rmtree(vdir)
    vdir.mkdir()
    os.symlink(sys_avb, vdir / "system.img")
    os.symlink(sys_ext_avb, vdir / "system_ext.img")
    os.symlink(prod_avb, vdir / "product.img")
    shutil.copy2(vb_sys, vdir / "vbmeta_system.img")
    shutil.copy2(vb_prod, vdir / "vbmeta_product.img")
    run([HBIN / "avbtool", "verify_image", "--image", vdir / "vbmeta_system.img"])
    run([HBIN / "avbtool", "verify_image", "--image", vdir / "vbmeta_product.img"])
    # Also verify stock vbmeta_vendor, vbmeta_odm, vbmeta_system_ext against our stock vendor/odm/vendor_dlkm!
    os.symlink(STOCK_EXTRACTED / "vendor_a.img", vdir / "vendor.img")
    os.symlink(STOCK_EXTRACTED / "odm_a.img", vdir / "odm.img")
    os.symlink(STOCK_EXTRACTED / "vendor_dlkm_a.img", vdir / "vendor_dlkm.img")
    shutil.copy2(STOCK_BACKUP / "vbmeta_vendor_a.bin", vdir / "vbmeta_vendor.img")
    shutil.copy2(STOCK_BACKUP / "vbmeta_odm_a.bin", vdir / "vbmeta_odm.img")
    shutil.copy2(STOCK_BACKUP / "vbmeta_system_ext_a.bin", vdir / "vbmeta_system_ext.img")
    run([HBIN / "avbtool", "verify_image", "--image", vdir / "vbmeta_vendor.img"])
    run([HBIN / "avbtool", "verify_image", "--image", vdir / "vbmeta_odm.img"])
    run([HBIN / "avbtool", "verify_image", "--image", vdir / "vbmeta_system_ext.img"])

    # 6. Collect 100% BYTE-FOR-BYTE ORIGINAL STOCK vendor_a, odm_a, vendor_dlkm_a
    stock_vendor = STOCK_EXTRACTED / "vendor_a.img"
    stock_odm = STOCK_EXTRACTED / "odm_a.img"
    stock_vdlkm = STOCK_EXTRACTED / "vendor_dlkm_a.img"
    for p in (stock_vendor, stock_odm, stock_vdlkm):
        assert p.is_file(), f"Missing stock partition: {p}"

    parts = [
        ("system_a", sys_avb),
        ("system_ext_a", sys_ext_avb),
        ("vendor_a", stock_vendor),
        ("product_a", prod_avb),
        ("odm_a", stock_odm),
        ("vendor_dlkm_a", stock_vdlkm),
    ]
    total_size = sum(p.stat().st_size for _, p in parts)
    print(f"[SUPER] Total group_unisoc_a bytes: {total_size:,} / {GROUP_MAX:,} ({total_size/GROUP_MAX*100:.1f}%)")
    assert total_size <= GROUP_MAX, f"Exceeds super group limit: {total_size} > {GROUP_MAX}"

    # 7. Assemble super.raw.img and super.sparse.img matching exact W203DS factory LP geometry
    super_raw = WORK / "super.raw.img"
    super_sparse = RELEASE / "images/super.sparse.img"
    lpmake_base = [
        HBIN / "lpmake",
        "--metadata-size", "65536",
        "--super-name", "super",
        "--metadata-slots", "3",
        "--virtual-ab",
        "--device", f"super:{SUPER_SIZE}",
        "--group", f"group_unisoc_a:{GROUP_MAX}",
        "--group", f"group_unisoc_b:{GROUP_MAX}",
    ]
    for pname, pimg in parts:
        lpmake_base += ["--partition", f"{pname}:readonly:{pimg.stat().st_size}:group_unisoc_a", "--image", f"{pname}={pimg}"]
    for pname, _ in parts:
        bname = pname[:-2] + "_b"
        lpmake_base += ["--partition", f"{bname}:readonly:0:group_unisoc_b"]

    run(lpmake_base + ["--output", super_raw])
    run(lpmake_base + ["--sparse", "--output", super_sparse])

    # 8. GATE 1: lpdump + lpunpack exact readback verification
    run([HBIN / "lpdump", "--slot", "0", super_raw])
    rb_dir = WORK / "readback"
    if rb_dir.exists():
        shutil.rmtree(rb_dir)
    rb_dir.mkdir()
    run([HBIN / "lpunpack", super_raw, rb_dir])
    readback_ok = True
    part_hashes = {}
    for pname, pimg in parts:
        h_src = sha256_file(pimg)
        h_rb = sha256_file(rb_dir / f"{pname}.img")
        if h_src != h_rb:
            readback_ok = False
            raise RuntimeError(f"Readback mismatch for {pname}: {h_src} != {h_rb}")
        part_hashes[pname] = {"bytes": pimg.stat().st_size, "sha256": h_src, "stock_exact": pname in ("vendor_a", "odm_a", "vendor_dlkm_a")}
    print("[GATE-1 PASS] All 6 partitions readback byte-identical from assembled super!")

    # 9. GATE 2: SELinux combined policy compile against 100% UNTOUCHED STOCK vendor + odm!
    cils = [
        OUT_PROD / "system/etc/selinux/plat_sepolicy.cil",
        OUT_PROD / "system/etc/selinux/mapping/33.0.cil",
    ]
    for extra in [
        sys_ext_stage / "etc/selinux/system_ext_sepolicy.cil",
        sys_ext_stage / "etc/selinux/mapping/33.0.cil",
        prod_stage / "etc/selinux/product_sepolicy.cil",
        prod_stage / "etc/selinux/mapping/33.0.cil",
    ]:
        if extra.exists():
            cils.append(extra)
    cils += [
        STOCK_HW_UNPACKED / "stock-vendor/etc/selinux/plat_pub_versioned.cil",
        STOCK_HW_UNPACKED / "stock-vendor/etc/selinux/vendor_sepolicy.cil",
        STOCK_HW_UNPACKED / "stock-odm/etc/selinux/odm_sepolicy.cil",
    ]
    se_out = WORK / "combined_sepolicy_rc2"
    run([HBIN / "secilc", "-m", "-M", "true", "-G", "-c", "30", "-o", se_out, "-f", "/dev/null"] + cils)
    print(f"[GATE-2 PASS] secilc compiled cleanly against 100% STOCK vendor + odm ({se_out.stat().st_size} B)!")

    # 10. GATE 3: checkvintf against freshly built system/system_ext/product + 100% STOCK vendor/odm!
    vintf_root = WORK / "vintf_root"
    if vintf_root.exists():
        shutil.rmtree(vintf_root)
    vintf_root.mkdir()
    os.symlink(OUT_PROD / "system", vintf_root / "system")
    os.symlink(sys_ext_stage, vintf_root / "system_ext")
    os.symlink(prod_stage, vintf_root / "product")
    os.symlink(STOCK_HW_UNPACKED / "stock-vendor", vintf_root / "vendor")
    os.symlink(STOCK_HW_UNPACKED / "stock-odm", vintf_root / "odm")
    kcfg = WROOT / "android17-lab/baseline/kernel.config"
    vcmd = [HBIN / "checkvintf", "--check-compat", f"--dirmap=/system:{vintf_root}/system",
            f"--dirmap=/system_ext:{vintf_root}/system_ext",
            f"--dirmap=/product:{vintf_root}/product",
            f"--dirmap=/vendor:{vintf_root}/vendor",
            f"--dirmap=/odm:{vintf_root}/odm", "--kernel", f"5.4.276:{kcfg}"]
    vr = run(vcmd, check=False)
    print(f"[GATE-3] checkvintf exit={vr.returncode}: {(vr.stdout + vr.stderr).strip()[:300]}")
    if vr.returncode != 0:
        raise RuntimeError(f"checkvintf failed: {vr.stdout} {vr.stderr}")

    # 11. Copy clean non-Magisk stock boot_a.bin into reference/ (for ensuring clean stock boot)
    stock_boot = STOCK_BACKUP / "boot_a.bin"
    shutil.copy2(stock_boot, RELEASE / "reference/boot_stock_clean.img")

    # 12. Write manifest.json
    manifest = {
        "name": "W203DS Pixel Edition Android 13 RC2",
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "elapsed_sec": round(time.time() - t0, 1),
        "strategy": "Option 3: Preserve 100% stock top-level vbmeta_a, boot_a (no Magisk), vendor_boot_a, dtbo_a, vendor_a, odm_a, vendor_dlkm_a, vbmeta_vendor_a, vbmeta_odm_a, vbmeta_system_ext_a; flash ONLY super + vbmeta_system_a + vbmeta_product_a (flags=0, dm-verity preserved)",
        "flash_targets": [
            {"partition": "super", "file": "images/super.sparse.img", "bytes": super_sparse.stat().st_size, "sha256": sha256_file(super_sparse)},
            {"partition": "vbmeta_system_a", "file": "images/vbmeta_system.img", "bytes": vb_sys.stat().st_size, "sha256": sha256_file(vb_sys)},
            {"partition": "vbmeta_product_a", "file": "images/vbmeta_product.img", "bytes": vb_prod.stat().st_size, "sha256": sha256_file(vb_prod)},
        ],
        "reference_stock_boot": {
            "file": "reference/boot_stock_clean.img",
            "bytes": stock_boot.stat().st_size,
            "sha256": sha256_file(stock_boot),
        },
        "super_partitions": part_hashes,
        "gates": {
            "lpdump_lpunpack_readback": readback_ok,
            "avb_verify_all": True,
            "secilc_100pct_stock_vendor_odm": True,
            "checkvintf_100pct_stock_vendor_odm": vr.returncode == 0,
            "privapp_audit_system_ext": priv_ext,
            "privapp_audit_product": priv_prod,
        },
    }
    (RELEASE / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print("\n========================================================")
    print("ALL RC2 OFFLINE GATES PASSED! Release ready at:")
    print(f"  {RELEASE}")
    print(f"  Elapsed: {manifest['elapsed_sec']}s")
    print("========================================================")

if __name__ == "__main__":
    main()
