$ErrorActionPreference = 'Stop'

function Show-Usage {
  @'
Usage:
  sync-skills-link.cmd --ai <name> (--project <project_dir> | --global | --target <skills_dir>) [options]

Description:
  AI-aware skill sync for first-level skill directories. Depending on mode, it
  either creates links or mirrors real directories into resolved skill targets.

Options:
  -a, --ai <name>       AI tool: codex | claude | cursor | antigravity
      --project <dir>   Project root. The script resolves the skills directory from --ai.
  -g, --global          Use the global skills directory for the selected AI.
  -t, --target <dir>    Use an explicit skills directory and skip AI path resolution.
  -s, --source <dir>    Source skill hub or a single skill directory (default: current directory)
  -m, --mode <mode>     Sync mode: auto | link | copy
  -f, --force           Replace existing files/directories/symlinks at target
  -p, --prune           Remove stale links in target not present in source
  -n, --dry-run         Print actions without making changes
  -h, --help            Show this help

Resolved target directories:
  codex
    project -> <project>\.agents\skills
    global  -> %USERPROFILE%\.agents\skills

  claude
    project -> <project>\.claude\skills
    global  -> %USERPROFILE%\.claude\skills

  cursor
    project -> <project>\.cursor\skills and <project>\.agents\skills
    global  -> %USERPROFILE%\.cursor\skills

  antigravity
    project -> <project>\.agents\skills
               If legacy <project>\.agent\skills exists and .agents\skills does not,
               sync to the legacy path instead.
    global  -> %USERPROFILE%\.gemini\antigravity\skills

Examples:
  sync-skills-link.cmd --ai codex --project C:\path\to\repo
  sync-skills-link.cmd --ai codex --project C:\path\to\repo --mode copy
  sync-skills-link.cmd --ai claude --global
  sync-skills-link.cmd --ai cursor --project C:\path\to\repo -f
  sync-skills-link.cmd --ai antigravity --target C:\custom\skills\dir -p -n

Note:
  In link mode, the script prefers symbolic links. If Windows blocks them due to
  permissions, it automatically falls back to directory junctions.
  In copy mode, skill directories are mirrored as real folders inside the target.
'@
}

function Fail([string]$Message) {
  Write-Error $Message
  exit 1
}

