# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
#
# The PowerShell side of intellirig/script_check.py (H-27). It reads PowerShell
# code on standard input, parses it with PowerShell's own parser, and prints
# what it found as JSON: the parse errors, each recursive delete with what its
# path is made of, and where the fail-closed header stands.
#
# It parses and never runs what it reads. It holds no Invoke-Expression, no
# call or dot-source operator, no invocation of a script block and no deleting
# cmdlet; the script blocks below are this file's own predicates, given to the
# syntax tree's FindAll. A test parses this file with this same parser and
# fails if any of that changes.
#
# Runs under Windows PowerShell 5.1 and PowerShell 7.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

try { [Console]::InputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }

$deleteNames = @('remove-item', 'rm', 'del', 'erase', 'rd', 'ri', 'rmdir')
$switchNames = @('force', 'whatif', 'confirm', 'verbose', 'debug')

$isCommand = { param($node) $node -is [System.Management.Automation.Language.CommandAst] }
$isInvoke = { param($node) $node -is [System.Management.Automation.Language.InvokeMemberExpressionAst] }
$isAssign = { param($node) $node -is [System.Management.Automation.Language.AssignmentStatementAst] }
$isVariable = {
    param($node)
    ($node -is [System.Management.Automation.Language.VariableExpressionAst]) -or
    ($node -is [System.Management.Automation.Language.SubExpressionAst])
}

function Test-OnlySeparators([string]$text) {
    return ($text.Length -gt 0) -and ($text -match '^[\\/]+$')
}

function Get-Inner($node) {
    # ( $x ) is $x, and ( Join-Path ... ) is that command.
    while ($node -is [System.Management.Automation.Language.ParenExpressionAst]) {
        $pipeline = $node.Pipeline
        if (($pipeline -is [System.Management.Automation.Language.PipelineAst]) -and
            ($pipeline.PipelineElements.Count -eq 1)) {
            $element = $pipeline.PipelineElements[0]
            if ($element -is [System.Management.Automation.Language.CommandExpressionAst]) {
                $node = $element.Expression
                continue
            }
            return $element
        }
        break
    }
    return $node
}

function Get-FixedPart($node) {
    # What is left of an expandable string once its variables are taken out.
    $raw = $node.Extent.Text
    $base = $node.Extent.StartOffset
    $rest = New-Object System.Text.StringBuilder
    $position = 0
    foreach ($nested in $node.NestedExpressions) {
        $from = $nested.Extent.StartOffset - $base
        if ($from -gt $position) { [void]$rest.Append($raw.Substring($position, $from - $position)) }
        $position = $nested.Extent.EndOffset - $base
    }
    if ($position -lt $raw.Length) { [void]$rest.Append($raw.Substring($position)) }
    return $rest.ToString().Trim('"')
}

function Get-PlusLeaves($node, $leaves) {
    $inner = Get-Inner $node
    if (($inner -is [System.Management.Automation.Language.BinaryExpressionAst]) -and
        ($inner.Operator -eq [System.Management.Automation.Language.TokenKind]::Plus)) {
        Get-PlusLeaves $inner.Left $leaves
        Get-PlusLeaves $inner.Right $leaves
    } else {
        [void]$leaves.Add($inner)
    }
}

