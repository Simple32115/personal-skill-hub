@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%sync-skills-link.ps1" %*
exit /b %ERRORLEVEL%

goto :eof

set /a TARGET_COUNT=0
set /a NOTICE_COUNT=0
set /a NORMALIZED_TARGET_COUNT=0

if "%~1"=="" goto parse_done

:parse_args
if "%~1"=="" goto parse_done

if /I "%~1"=="-a" (
  if "%~2"=="" (
    call :Fail missing value for --ai
    exit /b 1
  )
  set "AI=%~2"
  shift
  shift
  goto parse_args
)
if /I "%~1"=="--ai" (
  if "%~2"=="" (
    call :Fail missing value for --ai
    exit /b 1
  )
  set "AI=%~2"
  shift
  shift
  goto parse_args
)
if /I "%~1"=="--project" (
  if "%~2"=="" (
    call :Fail missing value for --project
    exit /b 1
  )
  set "PROJECT_DIR=%~2"
  shift
  shift
  goto parse_args
)
if /I "%~1"=="-g" (
  set "USE_GLOBAL=1"
  shift
  goto parse_args
)
if /I "%~1"=="--global" (
  set "USE_GLOBAL=1"
  shift
  goto parse_args
)
if /I "%~1"=="-t" (
  if "%~2"=="" (
    call :Fail missing value for --target
    exit /b 1
  )
  set "TARGET_DIR=%~2"
  shift
  shift
  goto parse_args
)
if /I "%~1"=="--target" (
  if "%~2"=="" (
    call :Fail missing value for --target
    exit /b 1
  )
  set "TARGET_DIR=%~2"
  shift
  shift
  goto parse_args
)
if /I "%~1"=="-s" (
  if "%~2"=="" (
    call :Fail missing value for --source
    exit /b 1
  )
  set "SOURCE_DIR=%~2"
  shift
  shift
  goto parse_args
)
if /I "%~1"=="--source" (
  if "%~2"=="" (
    call :Fail missing value for --source
    exit /b 1
  )
  set "SOURCE_DIR=%~2"
  shift
  shift
  goto parse_args
)
if /I "%~1"=="-f" (
  set "FORCE=1"
  shift
  goto parse_args
)
if /I "%~1"=="--force" (
  set "FORCE=1"
  shift
  goto parse_args
)
if /I "%~1"=="-p" (
  set "PRUNE=1"
  shift
  goto parse_args
)
if /I "%~1"=="--prune" (
  set "PRUNE=1"
  shift
  goto parse_args
)
if /I "%~1"=="-n" (
  set "DRY_RUN=1"
  shift
  goto parse_args
)
if /I "%~1"=="--dry-run" (
  set "DRY_RUN=1"
  shift
  goto parse_args
)
if /I "%~1"=="-h" (
  call :Usage
  exit /b 0
)
if /I "%~1"=="--help" (
  call :Usage
  exit /b 0
)

call :Fail unknown argument: %~1
exit /b 1

:parse_done
if not defined AI (
  call :Fail --ai is required
  exit /b 1
)
if /I not "%AI%"=="codex" if /I not "%AI%"=="claude" if /I not "%AI%"=="cursor" if /I not "%AI%"=="antigravity" (
  call :Fail unsupported --ai value: %AI%
  exit /b 1
)

set /a MODE_COUNT=0
if defined PROJECT_DIR set /a MODE_COUNT+=1
if "%USE_GLOBAL%"=="1" set /a MODE_COUNT+=1
if defined TARGET_DIR set /a MODE_COUNT+=1
if not "%MODE_COUNT%"=="1" (
  call :Fail exactly one of --project, --global, or --target is required
  exit /b 1
)

call :AbsExistingDir "%SOURCE_DIR%" SOURCE_DIR
if errorlevel 1 exit /b 1
call :Trace source resolved to %SOURCE_DIR%
if defined PROJECT_DIR (
  call :AbsExistingDir "%PROJECT_DIR%" PROJECT_DIR
  if errorlevel 1 exit /b 1
)
if defined PROJECT_DIR call :Trace project resolved to %PROJECT_DIR%

call :ResolveTargets
if errorlevel 1 exit /b 1
call :Trace resolved %TARGET_COUNT% target(s)

