<#
.SYNOPSIS
    Converts Trimble Business Center (TBC) Author-it HTML Help into clean Markdown
    and builds a fast TSV index for the tbc-help Antigravity skill.

.PARAMETER SourceDir
    Path to the TBC Help HTML directory.
    Defaults to: C:\Program Files\Trimble\Trimble Business Center Help\iv\Help

.PARAMETER OutDir
    Path to the skill's references directory.
    Defaults to: <script_dir>\..\references
#>
[CmdletBinding()]
param(
    [string]$SourceDir = 'C:\Program Files\Trimble\Trimble Business Center Help\iv\Help',
    [string]$OutDir = ''
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($OutDir)) {
    $skillRoot = Split-Path -Parent $PSScriptRoot
    $OutDir = Join-Path $skillRoot 'references'
}

if (-not (Test-Path -LiteralPath $SourceDir)) {
    throw "SourceDir not found: $SourceDir"
}

$topicsDir = Join-Path $OutDir 'topics'
New-Item -ItemType Directory -Path $topicsDir -Force | Out-Null

# Compiled regexes for fast processing across ~3,500+ files
$rxOpts = [System.Text.RegularExpressions.RegexOptions]::IgnoreCase -bor [System.Text.RegularExpressions.RegexOptions]::Singleline
$rxTitle      = [regex]::new('<title[^>]*>(.*?)</title>', $rxOpts)
$rxKeywords   = [regex]::new('<meta\s+name=["'']Keywords["'']\s+content=["''](.*?)["'']', $rxOpts)
$rxHead       = [regex]::new('<head\b[^>]*>.*?</head>', $rxOpts)
$rxScript     = [regex]::new('<script\b[^>]*>.*?</script>', $rxOpts)
$rxStyle      = [regex]::new('<style\b[^>]*>.*?</style>', $rxOpts)
$rxTopToolbar = [regex]::new('<table\b[^>]*class=["''][^"'']*aboveheading[^"'']*["''][^>]*>.*?</table>', $rxOpts)
$rxHeading    = [regex]::new('<h([1-6])\b[^>]*>(.*?)</h\1>', $rxOpts)
$rxLinkHtm    = [regex]::new('<a\b[^>]*href=["'']([^"'':#]+\.htm)(?:#[^"'']*)?["''][^>]*>(.*?)</a>', $rxOpts)
$rxLinkExt    = [regex]::new('<a\b[^>]*href=["''](https?://[^"'']+)["''][^>]*>(.*?)</a>', $rxOpts)
$rxBold       = [regex]::new('<(?:b|strong)\b[^>]*>(.*?)</(?:b|strong)>', $rxOpts)
$rxEm         = [regex]::new('<(?:em|i)\b[^>]*>(.*?)</(?:em|i)>', $rxOpts)
$rxLi         = [regex]::new('<li\b[^>]*>', $rxOpts)
$rxLiEnd      = [regex]::new('</li>', $rxOpts)
$rxBr         = [regex]::new('<br\s*/?>', $rxOpts)
$rxBlockEnd   = [regex]::new('</(?:p|div|tr|h[1-6]|table|ol|ul|blockquote)>', $rxOpts)
$rxCellEnd    = [regex]::new('</(?:td|th)>', $rxOpts)
$rxTags       = [regex]::new('<[^>]+>', $rxOpts)
$rxMultiBlank = [regex]::new("(\r?\n){3,}")
$rxSpaces     = [regex]::new('[ \t]+\r?\n')

$htmFiles = Get-ChildItem -LiteralPath $SourceDir -Filter '*.htm' -File | Sort-Object Name
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
$indexLines = [System.Collections.Generic.List[string]]::new($htmFiles.Count + 1)
$indexLines.Add("id`ttitle`tkeywords")

