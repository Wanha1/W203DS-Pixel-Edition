# Read-only device inspection. Does not display the ADB serial number.
param([string]$Adb = "adb")
$ErrorActionPreference = "Stop"
$lines = & $Adb devices
if($LASTEXITCODE -ne 0){ throw "ADB failed" }
$devices = @($lines | Where-Object { $_ -match '^\S+\s+device\s*$' })
$other = @($lines | Where-Object { $_ -match '^\S+\s+(unauthorized|offline|recovery|sideload)\s*$' })
if($devices.Count -ne 1 -or $other.Count){ throw "Connect and authorize exactly one normal Android device." }
foreach($key in @("ro.product.model","ro.build.fingerprint","ro.build.version.release","ro.build.display.id","sys.boot_completed","ro.boot.slot_suffix","ro.boot.flash.locked","ro.boot.vbmeta.device_state","ro.boot.verifiedbootstate","ro.gsid.image_running")){
    $value = (& $Adb shell getprop $key).Trim()
    "$key=$value"
}
& $Adb shell getenforce
& $Adb shell wm get-ignore-orientation-request -d 0
& $Adb shell settings get global development_settings_enabled
& $Adb shell settings get system accelerometer_rotation