for /L %%I in (1,1,!TARGET_COUNT!) do (
  call :Trace normalizing target !RESOLVED_TARGET[%%I]!
  call :EnsureTargetDir "!RESOLVED_TARGET[%%I]!" NORMALIZED_TARGET
  if errorlevel 1 exit /b 1
  call :Trace normalized target !NORMALIZED_TARGET!
  call :AssertTargetSafe "!NORMALIZED_TARGET!"
  if errorlevel 1 exit /b 1
  set /a NORMALIZED_TARGET_COUNT+=1
  set "NORMALIZED_TARGET[!NORMALIZED_TARGET_COUNT!]=!NORMALIZED_TARGET!"
)

for /L %%I in (1,1,!NOTICE_COUNT!) do (
  echo !NOTICE[%%I]!
)

echo source: %SOURCE_DIR%
echo ai: %AI%
for /L %%I in (1,1,!NORMALIZED_TARGET_COUNT!) do (
  call :SyncOneTarget "!NORMALIZED_TARGET[%%I]!"
  if errorlevel 1 exit /b 1
)

exit /b 0

:Usage
echo Usage:
echo   sync-skills-link.cmd --ai ^<name^> (--project ^<project_dir^> ^| --global ^| --target ^<skills_dir^>) [options]
echo.
echo Description:
echo   AI-aware skill sync by symlink. It links first-level directories from source to
echo   one or more resolved target skill directories, hiding vendor-specific paths.
echo.
echo Options:
echo   -a, --ai ^<name^>       AI tool: codex ^| claude ^| cursor ^| antigravity
echo       --project ^<dir^>   Project root. The script resolves the skills directory from --ai.
echo   -g, --global          Use the global skills directory for the selected AI.
echo   -t, --target ^<dir^>    Use an explicit skills directory and skip AI path resolution.
echo   -s, --source ^<dir^>    Source skills directory (default: current directory)
echo   -f, --force           Replace existing files/directories/symlinks at target
echo   -p, --prune           Remove stale links in target not present in source
echo   -n, --dry-run         Print actions without making changes
echo   -h, --help            Show this help
echo.
echo Resolved target directories:
echo   codex
echo     project -^> ^<project^>\.agents\skills
echo     global  -^> %%USERPROFILE%%\.agents\skills
echo.
echo   claude
echo     project -^> ^<project^>\.claude\skills
echo     global  -^> %%USERPROFILE%%\.claude\skills
echo.
echo   cursor
echo     project -^> ^<project^>\.cursor\skills and ^<project^>\.agents\skills
echo     global  -^> %%USERPROFILE%%\.cursor\skills
echo.
echo   antigravity
echo     project -^> ^<project^>\.agents\skills
echo                If legacy ^<project^>\.agent\skills exists and .agents\skills does not,
echo                sync to the legacy path instead.
echo     global  -^> %%USERPROFILE%%\.gemini\antigravity\skills
echo.
echo Examples:
echo   sync-skills-link.cmd --ai codex --project C:\path\to\repo
echo   sync-skills-link.cmd --ai claude --global
echo   sync-skills-link.cmd --ai cursor --project C:\path\to\repo -f
echo   sync-skills-link.cmd --ai antigravity --target C:\custom\skills\dir -p -n
echo.
echo Note:
echo   mklink /D requires Administrator privileges or Windows Developer Mode.
exit /b 0

:Fail
>&2 echo Error: %*
exit /b 1

:Trace
if defined DEBUG_SYNC echo [debug] %*
exit /b 0

:ExpandPath
set "_EXPANDED=%~1"
if "%_EXPANDED%"=="~" set "_EXPANDED=%USERPROFILE%"
if "%_EXPANDED:~0,2%"=="~\" set "_EXPANDED=%USERPROFILE%%_EXPANDED:~1%"
if "%_EXPANDED:~0,2%"=="~/" set "_EXPANDED=%USERPROFILE%%_EXPANDED:~1%"
set "%~2=%_EXPANDED%"
exit /b 0