$count = 0
foreach ($file in $htmFiles) {
    $id = [System.IO.Path]::GetFileNameWithoutExtension($file.Name)
    $html = [System.IO.File]::ReadAllText($file.FullName, [System.Text.Encoding]::UTF8)

    $title = ''
    $mTitle = $rxTitle.Match($html)
    if ($mTitle.Success) {
        $title = [System.Net.WebUtility]::HtmlDecode($mTitle.Groups[1].Value).Trim()
    }
    if ([string]::IsNullOrWhiteSpace($title)) { $title = $id }

    $keywords = ''
    $mKw = $rxKeywords.Match($html)
    if ($mKw.Success) {
        $keywords = [System.Net.WebUtility]::HtmlDecode($mKw.Groups[1].Value).Trim()
    }

    # Strip head, scripts, styles, and top navigation toolbar
    $body = $rxHead.Replace($html, '')
    $body = $rxScript.Replace($body, '')
    $body = $rxStyle.Replace($body, '')
    $body = $rxTopToolbar.Replace($body, '')

    # Convert links before stripping tags
    $body = $rxLinkHtm.Replace($body, {
        param($m)
        $target = [System.IO.Path]::ChangeExtension($m.Groups[1].Value, '.md')
        $text = $rxTags.Replace($m.Groups[2].Value, '').Trim()
        if ([string]::IsNullOrWhiteSpace($text)) { $text = $target }
        "[$text]($target)"
    })
    $body = $rxLinkExt.Replace($body, {
        param($m)
        $url = $m.Groups[1].Value
        $text = $rxTags.Replace($m.Groups[2].Value, '').Trim()
        if ([string]::IsNullOrWhiteSpace($text)) { $text = $url }
        "[$text]($url)"
    })

    # Convert headings
    $body = $rxHeading.Replace($body, {
        param($m)
        $level = [int]$m.Groups[1].Value
        $hashes = '#' * $level
        $text = $rxTags.Replace($m.Groups[2].Value, '').Trim()
        "`n`n$hashes $text`n`n"
    })

    # Convert inline emphasis and lists/blocks
    $body = $rxBold.Replace($body, { param($m) "**$($m.Groups[1].Value)**" })
    $body = $rxEm.Replace($body, { param($m) "*$($m.Groups[1].Value)*" })
    $body = $rxLi.Replace($body, "`n- ")
    $body = $rxLiEnd.Replace($body, "")
    $body = $rxBr.Replace($body, "`n")
    $body = $rxCellEnd.Replace($body, " | ")
    $body = $rxBlockEnd.Replace($body, "`n`n")

    # Strip remaining HTML tags and decode entities
    $body = $rxTags.Replace($body, '')
    $body = [System.Net.WebUtility]::HtmlDecode($body)
    $body = $body.Replace([char]0x00A0, ' ')

    # Normalize whitespace
    $body = $rxSpaces.Replace($body, "`n")
    $body = $rxMultiBlank.Replace($body, "`n`n").Trim()

    # Build clean Markdown document
    $header = @(
        "# $title"
        ""
        "- **Topic ID:** ``$id``"
    )
    if (-not [string]::IsNullOrWhiteSpace($keywords)) {
        $header += "- **Keywords:** $keywords"
    }
    $header += ""
    $header += "---"
    $header += ""

    $md = ($header -join "`n") + $body + "`n"
    $outFile = Join-Path $topicsDir "$id.md"
    [System.IO.File]::WriteAllText($outFile, $md, $utf8NoBom)

    # Sanitize tabs/newlines for TSV index
    $safeTitle = ($title -replace "[\t\r\n]+", ' ').Trim()
    $safeKw    = ($keywords -replace "[\t\r\n]+", ' ').Trim()
    $indexLines.Add("$id`t$safeTitle`t$safeKw")
    $count++
}

$indexPath = Join-Path $OutDir 'INDEX.tsv'
[System.IO.File]::WriteAllLines($indexPath, $indexLines, $utf8NoBom)

Write-Output "Converted $count topics to $topicsDir"
Write-Output "Wrote index to $indexPath"
