# Flujo de trabajo

Requisito del proyecto: **cada integrante necesita al menos 3 commits y 3 PRs**. Este flujo está pensado para cumplirlo sin pisarnos.

## Reglas

1. **Nadie hace push directo a `main`.** Todo entra por PR.
2. Una rama por tarea, con este nombre: `<tipo>/<tema>`. Por ejemplo, `feat/menu-api`, `docs/costos`, `test/pruebas` o `ci/github-actions`.
3. Mínimo **2 commits por PR**. Así cada quien llega holgado a 3 commits.
4. Cada PR lo revisa y aprueba **otra persona** del equipo antes de mergear.
5. Merge con **"Create a merge commit"**. ❌ No uses *Squash* ni *Rebase*, porque juntan o reescriben los commits y se pierde la autoría.
6. Antes del primer commit, configura tu git con el **mismo correo de tu cuenta de GitHub**. Si no, tus commits no cuentan como tuyos:
   ```bash
   git config user.name "Tu Nombre"
   git config user.email "el-correo-de-tu-github@ejemplo.com"
   ```
7. Agrega archivos por ruta (`git add backend/app/services/menu.py`), **nunca** `git add .`. Así no se suben `.env`, `.DS_Store` ni `__pycache__`.
8. **La API key de Anthropic nunca se commitea.** Va en `.env`, que está en `.gitignore`.

## Ciclo de cada tarea

```bash
git checkout main && git pull
git checkout -b feat/mi-tarea
# ...trabajo...
git add ruta/al/archivo.py
git commit -m "endpoint para ver el menu"
git push -u origin feat/mi-tarea
# Abre el PR en GitHub, asigna revisor, y mergea con "Create a merge commit"
```

## Mensajes de commit

Cortos, en español y en minúsculas, diciendo qué cambiaste en concreto: `filtro del menu por categoria`, `pruebas del calculo del total`. Sin prefijos tipo `feat:` y sin frases genéricas como "mejora la funcionalidad".

## Contratos entre módulos

Las funciones de `backend/app/services/` ya tienen su firma y docstring. **Implementa sin cambiar la firma**. Si necesitas cambiarla, avisa en el grupo antes, porque el agente y las pruebas dependen de ellas.