:AbsExistingDir
call :Trace AbsExistingDir input=%~1
call :ExpandPath "%~1" _PATH_INPUT
if errorlevel 1 exit /b 1
call :Trace AbsExistingDir expanded=%_PATH_INPUT%
pushd "%_PATH_INPUT%" >nul 2>nul
if errorlevel 1 (
  call :Fail directory not found: %~1
  exit /b 1
)
set "_PATH_RESULT=%CD%"
popd >nul
call :Trace AbsExistingDir resolved=%_PATH_RESULT%
if not defined _PATH_RESULT (
  call :Fail unable to resolve directory: %~1
  exit /b 1
)
set "%~2=%_PATH_RESULT%"
set "_PATH_INPUT="
set "_PATH_RESULT="
exit /b 0

:AbsDirAllowMissing
call :ExpandPath "%~1" _PATH_INPUT
if errorlevel 1 exit /b 1
set "_PATH_TMP=%TEMP%\sync-skills-link-%RANDOM%-%RANDOM%.tmp"
set "PS_PATH=%_PATH_INPUT%"
powershell -NoProfile -Command "[System.IO.File]::WriteAllText($env:_PATH_TMP, [System.IO.Path]::GetFullPath($env:PS_PATH))" >nul 2>nul
if errorlevel 1 (
  if exist "%_PATH_TMP%" del /F /Q "%_PATH_TMP%" >nul 2>nul
  set "_PATH_TMP="
  set "PS_PATH="
  call :Fail unable to normalize path: %~1
  exit /b 1
)
if exist "%_PATH_TMP%" set /p _PATH_RESULT=<"%_PATH_TMP%"
if exist "%_PATH_TMP%" del /F /Q "%_PATH_TMP%" >nul 2>nul
if not defined _PATH_RESULT (
  call :Fail unable to normalize path: %~1
  exit /b 1
)
set "%~2=%_PATH_RESULT%"
set "_PATH_INPUT="
set "_PATH_TMP="
set "_PATH_RESULT="
set "PS_PATH="
exit /b 0

:EnsureTargetDir
if "%DRY_RUN%"=="1" (
  call :AbsDirAllowMissing "%~1" _ENSURE_RESULT
  if errorlevel 1 exit /b 1
  echo [dry-run] mkdir "!_ENSURE_RESULT!"
  set "%~2=!_ENSURE_RESULT!"
  set "_ENSURE_RESULT="
  exit /b 0
)

call :ExpandPath "%~1" _ENSURE_INPUT
if errorlevel 1 exit /b 1
if exist "!_ENSURE_INPUT!" if not exist "!_ENSURE_INPUT!\NUL" (
  call :Fail target exists and is not a directory: %~1
  exit /b 1
)
if not exist "!_ENSURE_INPUT!\NUL" mkdir "!_ENSURE_INPUT!" || (call :Fail failed to create target directory: %~1 & exit /b 1)
call :AbsExistingDir "!_ENSURE_INPUT!" _ENSURE_RESULT
if errorlevel 1 exit /b 1
set "%~2=!_ENSURE_RESULT!"
set "_ENSURE_INPUT="
set "_ENSURE_RESULT="
exit /b 0

:AddResolvedTarget
set /a TARGET_COUNT+=1
set "RESOLVED_TARGET[%TARGET_COUNT%]=%~1"
exit /b 0

:AddNotice
set /a NOTICE_COUNT+=1
set "NOTICE[%NOTICE_COUNT%]=%*"
exit /b 0

:ResolveTargets
if defined TARGET_DIR (
  call :AddResolvedTarget "%TARGET_DIR%"
  exit /b 0
)

if "%USE_GLOBAL%"=="1" (
  if /I "%AI%"=="codex" call :AddResolvedTarget "~/.agents/skills" & exit /b 0
  if /I "%AI%"=="claude" call :AddResolvedTarget "~/.claude/skills" & exit /b 0
  if /I "%AI%"=="cursor" call :AddResolvedTarget "~/.cursor/skills" & exit /b 0
  if /I "%AI%"=="antigravity" call :AddResolvedTarget "~/.gemini/antigravity/skills" & exit /b 0
  call :Fail unsupported ai: %AI%
  exit /b 1
)

