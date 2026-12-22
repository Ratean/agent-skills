<#
.SYNOPSIS
Install the skills from github.com/Ratean/agent-skills and the third-party skills they use.

.DESCRIPTION
Uses the skills CLI (npx skills, needs Node.js) when npx is available. Without npx, or with -Target,
every source is cloned with git and its skill folders are copied into the target directory
(default: ~/.agents/skills, or ./.agents/skills with -Project).

.PARAMETER Skill
Install only these skills and what they need. Default: all skills.
.PARAMETER Agent
Install for these agents (skills CLI --agent: claude-code, codex, cursor, gemini-cli, ...).
Default: the agents the skills CLI detects.
.PARAMETER Project
Install into the current project instead of for your user.
.PARAMETER DepsOnly
Install only the third-party skills (when ours came from `npx skills add Ratean/agent-skills`).
.PARAMETER NoDeps
Do not install third-party skills.
.PARAMETER RequiredOnly
Skip third-party skills that are only optional.
.PARAMETER Target
Copy the skill folders into this directory with git instead of using the skills CLI.
.PARAMETER DryRun
Print what would run and change nothing.
.PARAMETER PrintData
Print the dependency data in use and exit (for maintainers).
.PARAMETER ForceIntoCheckout
Install even when the skills folder belongs to a checkout of this repository, overwriting its skills
with the published ones (for maintainers).

.EXAMPLE
powershell -ExecutionPolicy Bypass -File install.ps1 -Skill spec,code-review -DryRun
.EXAMPLE
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/Ratean/agent-skills/main/install.ps1))) -Agent claude-code
#>
[CmdletBinding()]
param(
    [string[]]$Skill = @(),
    [string[]]$Agent = @(),
    [switch]$Project,
    [switch]$DepsOnly,
    [switch]$NoDeps,
    [switch]$RequiredOnly,
    [string]$Target = '',
    [switch]$DryRun,
    [switch]$PrintData,
    [switch]$ForceIntoCheckout,
    [switch]$Help
)

$ErrorActionPreference = 'Stop'
# Run as a file (-File, & .\install.ps1) or as a script block (& ([scriptblock]::Create((irm ...)))). Only a
# file has a checkout around it and may `exit`; a script block must not end the caller's session.
$ScriptFile = if ($MyInvocation.MyCommand.CommandType -eq 'ExternalScript') { $MyInvocation.MyCommand.Path } else { $null }
$SkippedNames = @('.git', '__pycache__', '.DS_Store')