function Expand-UserPath([string]$PathValue) {
  if ($PathValue -eq '~') {
    return $HOME
  }
  if ($PathValue.StartsWith('~/') -or $PathValue.StartsWith('~\')) {
    return Join-Path $HOME $PathValue.Substring(2)
  }
  return $PathValue
}

function Get-ExistingDirectoryPath([string]$PathValue) {
  $expanded = Expand-UserPath $PathValue
  if (-not (Test-Path -LiteralPath $expanded -PathType Container)) {
    Fail "directory not found: $PathValue"
  }
  return (Resolve-Path -LiteralPath $expanded).Path
}

function Get-NormalizedPathAllowMissing([string]$PathValue) {
  $expanded = Expand-UserPath $PathValue
  return [System.IO.Path]::GetFullPath($expanded)
}

function Normalize-ComparablePath([string]$PathValue) {
  return [System.IO.Path]::GetFullPath($PathValue).TrimEnd('\', '/')
}

function Write-DryRun([string]$CommandText) {
  Write-Host "[dry-run] $CommandText"
}

function Ensure-TargetDirectory([string]$PathValue, [bool]$DryRun) {
  $normalized = Get-NormalizedPathAllowMissing $PathValue
  if ($DryRun) {
    Write-DryRun "mkdir `"$normalized`""
    return $normalized
  }

  if (Test-Path -LiteralPath $normalized) {
    if (-not (Test-Path -LiteralPath $normalized -PathType Container)) {
      Fail "target exists and is not a directory: $PathValue"
    }
  } else {
    New-Item -ItemType Directory -Path $normalized -Force | Out-Null
  }

  return (Resolve-Path -LiteralPath $normalized).Path
}

function Test-PathContainsOrEquals([string]$Left, [string]$Right) {
  $leftNorm = Normalize-ComparablePath $Left
  $rightNorm = Normalize-ComparablePath $Right
  return $leftNorm.Equals($rightNorm, [System.StringComparison]::OrdinalIgnoreCase) -or
    $leftNorm.StartsWith($rightNorm + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)
}

function Assert-TargetSafe([string]$SourceDir, [string]$TargetDir) {
  if ((Test-PathContainsOrEquals $TargetDir $SourceDir) -or (Test-PathContainsOrEquals $SourceDir $TargetDir)) {
    Fail "source and target must not contain each other: source=$SourceDir target=$TargetDir"
  }
}

function Test-IsLink($Item) {
  return (($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)
}

function Get-LinkTargetPath($Item) {
  if (-not (Test-IsLink $Item)) {
    return $null
  }

  $rawTarget = @($Item.Target)[0]
  if ([string]::IsNullOrWhiteSpace($rawTarget)) {
    return $null
  }

  if ([System.IO.Path]::IsPathRooted($rawTarget)) {
    return [System.IO.Path]::GetFullPath($rawTarget)
  }

  return [System.IO.Path]::GetFullPath((Join-Path $Item.DirectoryName $rawTarget))
}

function Remove-PathEntry([string]$PathValue, [bool]$DryRun) {
  if ($DryRun) {
    Write-DryRun "remove `"$PathValue`""
    return
  }

  if (Test-Path -LiteralPath $PathValue) {
    Remove-Item -LiteralPath $PathValue -Force -Recurse
  }
}

function Create-Symlink([string]$SourcePath, [string]$DestinationPath, [bool]$DryRun) {
  if ($DryRun) {
    Write-DryRun "mklink /D `"$DestinationPath`" `"$SourcePath`" (fallback: mklink /J)"
    return
  }

  try {
    New-Item -ItemType SymbolicLink -Path $DestinationPath -Target $SourcePath -Force | Out-Null
    return
  } catch {
    $message = $_.Exception.Message
    Write-Warning "symbolic link failed for `"$DestinationPath`"; falling back to junction. reason: $message"
  }

  New-Item -ItemType Junction -Path $DestinationPath -Target $SourcePath -Force | Out-Null
}

function Get-SourceSkillDirectories([string]$SourceDir) {
  if (Test-Path -LiteralPath (Join-Path $SourceDir 'SKILL.md') -PathType Leaf) {
    return @((Get-Item -LiteralPath $SourceDir -Force))
  }

  return @(Get-ChildItem -LiteralPath $SourceDir -Directory -Force | Where-Object {
    $_.Name -notin @('.git', '.DS_Store', '.system') -and
    (Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf)
  })
}

function Test-IsSingleSkillSource([string]$SourceDir) {
  return (Test-Path -LiteralPath (Join-Path $SourceDir 'SKILL.md') -PathType Leaf)
}

function Sync-CopiedDirectory([string]$SourcePath, [string]$DestinationPath, [bool]$DryRun) {
  $robocopyArgs = @(
    $SourcePath,
    $DestinationPath,
    '/MIR',
    '/R:0',
    '/W:0',
    '/NFL',
    '/NDL',
    '/NJH',
    '/NJS',
    '/NP'
  )

  if ($DryRun) {
    Write-DryRun "robocopy `"$SourcePath`" `"$DestinationPath`" /MIR /R:0 /W:0 /NFL /NDL /NJH /NJS /NP"
    return
  }

  & robocopy @robocopyArgs | Out-Null
  $exitCode = $LASTEXITCODE
  if ($exitCode -ge 8) {
    Fail "robocopy failed: source=$SourcePath target=$DestinationPath exitCode=$exitCode"
  }
}

function Resolve-SyncMode(
  [string]$ExplicitMode,
  [string]$AI,
  [string]$ProjectDir,
  [string]$TargetDir,
  [bool]$UseGlobal,
  [System.Collections.Generic.List[string]]$Notices
) {
  if ($ExplicitMode) {
    if ($ExplicitMode -notin @('auto', 'link', 'copy')) {
      Fail "unsupported --mode value: $ExplicitMode"
    }

    if ($ExplicitMode -ne 'auto') {
      return $ExplicitMode
    }
  }

  if ($ProjectDir -and $AI -eq 'codex') {
    $Notices.Add('notice: codex project sync defaults to copy mode so the UI can read local skill files directly')
    return 'copy'
  }

  return 'link'
}

function Resolve-Targets([string]$AI, [string]$ProjectDir, [string]$TargetDir, [bool]$UseGlobal, [System.Collections.Generic.List[string]]$Notices) {
  $targets = [System.Collections.Generic.List[string]]::new()

  if ($TargetDir) {
    $targets.Add($TargetDir)
    return $targets
  }

  if ($UseGlobal) {
    switch ($AI) {
      'codex' { $targets.Add('~/.agents/skills') }
      'claude' { $targets.Add('~/.claude/skills') }
      'cursor' { $targets.Add('~/.cursor/skills') }
      'antigravity' { $targets.Add('~/.gemini/antigravity/skills') }
      default { Fail "unsupported ai: $AI" }
    }
    return $targets
  }

  switch ($AI) {
    'codex' {
      $targets.Add((Join-Path $ProjectDir '.agents\skills'))
    }
    'claude' {
      $targets.Add((Join-Path $ProjectDir '.claude\skills'))
    }
    'cursor' {
      $targets.Add((Join-Path $ProjectDir '.cursor\skills'))
      $targets.Add((Join-Path $ProjectDir '.agents\skills'))
    }
    'antigravity' {
      $legacyPath = Join-Path $ProjectDir '.agent\skills'
      $modernPath = Join-Path $ProjectDir '.agents\skills'
      if ((Test-Path -LiteralPath $legacyPath -PathType Container) -and -not (Test-Path -LiteralPath $modernPath)) {
        $targets.Add($legacyPath)
        $Notices.Add("notice: detected Antigravity legacy path $legacyPath; syncing there")
      } else {
        $targets.Add($modernPath)
        if (Test-Path -LiteralPath $legacyPath -PathType Container) {
          $Notices.Add("notice: legacy Antigravity path also exists at $legacyPath but is not synced")
        }
      }
    }
    default {
      Fail "unsupported ai: $AI"
    }
  }

  return $targets
}

function Sync-OneTarget(
  [string]$SourceDir,
  [string]$TargetDir,
  [string]$Mode,
  [bool]$Force,
  [bool]$Prune,
  [bool]$DryRun
) {
  $synced = 0
  $skipped = 0
  $removed = 0
  $prunedPaths = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
  $sourceSkills = @(Get-SourceSkillDirectories $SourceDir)
  $expectedSkillNames = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)

  foreach ($skill in $sourceSkills) {
    $null = $expectedSkillNames.Add($skill.Name)
  }

  Write-Host "target: $TargetDir"

  if ($Prune -and (Test-Path -LiteralPath $TargetDir -PathType Container)) {
    foreach ($item in (Get-ChildItem -LiteralPath $TargetDir -Force)) {
      $name = $item.Name
      if ($name -in @('.git', '.DS_Store')) {
        continue
      }

      $shouldPrune = $false
      if ($name -eq '.system') {
        $shouldPrune = $true
      } elseif (-not $expectedSkillNames.Contains($name)) {
        $shouldPrune = $true
      } elseif ($Mode -eq 'link') {
        if (-not (Test-IsLink $item)) {
          continue
        }

        $expectedSource = Join-Path $SourceDir $name
        $currentTarget = Get-LinkTargetPath $item
        if (-not $currentTarget) {
          $shouldPrune = $true
        } elseif (-not (Normalize-ComparablePath $currentTarget).Equals((Normalize-ComparablePath $expectedSource), [System.StringComparison]::OrdinalIgnoreCase)) {
          $shouldPrune = $true
        }
      }

      if ($shouldPrune) {
        Remove-PathEntry $item.FullName $DryRun
        $null = $prunedPaths.Add((Normalize-ComparablePath $item.FullName))
        Write-Host "prune: removed stale entry $($item.FullName)"
        $removed++
      }
    }
  }

  foreach ($item in $sourceSkills) {
    $src = $item.FullName
    $dst = Join-Path $TargetDir $item.Name
    $prunedInPass = $prunedPaths.Contains((Normalize-ComparablePath $dst))
    $destinationExists = (-not $prunedInPass) -and (Test-Path -LiteralPath $dst)

    if ($Mode -eq 'copy') {
      if ($destinationExists) {
        $destinationItem = Get-Item -LiteralPath $dst -Force
        $isLink = Test-IsLink $destinationItem

        if ($isLink) {
          Remove-PathEntry $dst $DryRun
          $destinationExists = $false
          Write-Host "replace-link: $dst -> real directory mirror"
        } elseif (-not $destinationItem.PSIsContainer) {
          if ($Force) {
            Remove-PathEntry $dst $DryRun
            $destinationExists = $false
            Write-Host "replace-file: $dst -> real directory mirror"
          } else {
            Write-Host "skip: $dst exists as a file (use --force to replace)"
            $skipped++
            continue
          }
        }
      }

      Sync-CopiedDirectory $src $dst $DryRun
      if ($destinationExists) {
        Write-Host "mirror: $dst <= $src"
      } else {
        Write-Host "copy: $dst <= $src"
      }
      $synced++
      continue
    }

    if ($destinationExists) {
      $destinationItem = Get-Item -LiteralPath $dst -Force
      $isLink = Test-IsLink $destinationItem

      if ($isLink) {
        $currentTarget = Get-LinkTargetPath $destinationItem
        if ($currentTarget -and (Normalize-ComparablePath $currentTarget).Equals((Normalize-ComparablePath $src), [System.StringComparison]::OrdinalIgnoreCase)) {
          Write-Host "skip: $($item.Name) already linked"
          $skipped++
          continue
        }

        if ($Force) {
          Remove-PathEntry $dst $DryRun
          Create-Symlink $src $dst $DryRun
          Write-Host "relink: $dst -> $src"
          $synced++
        } else {
          if ($currentTarget) {
            Write-Host "skip: $dst is symlink to $currentTarget (use --force to replace)"
          } else {
            Write-Host "skip: $dst is a link with an unreadable target (use --force to replace)"
          }
          $skipped++
        }
        continue
      }

      if ($Force) {
        Remove-PathEntry $dst $DryRun
        Create-Symlink $src $dst $DryRun
        Write-Host "replace: $dst -> $src"
        $synced++
      } else {
        Write-Host "skip: $dst exists (use --force to replace)"
        $skipped++
      }
      continue
    }

    Create-Symlink $src $dst $DryRun
    Write-Host "link: $dst -> $src"
    $synced++
  }

  Write-Host "done: target=$TargetDir mode=$Mode synced=$synced skipped=$skipped pruned=$removed"
}

$AI = ''
$SourceDir = (Get-Location).Path
$ProjectDir = ''
$TargetDir = ''
$Mode = ''
$UseGlobal = $false
$Force = $false
$Prune = $false
$DryRun = $false

$argsList = [System.Collections.Generic.List[string]]::new()
$args | ForEach-Object { $argsList.Add($_) }

for ($i = 0; $i -lt $argsList.Count; $i++) {
  $arg = $argsList[$i]

  switch -Regex ($arg) {
    '^-a$|^--ai$' {
      if ($i + 1 -ge $argsList.Count) { Fail 'missing value for --ai' }
      $AI = $argsList[++$i]
      continue
    }
    '^--project$' {
      if ($i + 1 -ge $argsList.Count) { Fail 'missing value for --project' }
      $ProjectDir = $argsList[++$i]
      continue
    }
    '^-g$|^--global$' {
      $UseGlobal = $true
      continue
    }
    '^-t$|^--target$' {
      if ($i + 1 -ge $argsList.Count) { Fail 'missing value for --target' }
      $TargetDir = $argsList[++$i]
      continue
    }
    '^-s$|^--source$' {
      if ($i + 1 -ge $argsList.Count) { Fail 'missing value for --source' }
      $SourceDir = $argsList[++$i]
      continue
    }
    '^-m$|^--mode$' {
      if ($i + 1 -ge $argsList.Count) { Fail 'missing value for --mode' }
      $Mode = $argsList[++$i].ToLowerInvariant()
      continue
    }
    '^-f$|^--force$' {
      $Force = $true
      continue
    }
    '^-p$|^--prune$' {
      $Prune = $true
      continue
    }
    '^-n$|^--dry-run$' {
      $DryRun = $true
      continue
    }
    '^-h$|^--help$' {
      Show-Usage
      exit 0
    }
    default {
      Fail "unknown argument: $arg"
    }
  }
}

if (-not $AI) {
  Fail '--ai is required'
}

if ($AI -notin @('codex', 'claude', 'cursor', 'antigravity')) {
  Fail "unsupported --ai value: $AI"
}

$modeCount = 0
if ($ProjectDir) { $modeCount++ }
if ($UseGlobal) { $modeCount++ }
if ($TargetDir) { $modeCount++ }
if ($modeCount -ne 1) {
  Fail 'exactly one of --project, --global, or --target is required'
}

$SourceDir = Get-ExistingDirectoryPath $SourceDir
if ($ProjectDir) {
  $ProjectDir = Get-ExistingDirectoryPath $ProjectDir
}

$notices = [System.Collections.Generic.List[string]]::new()
$isSingleSkillSource = Test-IsSingleSkillSource $SourceDir
$effectiveMode = Resolve-SyncMode $Mode $AI $ProjectDir $TargetDir $UseGlobal $notices
$resolvedTargets = Resolve-Targets $AI $ProjectDir $TargetDir $UseGlobal $notices
$normalizedTargets = [System.Collections.Generic.List[string]]::new()

if ($isSingleSkillSource -and $effectiveMode -ne 'copy') {
  $notices.Add("notice: source points to a single skill directory; if you want a real copied folder in the target, add --mode copy")
}

foreach ($target in $resolvedTargets) {
  $normalizedTarget = Ensure-TargetDirectory $target $DryRun
  Assert-TargetSafe $SourceDir $normalizedTarget
  $normalizedTargets.Add($normalizedTarget)
}

foreach ($notice in $notices) {
  Write-Host $notice
}

Write-Host "source: $SourceDir"
Write-Host "ai: $AI"
Write-Host "mode: $effectiveMode"

foreach ($target in $normalizedTargets) {
  Sync-OneTarget -SourceDir $SourceDir -TargetDir $target -Mode $effectiveMode -Force:$Force -Prune:$Prune -DryRun:$DryRun
}
