# `opencode.json` raíz del hub — qué hay y qué hace cada bloque (R11)

Fecha de verificación: 2026-12-15 · Fichero fuente: [`../opencode.json`](../opencode.json) (trackeado en la raíz del repo, 27 líneas, HEAD `4b8617e`).
Este documento describe el fichero **tal cual está hoy**; si el JSON cambia, hay que actualizarlo en el mismo cambio.

## Propósito en el hub

Es la configuración de OpenCode específica de este proyecto: al abrir OpenCode dentro de `S:\Proyectos\Istar AI Utils`, este fichero añade, sobre la configuración global del usuario, (1) el directorio de skills curadas del hub, (2) dos plugins locales del repo y (3) un servidor MCP local (`istar-control`). Es deliberadamente mínimo: no define modelos, proveedores, agentes ni permisos (ver «Lo que no está» al final).

No contiene secretos literales ni placeholders `{env:…}`: sus valores son una URL de esquema, rutas, un array de comando y booleanos. Sí contiene dos rutas absolutas específicas de esta máquina (el `uv.exe` del comando MCP y el `cwd` del servidor), señaladas en su bloque.

## Bloque a bloque

### 1. `$schema`

```json
"$schema": "https://opencode.ai/config.json"
```

URL del JSON Schema de configuración de OpenCode. Sirve para que los editores validen y autocompleten este fichero contra la forma oficial; no es una ruta del repo ni una credencial.

### 2. `skills`

```json
"skills": ["./Skills"]
```

Array con una ruta: `./Skills`, relativa a la raíz del hub (donde vive el propio `opencode.json`). OpenCode carga como skills adicionales las carpetas de habilidad encontradas ahí — hoy las 39 skills curadas del hub (ver [`skills-suite.md`](skills-suite.md) y el inventario de deriva [`skills-global-inventory.md`](skills-global-inventory.md)). La ruta existe en disco (comprobado 2026-12-15).

### 3. `plugins`

Array con dos objetos, cada uno con `package` (ruta local relativa al hub):

| # | `package` | `options` | Qué hace |
|---|---|---|---|
| 1 | `./Plugins/istar-control-panel` | — (sin clave `options`) | Plugin del panel de control de Istar-Control; es el companion MCP del servidor `istar-control` de abajo ([`../Plugins/istar-control-panel/README.md`](../Plugins/istar-control-panel/README.md)) |
| 2 | `./Plugins/IstarOC` | `memoryAutoInject: true`, `memoryAutoTtl: true`, `semanticSuggest: true` | Plugin de utilidades IstarOC ([`../Plugins/IstarOC/README.md`](../Plugins/IstarOC/README.md)) |

Las tres opciones de IstarOC son booleanas y están activadas (semántica según `Plugins/IstarOC/README.md:68`):

- `memoryAutoInject`: escribe el resumen curado de memoria al admitir el prompt, vía `session.instructions.entry` (resumen acotado, sin logs crudos ni secretos).
- `memoryAutoTtl`: archiva los temas de proyecto con más de 90 días.
- `semanticSuggest`: usa el modelo `opencode/mimo-v2.6-flash-free` para clasificar candidatos de memoria, con fallback al clasificador por reglas si falla.

Ambas rutas `package` existen en disco (comprobado 2026-12-15).

### 4. `mcp`

```json
"mcp": {
  "servers": {
    "istar-control": {
      "type": "local",
      "command": ["C:\\Users\\Isra\\AppData\\Local\\Programs\\Python\\Python313\\Scripts\\uv.exe", "run", "-m", "istar_control.server"],
      "cwd": "S:/Proyectos/Istar AI Utils/MCPs/Istar-Control",
      "codemode": true
    }
  }
}
```

Un único servidor MCP registrado, `istar-control`:

- `servers`: mapa nombre → definición; aquí solo `istar-control`.
- `type: "local"`: servidor como proceso local lanzado por OpenCode (no una URL remota).
- `command`: array argv que se ejecuta tal cual — el `uv.exe` de Python 3.13 del usuario seguido de `run -m istar_control.server`. **Ruta absoluta de esta máquina**: en otro equipo con otro usuario/intérprete este bloque no arrancaría sin adaptar.
- `cwd`: directorio de trabajo del proceso, `S:/Proyectos/Istar AI Utils/MCPs/Istar-Control` (ruta absoluta, con `/`). Existe en disco. Es el paquete Python del servidor ([`../MCPs/Istar-Control/README.md`](../MCPs/Istar-Control/README.md)); el resto de MCP servers del ecosistema viven en la configuración global, no aquí (ver [`mcp-suite.md`](mcp-suite.md)).
- `codemode: true`: las tools del servidor se alcanzan desde `execute` como `tools.<server>.<tool>`; con `codemode: false` se listarían directamente en el prompt del modelo ([`mcp-suite.md`](mcp-suite.md), línea 47).

No hay clave `env` ni headers en este servidor: ningún valor lleva credenciales.

## Lo que no está en este fichero

Comprobado por lectura completa (27 líneas): no hay claves de modelo/proveedor (`model`, `provider`), ni `agent`, ni `permission`, ni `instructions`, ni tema/keybinds. Todo eso, cuando aplica, vive en la configuración global del usuario o en los propios plugins/skills — este fichero de raíz no lo redefine. Tampoco hay placeholders `{env:…}` en ningún valor.

## Lista de verificación de claves (contrastar en segundos)

Parseo realizado el 2026-12-15 (Python, solo nombres de clave):

```powershell
python -c "import json,pathlib; d=json.loads(pathlib.Path(r'S:\Proyectos\Istar AI Utils\opencode.json').read_text(encoding='utf-8')); print(list(d.keys())); print('count=', len(d))"
# ['$schema', 'skills', 'plugins', 'mcp']  ·  count= 4
```

Claves de primer nivel presentes hoy, en orden de aparición en el JSON:

| # | Clave | Tipo JSON | Contenido resumido |
|---|---|---|---|
| 1 | `$schema` | string | `"https://opencode.ai/config.json"` |
| 2 | `skills` | array (1) | `["./Skills"]` |
| 3 | `plugins` | array (2) | `./Plugins/istar-control-panel`, `./Plugins/IstarOC` (+options) |
| 4 | `mcp` | object | `servers.istar-control` (local, `codemode: true`) |

Si una edición futura añade/quita una clave de primer nivel, esta tabla y las secciones anteriores dejan de coincidir y deben actualizarse a la vez.