# BEGIN GENERATED DATA: python3 scripts/check-dependencies.py --fix rewrites this block from dependencies.json
$EmbeddedData = @'
{
  "repository": "Ratean/agent-skills",
  "skills": {
    "spec": { "requires": ["spec-shell"] },
    "spec-shell": { "requires": [] },
    "ticket-spec": { "requires": ["spec", "spec-shell"] },
    "code-review": { "requires": ["contract-and-schema-design", "java-kotlin-development", "spec-shell", "test"] },
    "investigation": { "requires": [] },
    "java-kotlin-development": { "requires": ["contract-and-schema-design", "investigation", "spec-shell"] },
    "test": { "requires": [] },
    "contract-and-schema-design": { "requires": ["investigation", "java-kotlin-development"] },
    "web-development": { "requires": ["spec-shell"] },
    "web-test": { "requires": [] },
    "web-code-review": { "requires": [] },
    "product-design": { "requires": ["spec-shell"] },
    "web-asset-generation": { "requires": [] },
    "kotlin-multiplatform-development": { "requires": ["spec-shell"] },
    "kotlin-multiplatform-test": { "requires": ["spec-shell"] },
    "mobile-code-review": { "requires": ["kotlin-multiplatform-development", "kotlin-multiplatform-test", "spec-shell"] },
    "mobile-asset-generation": { "requires": [] }
  },
  "dependencies": [
    {
      "name": "grilling",
      "repo": "mattpocock/skills",
      "path": "skills/productivity/grilling",
      "required_by": ["spec", "spec-shell"],
      "optional_for": []
    },
    {
      "name": "frontend-design",
      "repo": "anthropics/skills",
      "path": "skills/frontend-design",
      "required_by": [],
      "optional_for": ["web-development", "product-design"]
    },
    {
      "name": "playwright",
      "repo": "openai/skills",
      "path": "skills/.curated/playwright",
      "required_by": [],
      "optional_for": ["web-development", "product-design"]
    },
    {
      "name": "design-system-patterns",
      "repo": "wshobson/agents",
      "path": "plugins/ui-design/skills/design-system-patterns",
      "required_by": [],
      "optional_for": ["web-development"]
    },
    {
      "name": "interaction-design",
      "repo": "wshobson/agents",
      "path": "plugins/ui-design/skills/interaction-design",
      "required_by": [],
      "optional_for": ["web-development"]
    },
    {
      "name": "web-component-design",
      "repo": "wshobson/agents",
      "path": "plugins/ui-design/skills/web-component-design",
      "required_by": [],
      "optional_for": ["web-development"]
    },
    {
      "name": "web-design-guidelines",
      "repo": "vercel-labs/agent-skills",
      "path": "skills/web-design-guidelines",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "vercel-react-best-practices",
      "repo": "vercel-labs/agent-skills",
      "path": "skills/react-best-practices",
      "required_by": [],
      "optional_for": ["web-development"]
    },
    {
      "name": "vercel-composition-patterns",
      "repo": "vercel-labs/agent-skills",
      "path": "skills/composition-patterns",
      "required_by": [],
      "optional_for": ["web-development"]
    },
    {
      "name": "ios-design-guidelines",
      "repo": "ehmo/platform-design-skills",
      "path": "skills/ios",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "android-design-guidelines",
      "repo": "ehmo/platform-design-skills",
      "path": "skills/android",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "impeccable",
      "repo": "pbakaus/impeccable",
      "path": ".agents/skills/impeccable",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "ui-research",
      "repo": "emilkowalski/skills",
      "path": "skills/ui-research",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "break-ui",
      "repo": "emilkowalski/skills",
      "path": "skills/break-ui",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "emil-design-eng",
      "repo": "emilkowalski/skills",
      "path": "skills/emil-design-eng",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "mobile-design-ios",
      "repo": "ivan-magda/mobile-design-skills",
      "path": "plugin/skills/mobile-design-ios",
      "required_by": [],
      "optional_for": ["product-design"]
    },
    {
      "name": "mobile-design-android",
      "repo": "ivan-magda/mobile-design-skills",
      "path": "plugin/skills/mobile-design-android",
      "required_by": [],
      "optional_for": ["product-design"]
    }
  ]
}
'@
# END GENERATED DATA

function Stop-Install([string]$Message) {
    if ($ScriptFile) {
        Write-Host "install.ps1: $Message" -ForegroundColor Red
        exit 1
    }
    throw "install.ps1: $Message"
}