if /I "%AI%"=="codex" call :AddResolvedTarget "%PROJECT_DIR%\.agents\skills" & exit /b 0
if /I "%AI%"=="claude" call :AddResolvedTarget "%PROJECT_DIR%\.claude\skills" & exit /b 0
if /I "%AI%"=="cursor" (
  call :AddResolvedTarget "%PROJECT_DIR%\.cursor\skills"
  call :AddResolvedTarget "%PROJECT_DIR%\.agents\skills"
  exit /b 0
)
if /I "%AI%"=="antigravity" (
  set "LEGACY_PATH=%PROJECT_DIR%\.agent\skills"
  set "MODERN_PATH=%PROJECT_DIR%\.agents\skills"
  if exist "!LEGACY_PATH!\NUL" if not exist "!MODERN_PATH!" (
    call :AddResolvedTarget "!LEGACY_PATH!"
    call :AddNotice notice: detected Antigravity legacy path !LEGACY_PATH!; syncing there
  ) else (
    call :AddResolvedTarget "!MODERN_PATH!"
    if exist "!LEGACY_PATH!\NUL" call :AddNotice notice: legacy Antigravity path also exists at !LEGACY_PATH! but is not synced
  )
  set "LEGACY_PATH="
  set "MODERN_PATH="
  exit /b 0
)

call :Fail unsupported ai: %AI%
exit /b 1

:AssertTargetSafe
call :PathContainsOrEquals "%~1" "%SOURCE_DIR%" _SAFE_CHECK
if "!_SAFE_CHECK!"=="1" (
  call :Fail source and target must not contain each other: source=%SOURCE_DIR% target=%~1
  exit /b 1
)
call :PathContainsOrEquals "%SOURCE_DIR%" "%~1" _SAFE_CHECK
if "!_SAFE_CHECK!"=="1" (
  call :Fail source and target must not contain each other: source=%SOURCE_DIR% target=%~1
  exit /b 1
)
set "_SAFE_CHECK="
exit /b 0

:PathContainsOrEquals
set "LEFT_PATH=%~1"
set "RIGHT_PATH=%~2"
powershell -NoProfile -Command "$left=[System.IO.Path]::GetFullPath($env:LEFT_PATH).TrimEnd('\'); $right=[System.IO.Path]::GetFullPath($env:RIGHT_PATH).TrimEnd('\'); if($left.Equals($right, [System.StringComparison]::OrdinalIgnoreCase) -or $left.StartsWith($right + '\', [System.StringComparison]::OrdinalIgnoreCase)){ exit 0 } else { exit 1 }" >nul 2>nul
if errorlevel 1 (
  set "%~3=0"
) else (
  set "%~3=1"
)
set "LEFT_PATH="
set "RIGHT_PATH="
exit /b 0

:PathsEqual
set "LEFT_PATH=%~1"
set "RIGHT_PATH=%~2"
powershell -NoProfile -Command "$left=[System.IO.Path]::GetFullPath($env:LEFT_PATH).TrimEnd('\'); $right=[System.IO.Path]::GetFullPath($env:RIGHT_PATH).TrimEnd('\'); if($left.Equals($right, [System.StringComparison]::OrdinalIgnoreCase)){ exit 0 } else { exit 1 }" >nul 2>nul
if errorlevel 1 (
  set "%~3=0"
) else (
  set "%~3=1"
)
set "LEFT_PATH="
set "RIGHT_PATH="
exit /b 0

:IsLink
set "PS_PATH=%~1"
powershell -NoProfile -Command "$item=Get-Item -LiteralPath $env:PS_PATH -Force -ErrorAction SilentlyContinue; if($null -ne $item -and (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0)){ exit 0 } else { exit 1 }" >nul 2>nul
if errorlevel 1 (
  set "%~2=0"
) else (
  set "%~2=1"
)
set "PS_PATH="
exit /b 0

:PathExistsOrLink
if not exist "%~dp1" (
  set "%~2=0"
  set "_PATH_EXISTS_LINK="
  exit /b 0
)
if exist "%~1" (
  set "%~2=1"
) else (
  call :IsLink "%~1" _PATH_EXISTS_LINK
  if "!_PATH_EXISTS_LINK!"=="1" (
    set "%~2=1"
  ) else (
    set "%~2=0"
  )
)
set "_PATH_EXISTS_LINK="
exit /b 0