function Get-Risk($node) {
    # Why this path is the root of the drive when its variables are empty; '' when it is not.
    $inner = Get-Inner $node
    if ($inner -is [System.Management.Automation.Language.ExpandableStringExpressionAst]) {
        if (($inner.NestedExpressions.Count -gt 0) -and (Test-OnlySeparators (Get-FixedPart $inner))) {
            return 'a string made of variables and separators only'
        }
        return ''
    }
    if (($inner -is [System.Management.Automation.Language.BinaryExpressionAst]) -and
        ($inner.Operator -eq [System.Management.Automation.Language.TokenKind]::Plus)) {
        $leaves = New-Object System.Collections.ArrayList
        Get-PlusLeaves $inner $leaves
        $variables = 0
        $separators = 0
        foreach ($leaf in $leaves) {
            if ($leaf -is [System.Management.Automation.Language.VariableExpressionAst]) {
                $variables++
            } elseif (($leaf -is [System.Management.Automation.Language.StringConstantExpressionAst]) -and
                (Test-OnlySeparators $leaf.Value)) {
                $separators++
            } elseif (($leaf -is [System.Management.Automation.Language.ExpandableStringExpressionAst]) -and
                ($leaf.NestedExpressions.Count -gt 0) -and
                ((Get-FixedPart $leaf) -match '^[\\/]*$')) {
                $variables++
                if ((Get-FixedPart $leaf).Length -gt 0) { $separators++ }
            } else {
                return ''
            }
        }
        if (($variables -gt 0) -and ($separators -gt 0)) {
            return 'a + expression made of variables and separators only'
        }
        return ''
    }
    if (($inner -is [System.Management.Automation.Language.CommandAst]) -and
        ($inner.GetCommandName() -ieq 'Join-Path')) {
        $child = $null
        $positional = 0
        $expect = ''
        $elements = $inner.CommandElements
        for ($i = 1; $i -lt $elements.Count; $i++) {
            $element = $elements[$i]
            if ($element -is [System.Management.Automation.Language.CommandParameterAst]) {
                $name = $element.ParameterName.ToLowerInvariant()
                if ('childpath'.StartsWith($name)) {
                    if ($null -ne $element.Argument) { $child = $element.Argument } else { $expect = 'child' }
                } elseif ($null -eq $element.Argument) {
                    $expect = 'skip'
                }
                continue
            }
            if ($expect -eq 'child') { $child = $element; $expect = ''; continue }
            if ($expect -eq 'skip') { $expect = ''; continue }
            $positional++
            if (($positional -eq 2) -and ($null -eq $child)) { $child = $element }
        }
        if ($null -ne $child) {
            $childInner = Get-Inner $child
            if ($childInner -is [System.Management.Automation.Language.VariableExpressionAst]) {
                return 'a Join-Path whose child path is a variable'
            }
            if (($childInner -is [System.Management.Automation.Language.ExpandableStringExpressionAst]) -and
                ($childInner.NestedExpressions.Count -gt 0) -and ((Get-FixedPart $childInner) -match '^[\\/]*$')) {
                return 'a Join-Path whose child path is a variable'
            }
        }
        return ''
    }
    return ''
}

function Get-LineText($lines, [int]$number) {
    if (($number -ge 1) -and ($number -le $lines.Count)) { return $lines[$number - 1].TrimEnd("`r") }
    return ''
}

function New-Delete($node, $path, $lines) {
    $line = $node.Extent.StartLineNumber
    return @{
        line     = $line
        text     = Get-LineText $lines $line
        risk     = Get-Risk $path
        variable = (@($path.FindAll($isVariable, $true)).Count -gt 0)
    }
}

