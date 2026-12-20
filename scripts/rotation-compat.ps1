# Default: read-only. -Apply modifies orientation settings, -Disable reverts ignore.
param([string]$Adb = "adb", [switch]$Apply, [switch]$Disable)
$ErrorActionPreference = "Stop"
if($Apply -and $Disable){ throw "Choose only one action." }
$lines = & $Adb devices
if($LASTEXITCODE -ne 0){ throw "ADB failed" }
$devices = @($lines | Where-Object { $_ -match '^\S+\s+device\s*$' })
$other = @($lines | Where-Object { $_ -match '^\S+\s+(unauthorized|offline|recovery|sideload)\s*$' })
if($devices.Count -ne 1 -or $other.Count){ throw "Connect exactly one authorized normal device." }
function Step { & $Adb @args; if($LASTEXITCODE -ne 0){ throw "ADB command failed." } }
Step shell wm get-ignore-orientation-request -d 0
Step shell settings get system accelerometer_rotation
if($Apply){
    Step shell wm set-ignore-orientation-request -d 0 true
    Step shell wm user-rotation -d 0 free
    Step shell settings put system accelerometer_rotation 1
}
if($Disable){
    Step shell wm set-ignore-orientation-request -d 0 false
    Step shell wm user-rotation -d 0 free
}
if($Apply -or $Disable){ Step shell wm get-ignore-orientation-request -d 0 }
