# installs the zunk release binary.
#
# ZUNK_VERSION      version to install, as 1.2.3 or v1.2.3. the latest release by default
# ZUNK_INSTALL_DIR  folder to install into, without asking. $env:LOCALAPPDATA\zunk\bin by default
# ZUNK_BASE_URL     where the releases are, for testing
#
# the archive is checked against the release's SHA256SUMS before it is unpacked. on a mismatch
# or a missing entry nothing is installed

$ErrorActionPreference = 'Stop'

# windows powershell 5.1 can start with a SecurityProtocol set that excludes
# TLS 1.2, and github refuses anything older; or it in rather than overwrite
if ($PSVersionTable.PSVersion.Major -lt 6) {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
}

# the output of a request, tried again up to five times after an answer that may pass, as a 503.
# a missing file fails at once
function Invoke-Retried([scriptblock]$request) {
    for ($try = 0; ; $try++) {
        try {
            return & $request
        } catch {
            # a method's exception wraps the one that holds the response
            $answer = $_.Exception.GetBaseException().Response
            if ($try -ge 5 -or -not $answer -or [int]$answer.StatusCode -notin 408, 429, 500, 502, 503, 504) { throw }
        }
        Start-Sleep -Seconds ([math]::Pow(2, $try))
    }
}

if (-not [System.Environment]::Is64BitOperatingSystem) { throw 'install.ps1: zunk needs 64-bit windows' }
$base = if ($env:ZUNK_BASE_URL) { $env:ZUNK_BASE_URL } else { 'https://github.com/briar-systems/zunk/releases' }
$target = if ([System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture -eq [System.Runtime.InteropServices.Architecture]::Arm64) { 'windows-aarch64' } else { 'windows-x86_64' }

# the given version, or the one the latest release's address leads to
if ($env:ZUNK_VERSION) {
    $tag = 'v' + $env:ZUNK_VERSION.TrimStart('v')
} else {
    # HttpWebRequest lives in System.dll, loaded in every powershell; the
    # HttpClient it replaces needed System.Net.Http, absent by default on
    # windows powershell 5.1. a redirect status is not an error to
    # GetResponse, so the Location header comes back without an exception.
    $resp = Invoke-Retried {
        $req = [System.Net.WebRequest]::CreateHttp("$base/latest")
        $req.Method = 'HEAD'
        $req.AllowAutoRedirect = $false
        $req.GetResponse()
    }
    try {
        $loc = $resp.Headers['Location']
        if (-not $loc) { throw 'install.ps1: could not find out the latest release' }
        $tag = ($loc -split '/tag/')[-1]
    } finally {
        $resp.Close()
    }
}
$version = $tag.TrimStart('v')
Write-Host "zunk $version ($target)"

$default = Join-Path $env:LOCALAPPDATA 'zunk\bin'
if ($env:ZUNK_INSTALL_DIR) {
    $dir = $env:ZUNK_INSTALL_DIR
} elseif (-not [Console]::IsInputRedirected) {
    $reply = Read-Host "install into [$default]"
    $dir = if ([string]::IsNullOrWhiteSpace($reply)) { $default } else { $reply }
} else {
    $dir = $default
}

$archive = "zunk-$version-$target.zip"
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) "zunk-install-$([System.IO.Path]::GetRandomFileName())"
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    # the progress bar makes 5.1's download an order of magnitude slower. the scriptblock keeps
    # the preference change out of the caller's session
    & {
        $ProgressPreference = 'SilentlyContinue'
        Invoke-Retried { Invoke-WebRequest -UseBasicParsing -Uri "$base/download/$tag/$archive" -OutFile (Join-Path $tmp $archive) }
        Invoke-Retried { Invoke-WebRequest -UseBasicParsing -Uri "$base/download/$tag/SHA256SUMS" -OutFile (Join-Path $tmp 'SHA256SUMS') }
    }

    $want = $null
    foreach ($line in Get-Content (Join-Path $tmp 'SHA256SUMS')) {
        $fields = $line.Trim() -split '\s+', 2
        if ($fields.Count -eq 2 -and $fields[1].TrimStart('*') -eq $archive) { $want = $fields[0].ToLowerInvariant(); break }
    }
    if (-not $want) { throw "install.ps1: SHA256SUMS of $tag has no entry for $archive" }
    $got = (Get-FileHash -Algorithm SHA256 -Path (Join-Path $tmp $archive)).Hash.ToLowerInvariant()
    if ($got -ne $want) { throw "install.ps1: $archive does not match its checksum. SHA256SUMS says $want, the download is $got" }

    Expand-Archive -Path (Join-Path $tmp $archive) -DestinationPath $tmp -Force
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    $program = Join-Path $dir 'zunk.exe'
    # windows keeps a program that runs from being replaced, but not from being renamed
    if (Test-Path $program) {
        Remove-Item "$program.old" -Force -ErrorAction SilentlyContinue
        Move-Item $program "$program.old" -Force
    }
    Copy-Item (Join-Path $tmp 'zunk.exe') $program -Force
    Remove-Item "$program.old" -Force -ErrorAction SilentlyContinue
    Write-Host "installed $program"

    if (($env:PATH -split ';') -contains $dir) {
        Write-Host 'run zunk in a project to begin'
    } else {
        Write-Host "$dir is not on your PATH, so add it or run $program"
    }
} finally {
    Remove-Item -Recurse -Force $tmp
}