function Get-List($Value) {
    return @($Value | ForEach-Object { "$_" -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
}

function Invoke-Step([string]$Display, [string]$Exe, [string[]]$Arguments) {
    Write-Host ('+ ' + $Display + ' ' + ($Arguments -join ' '))
    if ($DryRun) { return $true }
    & $Exe @Arguments | Out-Host
    return ($LASTEXITCODE -eq 0)
}

function Test-DirectoryLink($Item) {
    return [bool]($Item.PSIsContainer -and ($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint))
}

# Delete a file or folder without following links: Remove-Item -Recurse in Windows PowerShell 5.1 can
# descend into a symbolic link or junction and delete what it points to.
function Remove-Tree([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force
    if (Test-DirectoryLink $item) {
        [System.IO.Directory]::Delete($item.FullName, $false)   # removes the link, never its target
    } elseif ($item.PSIsContainer) {
        foreach ($child in @(Get-ChildItem -LiteralPath $item.FullName -Force)) { Remove-Tree $child.FullName }
        [System.IO.Directory]::Delete($item.FullName, $false)
    } else {
        if ($item.Attributes -band [System.IO.FileAttributes]::ReadOnly) { $item.Attributes = 'Normal' }   # git objects
        [System.IO.File]::Delete($item.FullName)
    }
}

# Copy a folder without .git, caches and Finder files at any depth; links to folders are skipped.
function Copy-Tree([string]$Source, [string]$Destination) {
    New-Item -ItemType Directory -Path $Destination -Force | Out-Null
    foreach ($child in @(Get-ChildItem -LiteralPath $Source -Force)) {
        if ($SkippedNames -contains $child.Name) { continue }
        $to = Join-Path $Destination $child.Name
        if (Test-DirectoryLink $child) {
            Write-Warning "skipped the folder link $($child.FullName)"
        } elseif ($child.PSIsContainer) {
            Copy-Tree $child.FullName $to
        } else {
            Copy-Item -LiteralPath $child.FullName -Destination $to -Force
        }
    }
}

# The checkout of this repository whose skills folder $Directory is (it holds dependencies.json and
# install.ps1), or $null for an ordinary skills directory.
function Get-CheckoutOf([string]$Directory) {
    $full = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Directory).TrimEnd('\', '/')
    $item = Get-Item -LiteralPath $full -Force -ErrorAction SilentlyContinue
    if ($item -and $item.LinkType -and @($item.Target)[0]) {
        $full = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine((Split-Path -Parent $full), @($item.Target)[0])).TrimEnd('\', '/')
    }
    if ((Split-Path -Leaf $full) -ne 'skills') { return $null }
    $root = Split-Path -Parent $full
    if ((Test-Path -LiteralPath (Join-Path $root 'dependencies.json')) -and (Test-Path -LiteralPath (Join-Path $root 'install.ps1'))) {
        return (Get-Item -LiteralPath $root -Force).FullName.TrimEnd('\', '/')
    }
    return $null
}

# A real install must not replace the working tree of a checkout (a maintainer whose ~/.agents is this
# repository) with the published skills. Copying a checkout's skills onto themselves is harmless.
function Assert-NotCheckout([string]$Directory, [bool]$CopiesFromIt) {
    if ($DepsOnly) { return }   # third-party skills never share a folder name with ours
    $owner = Get-CheckoutOf $Directory
    if (-not $owner) { return }
    if ($CopiesFromIt -and $checkout -and ((Get-Item -LiteralPath $checkout -Force).FullName.TrimEnd('\', '/') -eq $owner)) { return }
    $source = if ($CopiesFromIt) { "the skills of $checkout" } else { "$ownRepo from GitHub" }
    $problem = "$Directory is the skills folder of the checkout $owner; installing would overwrite its working tree with $source"
    if ($ForceIntoCheckout) {
        Write-Warning "$problem (-ForceIntoCheckout given)"
    } elseif ($DryRun) {
        Write-Host "Dry run: a real run would refuse: $problem. Use -Target DIR, or -ForceIntoCheckout."
    } else {
        Stop-Install "refusing: $problem. Install elsewhere with -Target DIR (or -Project in another directory), or pass -ForceIntoCheckout to overwrite it."
    }
}

function Copy-SkillFolder([string]$Source, [string]$Destination, [string]$Label) {
    if ($DryRun) {
        Write-Host "+ copy $Label -> $Destination"
        return $true
    }
    if (-not (Test-Path -LiteralPath (Join-Path $Source 'SKILL.md'))) {
        Write-Warning "$Label has no SKILL.md; skipped"
        return $false
    }
    $sourceFull = (Get-Item -LiteralPath $Source -Force).FullName.TrimEnd('\', '/')
    if (Test-Path -LiteralPath $Destination) {
        $item = Get-Item -LiteralPath $Destination -Force
        $destinationFull = $item.FullName.TrimEnd('\', '/')
        $linkTarget = if ($item.LinkType) { @($item.Target)[0] } else { $null }
        if ($linkTarget) {
            $destinationFull = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine((Split-Path -Parent $item.FullName), $linkTarget)).TrimEnd('\', '/')
        }
        if ($destinationFull -eq $sourceFull) {
            Write-Host "= $Destination is the source itself; left as is"
            return $true
        }
        Remove-Tree $item.FullName
    }
    Copy-Tree $Source $Destination
    Write-Host "  copied $Label -> $Destination"
    return $true
}

function Write-AgentsNote([string]$Directory) {
    $resolve = { param($path) $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($path).TrimEnd('\', '/') }
    $userAgents = & $resolve (Join-Path (Join-Path $HOME '.agents') 'skills')
    $userClaude = & $resolve (Join-Path (Join-Path $HOME '.claude') 'skills')
    $full = & $resolve $Directory
    $leaf = (@($full -split '[\\/]') | Select-Object -Last 2) -join '/'
    if ($full -eq $userAgents) {
        Write-Host "Agents that read ${Directory}: Codex, Cline, Warp, Zed, Pi, Kimi Code CLI and Dexto."
        Write-Host "Claude Code reads ~/.claude/skills: run again with -Target ~/.claude/skills, or link the folders."
    } elseif ($full -eq $userClaude) {
        Write-Host "Claude Code reads $Directory."
    } elseif ($leaf -eq '.agents/skills') {
        Write-Host 'Project directory read by Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Amp, Cline and others.'
    } elseif ($leaf -eq '.claude/skills') {
        Write-Host 'Project directory read by Claude Code.'
    } else {
        Write-Host "Point your agent at $Directory, or copy or link the folders into the directory it reads."
    }
}

if ($Help) {
    Write-Host @'
Install the skills from github.com/Ratean/agent-skills and the third-party skills they use.

  -Skill NAME[,NAME]   Install only these skills and what they need. Default: all skills.
  -Agent NAME[,NAME]   Install for these agents (skills CLI --agent). Default: detected agents.
  -Project             Install into the current project instead of for your user.
  -DepsOnly            Install only the third-party skills.
  -NoDeps              Do not install third-party skills.
  -RequiredOnly        Skip third-party skills that are only optional.
  -Target DIR          Copy the skill folders into DIR with git instead of using the skills CLI.
  -DryRun              Print what would run and change nothing.
  -PrintData           Print the dependency data in use and exit (for maintainers).
  -ForceIntoCheckout   Install even into the skills folder of a checkout of this repository (for maintainers).
'@
    return
}

# A checkout's dependencies.json wins over the embedded copy.
$checkout = if ($ScriptFile) { Split-Path -Parent $ScriptFile } else { $null }
$localData = if ($checkout) { Join-Path $checkout 'dependencies.json' } else { $null }
if ($localData -and (Test-Path -LiteralPath $localData)) {
    $data = Get-Content -LiteralPath $localData -Raw -Encoding UTF8 | ConvertFrom-Json
} else {
    $data = $EmbeddedData | ConvertFrom-Json
}
$ownRepo = $data.repository
$allSkills = @($data.skills.PSObject.Properties | ForEach-Object { $_.Name })

if ($PrintData) {
    $csv = { param($values) $list = @($values | Where-Object { $_ }); if ($list.Count) { $list -join ',' } else { '-' } }
    "repo $ownRepo"
    foreach ($name in $allSkills) { "skill $name $(& $csv ($data.skills.$name.requires))" }
    foreach ($entry in $data.dependencies) {
        "dep $($entry.name) $($entry.repo) $($entry.path) $(& $csv ($entry.required_by)) $(& $csv ($entry.optional_for))"
    }
    return
}

$Skill = @(Get-List $Skill)
$Agent = @(Get-List $Agent)
if ($DepsOnly -and $NoDeps) { Stop-Install '-DepsOnly and -NoDeps leave nothing to install' }
foreach ($name in $Skill) {
    if ($allSkills -notcontains $name) { Stop-Install "unknown skill: $name (choose from: $($allSkills -join ', '))" }
}
foreach ($name in $Agent) {
    if ($name -notmatch '^[A-Za-z0-9._*-]+$') { Stop-Install "invalid agent name: $name" }
}
if ($Target -like '~*') { $Target = $HOME + $Target.Substring(1) }

# Close the chosen skills over `requires`, keeping the order of dependencies.json.
$chosen = New-Object 'System.Collections.Generic.HashSet[string]'
$queue = New-Object 'System.Collections.Generic.Queue[string]'
foreach ($name in $(if ($Skill.Count) { $Skill } else { $allSkills })) { $queue.Enqueue($name) }
while ($queue.Count) {
    $name = $queue.Dequeue()
    if ($chosen.Add($name)) {
        foreach ($required in @($data.skills.$name.requires)) { if ($required) { $queue.Enqueue($required) } }
    }
}
$selected = @($allSkills | Where-Object { $chosen.Contains($_) })

$deps = @()
if (-not $NoDeps) {
    foreach ($entry in $data.dependencies) {
        $kind = $null
        if (@($entry.required_by | Where-Object { $chosen.Contains($_) }).Count) { $kind = 'required' }
        elseif (-not $RequiredOnly -and @($entry.optional_for | Where-Object { $chosen.Contains($_) }).Count) { $kind = 'optional' }
        if ($kind) { $deps += [pscustomobject]@{ Name = $entry.name; Repo = $entry.repo; Path = $entry.path; Kind = $kind } }
    }
}
$repos = @($deps | ForEach-Object { $_.Repo } | Select-Object -Unique)

if (-not $DepsOnly) { Write-Host ('Skills: ' + ($selected -join ' ')) }
if ($deps.Count) {
    Write-Host ('Third-party skills: ' + (($deps | ForEach-Object { "$($_.Name) ($($_.Kind))" }) -join ', '))
} else {
    Write-Host 'Third-party skills: none'
}
if ($DryRun) { Write-Host 'Dry run: nothing is changed.' }

$failed = New-Object 'System.Collections.Generic.List[string]'
$npx = Get-Command 'npx.cmd' -ErrorAction SilentlyContinue
if (-not $npx) { $npx = Get-Command 'npx' -ErrorAction SilentlyContinue }

$hasLocalSkills = [bool]($checkout -and (Test-Path -LiteralPath (Join-Path $checkout 'skills')) -and (Test-Path -LiteralPath $localData))
$defaultDestination = if ($Project) { Join-Path (Join-Path (Get-Location).Path '.agents') 'skills' } else { Join-Path (Join-Path $HOME '.agents') 'skills' }

if (-not $Target -and $npx) {
    # The skills CLI keeps its canonical copy in .agents/skills and links agent folders to it, so -Agent
    # does not keep it out of that folder.
    Assert-NotCheckout $defaultDestination $false
    $scope = @()
    if (-not $Project) { $scope = @('--global') }
    $agentArgs = @()
    foreach ($name in $Agent) { $agentArgs += @('--agent', $name) }
    if (-not $DepsOnly) {
        $skillArgs = @($selected | ForEach-Object { '--skill'; $_ })
        $arguments = @('-y', 'skills', 'add', $ownRepo) + $scope + @('--yes') + $skillArgs + $agentArgs
        if (-not (Invoke-Step 'npx' $npx.Source $arguments)) { $failed.Add($ownRepo) }
    }
    foreach ($repo in $repos) {
        $skillArgs = @($deps | Where-Object { $_.Repo -eq $repo } | ForEach-Object { '--skill'; $_.Name })
        $arguments = @('-y', 'skills', 'add', $repo) + $scope + @('--yes') + $skillArgs + $agentArgs
        if (-not (Invoke-Step 'npx' $npx.Source $arguments)) { $failed.Add($repo) }
    }
} else {
    if (-not (Get-Command 'git' -ErrorAction SilentlyContinue)) { Stop-Install 'git is needed to install without the skills CLI' }
    if (-not $Target) {
        Write-Warning 'npx not found (the skills CLI needs Node.js); falling back to git clone and copy'
        $Target = $defaultDestination
    }
    Assert-NotCheckout $Target $hasLocalSkills
    if ($Agent.Count) { Write-Warning "-Agent applies to the skills CLI only; copying into $Target" }
    Write-Host "Copying skill folders into $Target"
    $work = Join-Path ([System.IO.Path]::GetTempPath()) ('agent-skills-' + [guid]::NewGuid().ToString('N'))
    try {
        if (-not $DryRun) { New-Item -ItemType Directory -Path $Target -Force | Out-Null }
        if (-not $DepsOnly) {
            $sourceRoot = $null
            if ($hasLocalSkills) {
                $sourceRoot = $checkout
                Write-Host "Using the skills of this checkout: $checkout"
            } else {
                $clone = Join-Path $work 'own'
                if (Invoke-Step 'git' 'git' @('clone', '--quiet', '--depth', '1', "https://github.com/$ownRepo.git", $clone)) { $sourceRoot = $clone }
                else { $failed.Add($ownRepo) }
            }
            if ($sourceRoot) {
                foreach ($name in $selected) {
                    $source = Join-Path (Join-Path $sourceRoot 'skills') $name
                    if (-not (Copy-SkillFolder $source (Join-Path $Target $name) "$ownRepo/skills/$name")) { $failed.Add($name) }
                }
            }
        }
        $index = 0
        foreach ($repo in $repos) {
            $index++
            $clone = Join-Path $work "dep-$index"
            if (-not (Invoke-Step 'git' 'git' @('clone', '--quiet', '--depth', '1', "https://github.com/$repo.git", $clone))) {
                $failed.Add($repo)
                continue
            }
            foreach ($dep in @($deps | Where-Object { $_.Repo -eq $repo })) {
                $source = if ($dep.Path -eq '.') { $clone } else { Join-Path $clone $dep.Path }
                $label = if ($dep.Path -eq '.') { $repo } else { "$repo/$($dep.Path)" }
                if (-not (Copy-SkillFolder $source (Join-Path $Target $dep.Name) $label)) { $failed.Add($dep.Name) }
            }
        }
        Write-AgentsNote $Target
    } finally {
        if (Test-Path -LiteralPath $work) { Remove-Tree $work }
    }
}

if ($failed.Count) { Stop-Install ('failed: ' + ($failed -join ' ')) }
if (-not $DryRun) { Write-Host 'Done. Start a new agent session to load the skills.' }