try {
    $text = [Console]::In.ReadToEnd()
    $tokens = $null
    $parseErrors = $null
    $ast = [System.Management.Automation.Language.Parser]::ParseInput($text, [ref]$tokens, [ref]$parseErrors)
    $lines = @($text -split "`n")

    $errors = New-Object System.Collections.ArrayList
    if ($null -ne $parseErrors) {
        foreach ($problem in $parseErrors) {
            $line = $problem.Extent.StartLineNumber
            [void]$errors.Add(@{ line = $line; message = $problem.Message; text = Get-LineText $lines $line })
        }
    }

    $deletes = New-Object System.Collections.ArrayList
    $strict = 0
    $stop = 0
    # What the code calls, by name: the commands, the call and dot-source
    # operators, and the methods. A test reads these for this file itself.
    $seenCommands = @{}
    $seenOperators = @{}
    $seenMembers = @{}
    foreach ($command in $ast.FindAll($isCommand, $true)) {
        $operator = $command.InvocationOperator
        if ($operator -ne [System.Management.Automation.Language.TokenKind]::Unknown) {
            $seenOperators[$operator.ToString()] = $true
        }
        $name = $command.GetCommandName()
        if ($null -eq $name) { continue }
        $seenCommands[$name.ToLowerInvariant()] = $true
        $elements = $command.CommandElements
        if ($name -ieq 'Set-StrictMode') {
            for ($i = 1; $i -lt ($elements.Count - 1); $i++) {
                $element = $elements[$i]
                $value = $elements[$i + 1]
                if (($element -is [System.Management.Automation.Language.CommandParameterAst]) -and
                    ('version'.StartsWith($element.ParameterName.ToLowerInvariant())) -and
                    ($value -is [System.Management.Automation.Language.StringConstantExpressionAst]) -and
                    ($value.Value -ieq 'Latest') -and ($strict -eq 0)) {
                    $strict = $command.Extent.StartLineNumber
                }
            }
            continue
        }
        if ($deleteNames -notcontains $name.ToLowerInvariant()) { continue }
        $recurse = $false
        $path = $null
        $expect = ''
        for ($i = 1; $i -lt $elements.Count; $i++) {
            $element = $elements[$i]
            if ($element -is [System.Management.Automation.Language.CommandParameterAst]) {
                $parameter = $element.ParameterName.ToLowerInvariant()
                $argument = $element.Argument
                if ('recurse'.StartsWith($parameter)) {
                    $off = ($argument -is [System.Management.Automation.Language.VariableExpressionAst]) -and
                        ($argument.VariablePath.UserPath -ieq 'false')
                    if (-not $off) { $recurse = $true }
                } elseif (('path'.StartsWith($parameter)) -or ('literalpath'.StartsWith($parameter))) {
                    if ($null -ne $argument) {
                        if ($null -eq $path) { $path = $argument }
                    } else {
                        $expect = 'path'
                    }
                } else {
                    $isSwitch = $false
                    foreach ($switchName in $switchNames) {
                        if ($switchName.StartsWith($parameter)) { $isSwitch = $true }
                    }
                    if ((-not $isSwitch) -and ($null -eq $argument)) { $expect = 'skip' }
                }
                continue
            }
            if ($expect -eq 'path') {
                if ($null -eq $path) { $path = $element }
                $expect = ''
                continue
            }
            if ($expect -eq 'skip') { $expect = ''; continue }
            if ($null -eq $path) { $path = $element }
        }
        if ($recurse -and ($null -ne $path)) { [void]$deletes.Add((New-Delete $command $path $lines)) }
    }

    foreach ($call in $ast.FindAll($isInvoke, $true)) {
        if ($call.Member -is [System.Management.Automation.Language.StringConstantExpressionAst]) {
            $seenMembers[$call.Member.Value.ToLowerInvariant()] = $true
        }
        if (-not $call.Static) { continue }
        if (-not ($call.Expression -is [System.Management.Automation.Language.TypeExpressionAst])) { continue }
        if (-not ($call.Member -is [System.Management.Automation.Language.StringConstantExpressionAst])) { continue }
        if ($call.Member.Value -ine 'Delete') { continue }
        $type = $call.Expression.TypeName.FullName.ToLowerInvariant()
        if (@('system.io.directory', 'io.directory', 'directory') -notcontains $type) { continue }
        $arguments = $call.Arguments
        if (($null -eq $arguments) -or ($arguments.Count -lt 2)) { continue }
        $second = $arguments[1]
        if (-not (($second -is [System.Management.Automation.Language.VariableExpressionAst]) -and
                ($second.VariablePath.UserPath -ieq 'true'))) { continue }
        [void]$deletes.Add((New-Delete $call $arguments[0] $lines))
    }

    foreach ($assignment in $ast.FindAll($isAssign, $true)) {
        if (-not ($assignment.Left -is [System.Management.Automation.Language.VariableExpressionAst])) { continue }
        $variable = $assignment.Left.VariablePath.UserPath -replace '^(?i)(global|script|local):', ''
        if ($variable -ine 'ErrorActionPreference') { continue }
        $right = $assignment.Right
        if ($right -is [System.Management.Automation.Language.CommandExpressionAst]) { $right = $right.Expression }
        if (($right -is [System.Management.Automation.Language.StringConstantExpressionAst]) -and
            ($right.Value -ieq 'Stop') -and ($stop -eq 0)) {
            $stop = $assignment.Extent.StartLineNumber
        }
    }

    $result = @{
        version = $PSVersionTable.PSVersion.ToString()
        errors  = @($errors)
        deletes = @($deletes)
        strict  = $strict
        stop    = $stop
        commands  = @($seenCommands.Keys)
        operators = @($seenOperators.Keys)
        members   = @($seenMembers.Keys)
    }
    [Console]::Out.Write((ConvertTo-Json -InputObject $result -Compress -Depth 6))
    exit 0
} catch {
    [Console]::Error.Write("ps_script_check.ps1 failed: $($_.Exception.Message)")
    exit 3
}
