# Tao (hoac cap nhat) loi tat "Smart Attendance" tren Desktop tro vao mo_ung_dung.bat.
# Goi tu install.ps1 va run.bat; chay nhieu lan van an toan.
param([Parameter(Mandatory = $true)][string]$Root)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path $Root).Path  # bo "\." cuoi do run.bat truyen vao
$target = Join-Path $Root "mo_ung_dung.bat"
$desktop = [Environment]::GetFolderPath("Desktop")
$path = Join-Path $desktop "Smart Attendance.lnk"
$shell = New-Object -ComObject WScript.Shell
if (Test-Path $path) {
    $old = $shell.CreateShortcut($path)
    if ($old.TargetPath -eq $target) { exit 0 }
}
$lnk = $shell.CreateShortcut($path)
$lnk.TargetPath = $target
$lnk.WorkingDirectory = $Root
$lnk.WindowStyle = 7  # thu nho cua so tam cua lenh mo
$lnk.IconLocation = "$env:SystemRoot\System32\shell32.dll,138"
$lnk.Description = "Mo trang Smart Attendance (http://localhost:8501), tu bat ung dung neu chua chay"
$lnk.Save()
Write-Host "Da tao loi tat 'Smart Attendance' tren Desktop: bam dup de mo trang http://localhost:8501."
