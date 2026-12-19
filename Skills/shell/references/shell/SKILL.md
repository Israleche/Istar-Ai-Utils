---
name: shell-helper
description: "Write robust bash/POSIX/zsh scripts: strict mode and its pitfalls, quoting, arrays, traps and cleanup, shellcheck, portable commands, and dry-run/idempotent destructive operations. Use when writing or reviewing .sh/.bash/.zsh scripts, CI pipelines or cron jobs. Not for PowerShell (see references/powershell/SKILL.md), Istar house format (use istar-code-format), or TUI testing (use tui-testing)."
license: MIT
---

# Shell Helper (bash / POSIX / zsh)

Patrones para escribir scripts Unix de calidad production. Para PowerShell, usa el reference hermano: `references/powershell/SKILL.md`.

## Elegir el shell

- `#!/usr/bin/env bash` solo si usas features de bash; `#!/bin/sh` significa POSIX (sin arrays, `[[ ]]`, `pipefail` ni `local` garantizado).
- zsh solo si el entorno lo es; un script bash se ejecuta con bash, nunca se "sourcea" desde zsh.
- Verifica la version cuando uses features modernas: `(( BASH_VERSINFO[0] >= 4 )) || err "bash 4+ required"`.

## Template base

```bash
#!/usr/bin/env bash
set -Eeuo pipefail   # -E: el trap ERR se hereda en funciones y subshells

readonly SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
readonly LOG_FILE="${SCRIPT_DIR}/script.log"

log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >&2; }
err() { log "ERROR: $*"; exit 1; }

cleanup() {
    local rc=$?
    rm -f -- "${tmpFile:-}"
    exit "$rc"          # conserva el status original
}

main() {
    local path="${1:-}"
    [[ -n "$path" ]] || err "Usage: $0 <path>"
    [[ -f "$path" ]] || err "File not found: $path"

    tmpFile="$(mktemp)"
    trap cleanup EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    # accion principal
}

main "$@"
```

- Logs a stderr, datos a stdout. Si haces `tee` a un archivo, redirige el `tee` a stderr: `... | tee -a "$LOG_FILE" >&2`.
- `IFS=$'\n\t'` es opcional: rompe el splitting por espacios que a veces quieres (`read -ra`, `for x in $list`). Prefiere IFS por defecto y cita siempre.
- `trap cleanup EXIT` se registra una vez, despues de crear los recursos que limpia; los traps son globales, no de funcion.

## `set -e`: que NO hace

`set -e` es una red de seguridad, no manejo de errores. Estos casos NO abortan (verificado en bash 5.3):

- Comandos en condicion: `if`/`elif`/`while`/`until`, listas `&&`/`||` (salvo el ultimo comando), negacion `!`.
- Funciones invocadas desde esas condiciones: **todo** el cuerpo de la funcion corre sin errexit.
- Assignments: `x=$(false)` no aborta en bash 5.3; `local`/`declare`/`export`/`readonly x=$(false)` nunca abortan (el status queda en `$?` pero errexit se salta). Declara primero y chequea: `if ! x=$(cmd); then err "..."; fi`.
- `((i++))` devuelve 1 cuando el resultado es 0 (i valia 0): usa `i=$((i+1))` o `((++i))`.
- `[ ... ]`/`test` en falso es un fallo: nunca como statement suelto; usa `if`.
- Pipelines con `pipefail`: `head`/`grep -q` pueden dar 141 (SIGPIPE) aunque la logica este bien. `${PIPESTATUS[@]}` se lee inmediatamente despues del pipeline; `|| true` donde el fallo sea esperado.
- `read` en EOF devuelve 1: correcto como condicion de `while`, roto como statement suelto.
- `set -u`: usa `${var:-default}`; `"${arr[@]}"` vacio es seguro en bash >= 4.4 (en versiones viejas: `${arr[@]+"${arr[@]}"}`); `"$@"` sin argumentos es seguro en bash.

Para un mensaje propio:

```bash
trap 'rc=$?; printf "ERROR %s at %s:%s\n" "$rc" "$0" "$LINENO" >&2' ERR
```

Con `set -E` el trap ERR se hereda en funciones; desactivalo dentro del handler (`trap - ERR`) para evitar recursion.

## Quoting

- Siempre `"$var"`, `"$@"`, `"${arr[@]}"`. `--` antes de input del usuario: `rm -- "$file"`, `printf -- '%s\n'`.
- `printf '%s\n' "$x"` en vez de `echo "$x"`: `echo` interpreta flags y escapes distinto segun el shell. `printf '%q'` para debug.
- `read -r` siempre: `while IFS= read -r line; do ...; done < file`.
- Nombres de archivo arbitrarios: `find ... -print0 | while IFS= read -r -d '' f`. Ojo: el pipeline corre en un subshell (las variables no persisten); en bash usa `done < <(find ...)`.
- Globs: cita si son literales; `nullglob`/`failglob` en vez de enumerar con `ls`.

## Arrays

- `arr=(one "two words")`; `"${arr[@]}"` expande elementos; `"${#arr[@]}"` cuenta; `"${!arr[@]}"` indices; `"${arr[@]:1}"` slice.
- Asociativos (bash 4+): `declare -A map=([key]=value)`; `"${map[$k]}"`.
- Listas siempre en arrays, nunca en strings: `args=(--verbose --file "$f"); cmd "${args[@]}"`.
- No hagas `for f in $(ls)` ni `for f in $list`: rompe nombres con espacios.

