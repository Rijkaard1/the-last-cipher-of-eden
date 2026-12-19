# Keeps the server awake during the demonstration (the free plan of Render sleeps after 15 minutes without a call).
#   .\keepalive.ps1 -BaseUrl https://eden-server.onrender.com            (every 10 minutes, for 4 hours)
#   .\keepalive.ps1 -BaseUrl https://eden-server.onrender.com -EveryMinutes 5 -ForHours 2
# The first call may take about a minute while the server wakes: start it an hour before the demonstration.
param(
    [Parameter(Mandatory = $true)][string]$BaseUrl,
    [int]$EveryMinutes = 10,
    [double]$ForHours = 4
)
$end = (Get-Date).AddHours($ForHours)
$url = $BaseUrl.TrimEnd('/') + '/api/v1/health'
while ((Get-Date) -lt $end) {
    try {
        $watch = [System.Diagnostics.Stopwatch]::StartNew()
        $answer = Invoke-RestMethod -Uri $url -TimeoutSec 120
        Write-Host ("{0:HH:mm:ss}  {1}  {2} ms" -f (Get-Date), $answer.status, $watch.ElapsedMilliseconds)
    }
    catch {
        Write-Host ("{0:HH:mm:ss}  NO ANSWER: {1}" -f (Get-Date), $_.Exception.Message) -ForegroundColor Red
    }
    Start-Sleep -Seconds ($EveryMinutes * 60)
}