:GetLinkTarget
set "PS_PATH=%~1"
set "_LINK_TMP=%TEMP%\sync-skills-link-%RANDOM%-%RANDOM%.tmp"
powershell -NoProfile -Command "$item=Get-Item -LiteralPath $env:PS_PATH -Force -ErrorAction Stop; $target=@($item.Target)[0]; if($null -eq $target -or $target -eq ''){ exit 1 }; $parent=Split-Path -Parent $env:PS_PATH; $full=[System.IO.Path]::GetFullPath((Join-Path $parent $target)); [System.IO.File]::WriteAllText($env:_LINK_TMP, $full)" >nul 2>nul
if errorlevel 1 (
  set "PS_PATH="
  if exist "%_LINK_TMP%" del /F /Q "%_LINK_TMP%" >nul 2>nul
  set "_LINK_TMP="
  exit /b 1
)
if exist "%_LINK_TMP%" set /p _LINK_TARGET=<"%_LINK_TMP%"
if exist "%_LINK_TMP%" del /F /Q "%_LINK_TMP%" >nul 2>nul
if not defined _LINK_TARGET (
  set "PS_PATH="
  set "_LINK_TMP="
  exit /b 1
)
set "%~2=%_LINK_TARGET%"
set "_LINK_TARGET="
set "_LINK_TMP="
set "PS_PATH="
exit /b 0

:DeletePath
call :IsLink "%~1" _DELETE_IS_LINK
if "!_DELETE_IS_LINK!"=="1" (
  if "%DRY_RUN%"=="1" (
    echo [dry-run] rmdir "%~1"
    set "_DELETE_IS_LINK="
    exit /b 0
  )
  rmdir "%~1" >nul 2>nul || (call :Fail failed to delete link: %~1 & exit /b 1)
  set "_DELETE_IS_LINK="
  exit /b 0
)

if exist "%~1\NUL" (
  if "%DRY_RUN%"=="1" (
    echo [dry-run] rmdir /S /Q "%~1"
    set "_DELETE_IS_LINK="
    exit /b 0
  )
  rmdir /S /Q "%~1" >nul 2>nul || (call :Fail failed to delete directory: %~1 & exit /b 1)
  set "_DELETE_IS_LINK="
  exit /b 0
)

if exist "%~1" (
  if "%DRY_RUN%"=="1" (
    echo [dry-run] del /F /Q "%~1"
    set "_DELETE_IS_LINK="
    exit /b 0
  )
  del /F /Q "%~1" >nul 2>nul || (call :Fail failed to delete file: %~1 & exit /b 1)
)

set "_DELETE_IS_LINK="
exit /b 0

:CreateLink
call :Trace CreateLink dry=%DRY_RUN% dst=%~2
if "%DRY_RUN%"=="1" (
  echo [dry-run] mklink /D "%~2" "%~1"
) else (
  call :Trace CreateLink real branch %~2
  cmd /c mklink /D "%~2" "%~1" >nul || (call :Fail failed to create symlink: %~2 -> %~1 & exit /b 1)
)
exit /b 0

:WasPruned
set "%~2=0"
for /L %%I in (1,1,!SYNC_PRUNED_COUNT!) do (
  if /I "!SYNC_PRUNED[%%I]!"=="%~1" set "%~2=1"
)
exit /b 0

:SyncOneTarget
set "CURRENT_TARGET=%~1"
set /a LINKED=0
set /a SKIPPED=0
set /a REMOVED=0
set /a SYNC_PRUNED_COUNT=0

echo target: %~1

if "%PRUNE%"=="1" (
  for /f "usebackq delims=" %%N in (`dir /A:L /B "%CURRENT_TARGET%" 2^>nul`) do (
    set "ENTRY_NAME=%%N"
    set "ENTRY_PATH=%CURRENT_TARGET%\%%N"
    set "SHOULD_PRUNE=0"

    if /I not "!ENTRY_NAME!"==".git" if /I not "!ENTRY_NAME!"==".DS_Store" (
      if /I "!ENTRY_NAME!"==".system" (
        set "SHOULD_PRUNE=1"
      ) else (
        set "EXPECTED_SRC=%SOURCE_DIR%\!ENTRY_NAME!"
        if not exist "!EXPECTED_SRC!\SKILL.md" (
          set "SHOULD_PRUNE=1"
        ) else (
          call :GetLinkTarget "!ENTRY_PATH!" CURRENT_LINK_TARGET
          if errorlevel 1 (
            set "SHOULD_PRUNE=1"
          ) else (
            call :PathsEqual "!CURRENT_LINK_TARGET!" "!EXPECTED_SRC!" SAME_LINK
            if "!SAME_LINK!"=="0" set "SHOULD_PRUNE=1"
          )
        )
      )

      if "!SHOULD_PRUNE!"=="1" (
        call :DeletePath "!ENTRY_PATH!"
        if errorlevel 1 exit /b 1
        set /a SYNC_PRUNED_COUNT+=1
        set "SYNC_PRUNED[!SYNC_PRUNED_COUNT!]=!ENTRY_PATH!"
        echo prune: removed stale link !ENTRY_PATH!
        set /a REMOVED+=1
      )
    )
  )
)