## Traps y limpieza

- `trap cleanup EXIT` para limpiar; `trap 'exit 130' INT`, `trap 'exit 143' TERM` para propagar senales con el status correcto.
- Temp: `tmpdir="$(mktemp -d)"`; en cleanup `rm -rf -- "${tmpdir:?}"` (el `:?` evita un `rm -rf` sobre vacio).
- No dejes traps de una funcion activos para todo el script: guarda el anterior (`local old; old=$(trap -p ERR)`) o restaura al salir.

## shellcheck / shfmt

- `shellcheck -x -S warning script.sh`; `shellcheck -f diff script.sh | git apply` para autofix; `-s bash|sh|zsh` fuerza el dialecto; `-e CODE` solo con justificacion.
- Inline: `# shellcheck disable=SC2086 # splitting intencional`.
- Hallazgos frecuentes: SC2086 (cita), SC2046 (cita `$()`), SC2155 (declara y asigna por separado), SC2164 (`cd ... || exit`), SC2162 (`read -r`), SC2068 (`"${arr[@]}"`), SC2015 (`A && B || C` no es if-then-else), SC2016 (comillas simples no expanden), SC1090/SC1091 (source dinamico), SC2310 (funcion en condicion desactiva `set -e`), SC2312 (return value enmascarado).
- `shfmt -i 2 -ci -sr` para formato; corre ambos en CI.

## POSIX vs bash vs zsh

- POSIX sh: sin arrays, `[[ ]]`, process substitution, `pipefail` ni `local` (aunque dash/ksh lo soportan). Si usas bashismos, cambia el shebang.
- zsh: arrays 1-indexados salvo `setopt KSH_ARRAYS`; sin word splitting por defecto; `$path` esta atado a `PATH`; `NOMATCH` aborta con globs sin match (bash pasa el patron literal); `setopt ERR_EXIT NO_UNSET PIPE_FAIL` equivale a `set -euo pipefail`; `emulate -L zsh` al inicio de funciones resetea opciones localmente; `read` y `setopt` difieren de bash.
- Si el objetivo es portabilidad, escribe POSIX y prueba con `dash` (`dash -n script.sh`); si no, declara bash/zsh explicitamente.

## Portabilidad (Windows / macOS / Linux)

- CRLF rompe el shebang (`bad interpreter: ...^M`): `.gitattributes` con `*.sh text eol=lf`.
- `mktemp` (macOS necesita template), `sed -i` (BSD requiere `-i ''`), `readlink -f`, `date -d`, `stat`, `grep -P` difieren: branch con `uname -s` o usa alternativas portables.
- `LC_ALL=C` para sort/parse estable; UTF-8 por defecto y nunca un BOM en `.sh`.
- En Windows: Git Bash/WSL/MSYS tienen paths distintos; dentro del script usa paths POSIX.

## Logging, idempotencia y dry-run

- stdout = datos, stderr = logs (ver `log`/`err` del template).
- `--dry-run`: imprime el comando en vez de ejecutarlo. `run() { if $dryRun; then printf '+ %q ' "$@"; echo; else "$@"; fi; }`.
- Idempotente: `mkdir -p`, `rm -f`, `install -d`, test antes de crear/actualizar; escritura atomica con temp + `mv`.
- Confirmacion solo si hay TTY (`[[ -t 0 ]]`) y el default de una accion destructiva es "no".
- Secretos: nunca en argv (`ps` los muestra) - usa env, archivo `chmod 600` o `--password-stdin`; `set +x` alrededor de valores sensibles.

## Anti-patrones

- NO ignores el status de un comando que importa: chequea `$?` (o `"${PIPESTATUS[@]}"` en pipelines) o deja que errexit aplique, y loguea antes de `exit`/`return`.
- NO uses `echo` para datos (usa `printf`), ni `cat file | grep` (SC2002), ni `$@` sin comillas.
- NO uses aliases o funciones de tu shell interactivo dentro del script.
- NO uses `eval` sobre input externo.
- NO uses `sudo` dentro del script: que el caller decida con que privilegios corre.
- NO dejes `set -x` activo (filtra secretos a stderr).
- NO agregues patrones de filtro que puedan matchear el `CommandLine` del propio shell que ejecuta el script. Ejemplo: un patron como `IstarClaw| Invoke-Expression` puede coincidir con la linea de comandos del propio proceso (`pwsh -Command ...IstarClaw...`), causando aborto automatico, truncamiento de output y cuelgues. Si necesitas filtrar comandos, usa listas explicitas de comandos permitidos/denegados en la configuracion del agente (ej. `deniedCommands` / `allowedCommands`), no regex que inspeccionen el comando en ejecucion.

## Checklist

- [ ] shebang coincide con la sintaxis usada · `set -Eeuo pipefail` (o excepcion documentada)
- [ ] toda expansion citada · arrays para listas · `read -r`
- [ ] `trap` de limpieza y senales · temporales eliminados
- [ ] `shellcheck` limpio (o disables justificados) · dry-run si muta algo
- [ ] logs a stderr, datos a stdout · UTF-8 sin BOM, finales LF
