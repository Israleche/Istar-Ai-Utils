---
name: git-workflow
description: "Workflow para operaciones git con varias ramas o commits: feature branch, sincronizacion con main, merge vs rebase, conflictos, limpieza de historial y loop de PR con gh. Usar cuando la operacion git no es trivial (mas de un commit o mas de una rama). No usar para add/commit/push simple."
license: MIT
---

# Git workflow

Flujo de trabajo entre ramas. Para el detalle de cada comando, `references/operations/SKILL.md`; para mensajes, `references/commits/SKILL.md`.

## Feature branch

```pwsh
git switch main
git pull --ff-only
git switch -c feat/mi-feature
# ... trabajar ...
git add -p                  # stage por hunk, revisa cada uno
git commit -m "feat(modulo): anade X"
git push -u origin feat/mi-feature
gh pr create --fill
```

Un tema por rama. Antes de abrir el PR, deja la rama limpia (siguiente seccion).

## Sincronizar con main

```pwsh
git fetch --prune
git log --oneline main..HEAD      # que aporta tu rama
git log --oneline HEAD..origin/main # que te falta
```

- Rama no compartida: `git rebase origin/main`.
- Rama ya pusheada y compartida: `git merge origin/main` y resuelve; no reescribas historia ajena.
- Nunca `git pull` a ciegas con cambios locales mezclados: `git pull --ff-only` o `git pull --rebase`.

## Limpieza antes del PR

```pwsh
git rebase -i --autosquash origin/main   # pick/squash/reword/drop/edit
git range-diff origin/main..HEAD@{1} origin/main..HEAD   # verifica que no se perdio nada
git push --force-with-lease --force-if-includes
```

`--force-with-lease` rechaza si el remote avanzo; `--force-if-includes` anade proteccion si el ref remoto trackeado esta viejo. Nunca `--force` pelado.

## Conflictos

```pwsh
git status                    # archivos en conflicto
# resolver: leer AMBOS lados, borrar <<<<<<< ======= >>>>>>>
git add <archivo-resuelto>
git merge --continue          # o git rebase --continue
# testear ahora
git merge --abort             # solo despues de intentar
```

- Conflicto trivial (ambos anaden lineas distintas): combinar.
- Conflicto logico (ambos cambian la misma logica): decidir con tests e intencion, no "gana el mio".
- Resolucion repetida en rebases sucesivos: activa `git config --global rerere.enabled true`; rerere reaplica tu resolucion. Ver `references/operations/SKILL.md`.
- Durante un rebase, `--ours` es la base upstream y `--theirs` tu commit: verifica con `git status` antes de usarlos.

## Loop de PR con gh

```pwsh
gh pr create --fill --base main
gh pr status
gh pr diff <n>
gh pr checkout <n>           # revisar el PR de otro en local
gh pr checks <n>             # CI
gh pr merge <n> --squash --delete-branch
git switch main
git pull --ff-only
```

Tras el merge, borra la rama local (`git branch -d feat/mi-feature`) y no sigas commiteando en ella.

## Hotfix y release

```pwsh
git switch -c fix/urgente origin/main
# fix + commit
gh pr create --fill
# si main esta roto y el release debe salir ya:
git switch main
git cherry-pick <sha>        # o merge del fix
git tag -a v1.2.1 -m "v1.2.1"
git push origin v1.2.1
gh release create v1.2.1 --generate-notes
```

## Cherry-pick

```pwsh
git switch release/2.x
git cherry-pick <sha>        # conflictos como un merge
git cherry-pick --continue   # o --abort
```

Prefiere cherry-pick sobre merge entre ramas divergentes; usa `-x` para dejar constancia del sha origen.

## Reglas de oro

- **Inspecciona antes de actuar**: `git status`, `git log`, `git diff` antes de cualquier operacion que reescriba o borre.
- **Nunca `push --force` a main/master** ni a ramas compartidas sin confirmacion explicita del humano.
- **Nunca `reset --hard` con cambios sin commitear que quieras conservar**: stash o commit antes.
- **`--force-with-lease --force-if-includes` > `--force`** siempre.
- **Commits atomicos**: un commit = un cambio logico.
- **Si algo parece perdido**: `git reflog` antes de cualquier otra cosa.
