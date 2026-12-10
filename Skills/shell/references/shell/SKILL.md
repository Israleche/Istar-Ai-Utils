---
name: shell-helper
description: 'Write robust PowerShell and bash scripts. Use when scripts must handle errors, parameters, logging, pipelines or system automation. Defines CmdletBinding, try/catch, approved verbs and output patterns.'
license: MIT
---

# Shell Helper Workflow

Skill para escribir scripts PowerShell y bash de calidad production.

## Cuando usar

- Escribir scripts PowerShell >10 lineas
- Scripts que requieren manejo de errores robusto
- Automatizacion del sistema (services, scheduled tasks, registry)
- Scripts con parametros y validacion
- Pipelines de CI/CD

## Patrones PowerShell

### Template basico con CmdletBinding
```powershell
[CmdletBinding(SupportsShouldProcess, ConfirmImpact='Medium')]
param(
    [Parameter(Mandatory, Position=0)]
    [string]$Path,

    [Parameter()]
    [switch]$Force,

    [Parameter()]
    [int]$RetryCount = 3
)

begin {
    $ErrorActionPreference = 'Stop'
    Set-StrictMode -Version Latest
}

process {
    try {
        if (-not (Test-Path -LiteralPath $Path)) {
            Write-Error -Message "Path not found: $Path" -ErrorAction Stop
        }
        if ($Force -or $PSCmdlet.ShouldProcess($Path, 'Modify')) {
            # accion principal
        }
    } catch {
        Write-Error -Message "Failed: $($_.Exception.Message)" -ErrorAction Stop
    }
}

end {
    Write-Verbose "Done"
}
```

### Reglas
- **Verbs:** Solo approved verbs (Get, Set, New, Remove, Test, Invoke, Start, Stop, Add, Clear, Export, Import)
- **Functions:** PascalCase (Get-Process, Invoke-Action)
- **Variables locales:** camelCase ($myVar)
- **Parametros:** PascalCase ($Path, $Force)
- **Errores:** try { } catch { Write-Error -Message ... -ErrorAction Stop }
- **Encoding:** Set-Content -Encoding UTF8 siempre
- **Paths:** Usar -LiteralPath para paths con espacios
- **Strict mode:** Set-StrictMode -Version Latest

## Patrones bash

### Template basico
```bash
#!/usr/bin/env bash
set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly LOG_FILE="${SCRIPT_DIR}/script.log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE" >&2; }
err() { log "ERROR: $*"; exit 1; }

main() {
    local path="${1:-}"
    [[ -z "$path" ]] && err "Usage: $0 <path>"
    [[ ! -f "$path" ]] && err "File not found: $path"
    # accion principal
}

main "$@"
```

## Anti-patrones

- NO uses `catch {}` vacio (siempre loggear o relanzar)
- NO uses `Write-Host` para output de datos (usar Write-Output o pipeline)
- NO uses aliases en scripts (usar nombres completos: `Get-ChildItem` no `gci`)
- NO uses `Invoke-Expression` (inyeccion de codigo)
- NO uses `cmd /c` cuando existe un cmdlet nativo
- NO agregues patrones de filtro que puedan matchear el `CommandLine` del propio shell que ejecuta el script. Ejemplo: un patron como `IstarClaw| Invoke-Expression` puede coincidir con la linea de comandos del propio proceso (`pwsh -Command ...IstarClaw...`), causando aborto automático, truncamiento de output y cuelgues. Si necesitas filtrar comandos, usa listas explicitas de comandos permitidos/denegados en la configuracion del agente (ej. `deniedCommands` / `allowedCommands`), no regex que inspeccionen el comando en ejecucion.
