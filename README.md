# Casino Virtual

Casino web de fichas virtuales (sin valor real, solo entretenimiento +18). Incluye Casino Royal, Casino Botero, Ovejas y Lobos y Especial.

## Que incluye

- `index.html`: casino completo (cliente + panel admin).
- `casino_db/server.py`: servidor local/LAN con SQLite para sincronizar puntos/ajustes.
- `casino_db/start_casino_compartido.cmd`: arranque en Windows.
- `casino_db/CONNECT_CELU.txt`: pasos para usar desde celu en la misma red.
- `casino_db/tests_57_casino_online.py`: 57 checks/simulaciones tecnicas.

## Importante

- **No usa dinero real.** No hay pagos, retiros ni apuestas con plata.
- Sincronizacion actual: last-writer-wins por clave (no apto para dos dispositivos jugando a la vez sobre la misma cuenta).
- No exponer a internet sin endurecer auth/CORS/HTTPS.
- No subir `access_token.txt` ni `casino.sqlite3`.

## Uso rapido (PC)

```cmd
cd casino_db
start_casino_compartido.cmd
```

Abrir `http://127.0.0.1:20130/`.

## Admin

- Entrar en Casino Royal.
- Si no existe admin: crear `miadmin`, luego Admin > Cuentas > Hacer admin + cambiar clave.
- En Admin > Datos se puede cargar el token de la DB compartida.
