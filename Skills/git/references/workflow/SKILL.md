---
name: git-workflow
description: "Workflow para operaciones git complejas: feature branches, merges, conflictos, rebase, squash, cherry-pick, bisect. Usar cuando la operacion git no es trivial (mas de un commit o mas de una rama). No usar para add/commit/push simple."
license: MIT
---

# Git Workflow

Skill para operaciones git no triviales. Para commits simples usa el comando `/commit`.

## Conventional Commits

Formato: `<type>(<scope>): <descripcion presente, max 72 chars>`

Tipos: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `style`, `build`, `ci`.

Reglas:
- Verbo presente: "add", "fix", "refactor", no "added", "fixed".
- Sin punto final.
- Body opcional, envolver a 100 chars, separar del header con linea vacia.
- Footer opcional: `BREAKING CHANGE: ...` o `Fixes #123`.
- Un commit por cambio logico coherente, no por archivo.

## Antes de commit

```pwsh
git status
git diff --cached
git log --oneline -5
```

Nunca commitear:
- Secrets, API keys, tokens, passwords.
- `.env` (debe estar en .gitignore).
- `node_modules/`, `dist/`, `build/`, `__pycache__/`, `.venv/`.
- Archivos generados (lockfiles si, build artifacts no).
- Cambios fuera del scope del commit (haz otro commit).

## Feature branch workflow

```pwsh
git checkout -b feat/mi-feature
# ... trabajar ...
git add -p          # stage interactivo, revisa cada hunk
git commit -m "feat(modulo): anade X"
# ... mas commits atomicos ...
git push -u origin feat/mi-feature
# crear PR via gh
```

## Merge conflict resolution

```pwsh
git merge feat/branch
# CONFLICTO
git status                    # ver archivos en conflicto
# abrir cada archivo, buscar <<<<<<< ======= >>>>>>>
# resolver manualmente, elegir/combinar ambos lados
git add <archivo-resuelto>
git commit                    # sin -m, git abre editor con mensaje default
```

Reglas:
- Lee AMBOS lados del conflicto. No borres un lado sin entenderlo.
- Si el conflicto es logico (ambos cambian la misma logica), decide cual es correcto o combinalos.
- Si el conflicto es trivial (ambos anaden lineas distintas), combinalos.
- Testea despues de resolver: `npm test` / `pytest` / etc.
- Nunca `git merge --abort` sin antes intentar resolver.

## Rebase interactivo (squash)

Para limpiar historial antes de merge a main:
```pwsh
git rebase -i HEAD~N         # N = commits a reescribir
# en el editor, marcar commits como:
#   pick   <commit mas antiguo>   # mantener
#   squash <commit mas nuevo>     # combinar con el anterior
#   reword <commit>              # cambiar mensaje
# guarda y cierra, luego edita el mensaje combinado
git push --force-with-lease  # MAS SEGURO que --force
```

`--force-with-lease` rechaza si el remote tiene commits que no tienes. Prefierelo sobre `--force`.

## Cherry-pick

Para aplicar un commit especifico en otra rama:
```pwsh
git checkout main
git cherry-pick <hash-del-commit>
# si hay conflictos, resolver como merge normal
git cherry-pick --continue
```

## Bisect (debug)

Ver skill `debug-loop`.

## Stash

```pwsh
git stash                    # guardar cambios sin commit
git stash -m "wip: refactor X"  # con mensaje
git stash list               # ver stashes
git stash pop                # aplicar y borrar el ultimo
git stash apply stash@{1}    # aplicar sin borrar
git stash drop stash@{0}     # borrar sin aplicar
```

## Reglas de oro

- **Nunca `git push --force` a main/master** sin confirmacion explicita del humano.
- **Nunca `git reset --hard` si tienes cambios sin commit** (los pierdes).
- **`git push --force-with-lease` > `git push --force`** siempre.
- **Commits atomicos** > commits gigantes. Un commit = un cambio logico.
- **Mensajes descriptivos** > "fix", "wip", "cambios".
- **Antes de push**: `git pull --rebase` si el remote avanzo.
