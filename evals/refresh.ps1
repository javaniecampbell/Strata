param(
 [Parameter(Mandatory)][string]$ResourceGroup,
 [Parameter(Mandatory)][string]$Account
)
$ErrorActionPreference='Stop'
$deployments = az cognitiveservices account deployment list --resource-group $ResourceGroup --name $Account --output json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Azure lookup failed. Check az login and subscription.' }
$names = @($deployments | Where-Object {
 $_.properties.provisioningState -eq 'Succeeded' -and $_.properties.model.name -notmatch 'embedding|whisper|audio|image|dall-e|tts|rerank'
} | Select-Object -ExpandProperty name)
if (!$names.Count) { throw 'No chat candidates found.' }
ConvertTo-Json -InputObject $names | Set-Content (Join-Path $PSScriptRoot 'deployments.json') -Encoding utf8NoBOM
Write-Output "Found $($names.Count) chat candidates. Verify tool support in the dashboard."
