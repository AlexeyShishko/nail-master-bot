# Run this script as Administrator to install bot as Windows autostart service
# Right-click → Run with PowerShell (as Admin)

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$taskName = "NailMasterBot"
$pythonPath = "python"
$botScript = "$scriptPath\bot.py"

# Create task action
$action = New-ScheduledTaskAction -Execute $pythonPath -Argument "`"$botScript`"" -WorkingDirectory $scriptPath

# Create trigger - at system startup
$trigger = New-ScheduledTaskTrigger -AtStartup

# Create settings
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

# Remove old task if exists
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

# Register new task
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Nail Master Telegram Bot" -RunLevel Highest

Write-Host "Bot installed as autostart service!" -ForegroundColor Green
Write-Host "Task name: $taskName" -ForegroundColor Yellow
Write-Host "To start now: Start-ScheduledTask -TaskName '$taskName'" -ForegroundColor Cyan
Write-Host "To remove: Unregister-ScheduledTask -TaskName '$taskName'" -ForegroundColor Cyan
