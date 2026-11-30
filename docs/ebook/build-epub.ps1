#Requires -Version 5.1
<#
.SYNOPSIS
  Build student EPUB from docs/ebook/chapters (optional mermaid-filter).

.EXAMPLE
  .\docs\ebook\build-epub.ps1
  .\docs\ebook\build-epub.ps1 -OutFile D:\drops\robotos-workshop-ebook.epub
#>
param(
  [string] $OutFile = ""
)

$ErrorActionPreference = "Stop"
$Root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $Root

$chapters = Get-ChildItem (Join-Path $Root "docs\ebook\chapters\ch*.md") |
  Sort-Object Name |
  ForEach-Object { $_.FullName }

if (-not $chapters) { throw "No chapters under docs/ebook/chapters/ch*.md" }

$drops = Join-Path $Root "drops"
New-Item -ItemType Directory -Force -Path $drops | Out-Null
if (-not $OutFile) {
  $OutFile = Join-Path $drops "robotos-workshop-ebook.epub"
}

$pandoc = Get-Command pandoc -ErrorAction SilentlyContinue
if (-not $pandoc) {
  throw "pandoc not found on PATH. Install https://pandoc.org/ and retry."
}

$filterArgs = @()
$mf = Get-Command mermaid-filter -ErrorAction SilentlyContinue
if ($mf) {
  Write-Host "Using mermaid-filter: $($mf.Source)"
  $filterArgs = @("-F", "mermaid-filter")
} else {
  Write-Host "mermaid-filter not on PATH — Mermaid fences will appear as code in the EPUB."
  Write-Host "Install: npm install -g mermaid-filter   (see docs/ebook/PUBLISHING.md)"
}

$meta = @(
  "--metadata", "title=robotos Workshop",
  "--metadata", "author=Robotos Workshop",
  "--toc", "--toc-depth=2"
)

# Include coordinate references and use explicit internal anchors for a portable EPUB.
$inputs = @($chapters | ForEach-Object { @{ Path = $_; Anchor = [IO.Path]::GetFileNameWithoutExtension($_) } })
$inputs += @(
  @{ Path = (Join-Path $Root 'docs\coordinate-frames.md'); Anchor = 'coordinate-frames' },
  @{ Path = (Join-Path $Root 'docs\coordinate-frame-lab.md'); Anchor = 'coordinate-frame-lab' },
  @{ Path = (Join-Path $Root 'docs\specs\coordinate-frames.md'); Anchor = 'coordinate-frame-specification' }
)
$anchors = @{}
foreach ($entry in $inputs) { $anchors[[IO.Path]::GetFullPath($entry.Path).ToLowerInvariant()] = $entry.Anchor }
$stageDir = Join-Path ([IO.Path]::GetTempPath()) ('robotos-epub-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stageDir | Out-Null
$staged = @()
try {
  foreach ($entry in $inputs) {
    $source = [IO.Path]::GetFullPath($entry.Path)
    $body = [IO.File]::ReadAllText($source)
    $heading = [regex]::new('(?m)^# (.+)$')
    $body = $heading.Replace($body, { param($m) $m.Value.TrimEnd() + ' {#' + $entry.Anchor + '}' }, 1)
    $body = [regex]::Replace($body, '(?<!!)(\[[^\]\r\n]+\])\(([^\s)]+)\)', {
      param($m)
      $href = $m.Groups[2].Value
      if ($href -match '^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|#|//)') { return $m.Value }
      $parts = $href.Split('#', 2)
      $path = [IO.Path]::GetFullPath((Join-Path (Split-Path $source -Parent) ([uri]::UnescapeDataString($parts[0]))))
      $key = $path.ToLowerInvariant()
      if ($anchors.ContainsKey($key)) { return $m.Groups[1].Value + '(#' + $anchors[$key] + ')' }
      # Companion lab/code pages are external links; their source is not embedded in this EPUB.
      $prefix = [IO.Path]::GetFullPath($Root).TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
      if ((Test-Path -LiteralPath $path) -and $path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
        $rel = $path.Substring($prefix.Length).Replace('\', '/')
        $suffix = if ($parts.Length -eq 2) { '#' + $parts[1] } else { '' }
        return $m.Groups[1].Value + '(https://github.com/drsanti/robotos-workshop/blob/main/' + $rel + $suffix + ')'
      }
      return $m.Value
    })
    $dest = Join-Path $stageDir ($entry.Anchor + '.md')
    [IO.File]::WriteAllText($dest, $body, [Text.UTF8Encoding]::new($false))
    $staged += $dest
  }
  & pandoc @staged @filterArgs @meta -o $OutFile
  if ($LASTEXITCODE -ne 0) { throw "pandoc failed: $LASTEXITCODE" }
}
finally {
  foreach ($file in $staged) { Remove-Item -LiteralPath $file -Force }
  Remove-Item -LiteralPath $stageDir
}
Write-Host "Wrote $OutFile"
