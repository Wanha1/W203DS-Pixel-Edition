# Default read-only. Apply only if you own the device and no managed restrictions or automation apply.
param([string]$Adb = "adb", [switch]$Apply, [switch]$EnableComponent)
$ErrorActionPreference = "Stop"
if($EnableComponent -and -not $Apply){ throw "EnableComponent requires Apply." }
$lines = & $Adb devices
if($LASTEXITCODE -ne 0){ throw "ADB failed." }
$devices = @($lines | Where-Object { $_ -match '^\S+\s+device\s*$' })
$other = @($lines | Where-Object { $_ -match '^\S+\s+(unauthorized|offline|recovery|sideload)\s*$' })
if($devices.Count -ne 1 -or $other.Count){ throw "Connect exactly one authorized normal device." }
& $Adb shell settings get global development_settings_enabled
& $Adb shell settings get global adb_enabled
$monkey = & $Adb shell dumpsys activity | Select-String "mControllerIsAMonkey"
$monkey
if(-not $Apply){ return }
$owners = (& $Adb shell dpm list-owners 2>&1 | Out-String)
if($LASTEXITCODE -ne 0 -or $owners -notmatch '(?i)no owners|0 owners'){ throw "Could not prove there are no device/profile owners. Stop." }
if($monkey -match 'mControllerIsAMonkey=true'){
    if((Read-Host "Confirm no ongoing automation; type CLEAR") -cne "CLEAR"){ throw "Cancelled" }
    & $Adb shell 'echo q | am monitor'
    if($LASTEXITCODE -ne 0){ throw "Monitor reset failed" }
    & $Adb shell dumpsys activity | Select-String "mControllerIsAMonkey"
}
if($EnableComponent){
    if((Read-Host "Use existing root to enable only Developer Settings component? Type ENABLE") -cne "ENABLE"){ throw "Cancelled" }
    & $Adb shell 'su -c "pm enable --user 0 com.android.settings/.Settings\$DevelopmentSettingsDashboardActivity"'
    if($LASTEXITCODE -ne 0){ throw "Root component enable failed" }
}
& $Adb shell am start -W -a android.settings.APPLICATION_DEVELOPMENT_SETTINGS
