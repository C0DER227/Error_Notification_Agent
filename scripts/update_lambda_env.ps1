<#
.SYNOPSIS
Update AWS Lambda function environment variables from a JSON file.

Usage:
.\update_lambda_env.ps1 -FunctionName MyLambda -EnvFile .\lambda_env.json

The env file should contain a simple JSON object of key/values, e.g.
{
  "GRAPH_TENANT_ID": "...",
  "GRAPH_CLIENT_ID": "...",
  "GRAPH_CLIENT_SECRET": "...",
  "GRAPH_SENDER": "sender@contoso.com",
  "CLIENT_RECIPIENT": "client@example.com",
  "DDB_TABLE": "ErrDedupe",
  "THRESHOLD_COUNT": "5"
}
#>

param(
    [Parameter(Mandatory=$true)][string]$FunctionName,
    [Parameter(Mandatory=$true)][string]$EnvFile
)

if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    Write-Error "AWS CLI not found in PATH. Install and configure AWS CLI first."
    exit 1
}

if (-not (Test-Path $EnvFile)) {
    Write-Error "Env file not found: $EnvFile"
    exit 2
}

$envJson = Get-Content $EnvFile -Raw
$payload = "{`"Variables`": $envJson }"
$tmp = [System.IO.Path]::GetTempFileName()
Set-Content -Path $tmp -Value $payload -Encoding UTF8

Write-Host "Updating Lambda function environment for $FunctionName..."
aws lambda update-function-configuration --function-name $FunctionName --environment file://$tmp

Remove-Item $tmp -Force
Write-Host "Done."