for /f "usebackq delims=" %%N in (`dir /A:D /B "%SOURCE_DIR%" 2^>nul`) do (
  set "ENTRY_NAME=%%N"

  if /I not "!ENTRY_NAME!"==".git" if /I not "!ENTRY_NAME!"==".DS_Store" if /I not "!ENTRY_NAME!"==".system" (
    set "SRC=%SOURCE_DIR%\!ENTRY_NAME!"
    if exist "!SRC!\SKILL.md" (
      set "DST=%CURRENT_TARGET%\!ENTRY_NAME!"
      call :WasPruned "!DST!" PRUNED_IN_PASS

      if "!PRUNED_IN_PASS!"=="0" (
        call :PathExistsOrLink "!DST!" DST_EXISTS
      ) else (
        set "DST_EXISTS=0"
      )

      if "!DST_EXISTS!"=="1" (
        call :IsLink "!DST!" DST_IS_LINK
        if "!DST_IS_LINK!"=="1" (
          call :GetLinkTarget "!DST!" CURRENT_LINK_TARGET
          if errorlevel 1 (
            if "%FORCE%"=="1" (
              call :DeletePath "!DST!"
              if errorlevel 1 exit /b 1
              if "%DRY_RUN%"=="1" (
                echo [dry-run] mklink /D "!DST!" "!SRC!"
              ) else (
                call :CreateLink "!SRC!" "!DST!"
                if errorlevel 1 exit /b 1
              )
              echo relink: !DST! -> !SRC!
              set /a LINKED+=1
            ) else (
              echo skip: !DST! is a link with an unreadable target ^(use --force to replace^)
              set /a SKIPPED+=1
            )
          ) else (
            call :PathsEqual "!CURRENT_LINK_TARGET!" "!SRC!" SAME_LINK
            if "!SAME_LINK!"=="1" (
              echo skip: !ENTRY_NAME! already linked
              set /a SKIPPED+=1
            ) else (
              if "%FORCE%"=="1" (
                call :DeletePath "!DST!"
                if errorlevel 1 exit /b 1
                if "%DRY_RUN%"=="1" (
                  echo [dry-run] mklink /D "!DST!" "!SRC!"
                ) else (
                  call :CreateLink "!SRC!" "!DST!"
                  if errorlevel 1 exit /b 1
                )
                echo relink: !DST! -> !SRC!
                set /a LINKED+=1
              ) else (
                echo skip: !DST! is symlink to !CURRENT_LINK_TARGET! ^(use --force to replace^)
                set /a SKIPPED+=1
              )
            )
          )
        ) else (
          if "%FORCE%"=="1" (
            call :DeletePath "!DST!"
            if errorlevel 1 exit /b 1
            if "%DRY_RUN%"=="1" (
              echo [dry-run] mklink /D "!DST!" "!SRC!"
            ) else (
              call :CreateLink "!SRC!" "!DST!"
              if errorlevel 1 exit /b 1
            )
            echo replace: !DST! -> !SRC!
            set /a LINKED+=1
          ) else (
            echo skip: !DST! exists ^(use --force to replace^)
            set /a SKIPPED+=1
          )
        )
      ) else (
        if "%DRY_RUN%"=="1" (
          echo [dry-run] mklink /D "!DST!" "!SRC!"
        ) else (
          call :CreateLink "!SRC!" "!DST!"
          if errorlevel 1 exit /b 1
        )
        echo link: !DST! -> !SRC!
        set /a LINKED+=1
      )
    )
  )
)

echo done: target=%CURRENT_TARGET% linked=%LINKED% skipped=%SKIPPED% pruned=%REMOVED%
exit /b 0
