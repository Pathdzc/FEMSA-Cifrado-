# Proyecto Discos Duros Cifrados · FEMSA

Herramienta local para evaluar el control de cifrado de discos en las laptops de FEMSA.

Hoy esa revisión se hace a mano, cruzando varias fuentes, y toma alrededor de 8 horas. Esta herramienta la automatiza: se carga el archivo de equipos, se arma un universo conciliado (una fila por equipo), se evalúan 14 reglas sobre **todos** los equipos y los resultados se muestran en una aplicación web local con tablas y un dashboard de gráficas. Todo corre dentro de un solo contenedor Docker y **solo lee** la información: no modifica configuraciones, equipos ni datos de FEMSA.

> Los datos del repositorio son **simulados**. Los datos reales están bajo NDA y nunca se suben aquí. Los porcentajes que salen con los datos simulados son producto del azar y no deben leerse como resultados.

**Repositorio:** https://github.com/Pathdzc/FEMSA-Cifrado-

---

## 1. Requisitos

| Para correr… | Se necesita |
|---|---|
| Con Docker (recomendado) | Git y Docker con Docker Compose (Docker Desktop, Colima o GitHub Codespaces) |
| Sin Docker | Git y Python 3.12 |

Si la computadora no puede instalar Docker (por ejemplo, Mac con procesador Intel y macOS 13), se puede usar **GitHub Codespaces**: en el repositorio, botón **Code → Codespaces → Create codespace on main**. Ya trae Docker instalado.

## 2. Descargar el proyecto

```
git clone https://github.com/Pathdzc/FEMSA-Cifrado-.git
cd FEMSA-Cifrado-
```

## 3. Correrlo con Docker

```
mkdir -p salidas
docker compose up --build
```

Hay que crear `salidas/` antes del primer `docker compose up`. Si no existe, Docker la crea con permisos de administrador y la aplicación, que corre con un usuario sin privilegios, no puede escribir sus resultados ahí.

La primera vez tarda unos minutos porque descarga la imagen de Python e instala las librerías. Después, abrir:

**http://localhost:5000**

- En Mac, si la página sale vacía, usar **http://127.0.0.1:5000**: macOS ocupa el puerto 5000 para el Receptor AirPlay.
- En Codespaces se abre desde la pestaña **Puertos**.

Para detenerlo: `Ctrl + C` o `docker compose down`.

## 4. Correrlo sin Docker

```
python -m venv .venv
# Windows:   .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
flask --app app run
```

Abrir **http://localhost:5000**.

## 5. Cómo usar la aplicación

1. **Dashboard.** Seleccionar un archivo `.csv`, `.xlsx` o `.xls` (máximo 30 MB) y subirlo. Para probar, se puede usar `datos/simulados/equipos_simulados.csv`. Al subirlo, la aplicación lo guarda en `uploads/` y corre la evaluación automáticamente. Después muestra el archivo cargado, filas, columnas, si la estructura es la esperada (25 columnas), equipos únicos, registros repetidos, IDs faltantes y la distribución por estado de control.
2. **Universo.** Tabla con una fila por equipo: estado de control, fuentes donde aparece, reglas que falla y severidad máxima. Se puede filtrar por estado de control, país y sistema operativo.
3. **Reglas.** Para cada una de las 14 reglas: cuántos equipos dieron Sí, No, Sin información y No aplica, el total evaluado y la severidad si falla.
4. **Cobertura.** Los chequeos que demuestran que se evaluó el 100% de los registros, cada uno marcado como OK o FALLA.
5. **Gráficas.** Dashboard interactivo con:
   - KPIs: total de equipos, % de discos cifrados, % que cumple la política y % sin visibilidad.
   - Gráfica de los 5 estados de control y gráfica por sistema operativo.
   - Mapa con el % de equipos no cifrados por país. Al dar clic en un país, todo el dashboard se filtra a ese país.
   - Resultados de las 14 reglas (Sí, No, Sin información y No aplica), en el orden del catálogo (C01 a Q06).
   - Filtros por país, sistema operativo y fuente de datos.

   Las gráficas usan Plotly, guardado dentro del proyecto (`static/plotly.min.js` y `static/topojson/`), así que funcionan sin internet.

## 6. Correr los pasos desde la terminal

Todos los comandos se corren desde la carpeta raíz del proyecto y usan los datos simulados por defecto.

| Comando | Qué hace | Resultado |
|---|---|---|
| `python scripts/generar_datos_simulados.py` | Vuelve a generar los datos simulados (semilla 42, siempre salen iguales) | `datos/simulados/equipos_simulados.csv` |
| `python scripts/perfilado.py` | Revisa la calidad del archivo: vacíos, valores raros, duplicados y consistencias. No modifica nada | `salidas/perfilado.md` y `salidas/perfilado_resumen.json` |
| `python scripts/evaluar.py` | Arma el universo y evalúa las 14 reglas | archivos en `salidas/` (sección 9) |
| `python scripts/crear_bd.py` | Crea la base de datos SQLite a partir de `db/esquema.sql` (solo la primera vez) | `datos/bd/proyecto.db` |
| `python scripts/evaluar.py --bd` | Evalúa y además guarda la carga en la base: los 25 campos originales, todas las evaluaciones y el hash SHA-256 del archivo encadenado al de la carga anterior | registro nuevo en `datos/bd/proyecto.db` |
| `python -m unittest discover -s tests -v` | Corre las 12 pruebas del universo y las reglas | OK / FAIL por prueba |

Dentro de Docker, los mismos comandos se corren con `docker compose exec app`, por ejemplo: `docker compose exec app python scripts/evaluar.py`.

## 7. Verificar que la réplica funcionó

Con los datos simulados deben salir estos resultados:

- Pruebas: `Ran 12 tests … OK`.
- `python scripts/evaluar.py`: **5,563 equipos · 14 reglas · 77,882 evaluaciones**, y los seis chequeos de cobertura en `[OK]`.
- En la aplicación, la página **Cobertura** con todos los chequeos en OK y la página **Gráficas** con los KPIs y el mapa.

Si algún chequeo de cobertura falla, `evaluar.py` termina con código de error 1.

## 8. Usar los datos reales

Los datos reales **nunca** se suben al repositorio ni quedan dentro de la imagen de Docker: `.gitignore` y `.dockerignore` excluyen `datos/reales/`, `uploads/`, `salidas/` y la base de datos.

- **Desde la aplicación (recomendado):** subir el archivo en el Dashboard. Se guarda solo en la carpeta local `uploads/`. El archivo se puede subir tal como se exporta, aunque tenga títulos o filas vacías antes de los encabezados.
- **Desde la terminal, con Docker:** antes de `docker compose up`, definir `CARPETA_REALES` con la carpeta de la computadora donde está el archivo. Esa carpeta se monta en el contenedor como **solo lectura**, en `datos/reales/`. Después:
  `docker compose exec -e ARCHIVO_DATOS=datos/reales/<archivo> app python scripts/evaluar.py`
- **Desde la terminal, sin Docker:**
  `ARCHIVO_DATOS=ruta/al/archivo.csv python scripts/evaluar.py`

## 9. Qué produce la evaluación

| Archivo | Contenido |
|---|---|
| `salidas/universo_conciliado.csv` | Una fila por equipo: cobertura, estado de control, número de reglas que falla, cuáles y severidad máxima |
| `salidas/resultados_reglas.csv` | Una fila por (equipo, regla): resultado, detalle y severidad. Con los datos simulados son 77,882 filas |
| `salidas/resumen_reglas.md` | Resumen legible: estados, cobertura por fuente, resultado por regla y chequeos |
| `salidas/resumen_reglas.json` | El mismo resumen; es lo que lee la aplicación |

## 10. Cómo funciona

### 10.1 Lectura y limpieza
El archivo se lee **todo como texto**, para que no cambie ningún valor. Si trae títulos o filas vacías arriba, la herramienta busca sola la fila donde está `EquipoID` (en las primeras 30 filas y en todas las hojas del Excel). Después se limpia una **copia**: el original nunca se modifica. Se unifican los valores que significan "sin dato" ("No disponible", "No diponible", "Sin dato" y celdas vacías) y se corrigen errores de captura conocidos, como "Iinventario macOS". Los valores imposibles, como "Windows 15", se tratan como sin dato y se reportan como hallazgo.

### 10.2 Universo conciliado
Hay una fila por `EquipoID`. Si un ID se repite, se evalúan todos sus registros, pero en el universo el equipo cuenta una sola vez, con su estado **más grave**. Cada equipo queda en **un solo** estado de control, así que los porcentajes siempre suman 100%:

| Estado de control | Condición |
|---|---|
| No cifrado | Estado de Cifrado = Not encrypted |
| Sin visibilidad | No hay estado de cifrado |
| Cifrado fuera de política | Encrypted, pero el detalle de la política no es Success |
| Cifrado, política sin verificar | Encrypted, pero sin detalle de la política |
| Cumple | Encrypted + Success, o Mac cifrada con detalle "No aplica" |

También se reporta en qué fuentes aparece cada equipo (MDM, AD, inventario macOS) y cuántos IDs faltan dentro del rango.

### 10.3 Las 14 reglas
Cada regla se evalúa sobre **todos** los registros y da una de cuatro respuestas: **Sí** (cumple), **No** (no cumple; lleva severidad), **Sin información** (falta el dato) o **No aplica** (la regla no corresponde a ese equipo).

| ID | Regla | Severidad si falla |
|---|---|---|
| C01 | Disco cifrado | Alta |
| C02 | Cifrado conforme a la política | Media |
| C03 | Equipo sin cifrar cumple requisitos para cifrarse | Media |
| C04 | TPM 2 en Windows (no aplica en macOS) | Media |
| V01 | Equipo gestionado en MDM | Alta |
| V02 | Equipo Windows registrado en AD | Media |
| V03 | Actividad en los últimos 90 días | Baja |
| V04 | Usuario responsable asignado | Baja |
| Q01 | EquipoID único | Media |
| Q02 | Fuente de Datos consistente con En MDM / En AD / En MacOS | Baja |
| Q03 | Sistema operativo consistente con versión y TPM | Baja |
| Q04 | País consistente con región | Baja |
| Q05 | Antigüedad en meses consistente con banda | Baja |
| Q06 | Etiqueta "Compliant" de la fuente coincide con nuestro cálculo | Media |

C = cumplimiento (¿está protegido?), V = visibilidad (¿podemos saberlo?), Q = calidad del dato (¿es confiable?).

Para agregar una regla: escribir en `reglas.py` una función que reciba una fila y regrese `(resultado, detalle)`, agregarla a la lista `REGLAS` y agregar un caso en `tests/test_reglas.py`. La regla nueva se evalúa automáticamente sobre todos los equipos y entra en la verificación del 100%.

### 10.4 Verificación del 100%
Al final de cada evaluación se comprueba que:

- el número de evaluaciones sea exactamente registros × reglas;
- cada registro tenga todas las reglas;
- ningún resultado esté vacío o fuera de los cuatro valores;
- toda falla tenga severidad;
- cada equipo esté en un solo estado de control;
- los estados sumen el total del universo.

## 11. Seguridad

- **Solo lectura:** el código no modifica el archivo original, y en Docker la carpeta de datos reales se monta como solo lectura (`:ro`).
- **Sin privilegios:** el contenedor corre con un usuario normal (`usuario_app`), no como administrador.
- **Solo local:** el puerto se publica únicamente en `127.0.0.1`. La aplicación no usa internet, CDN ni servicios externos; Plotly y el mapa están guardados dentro del proyecto.
- **Nada sensible en el repositorio ni en la imagen:** los datos reales, las cargas, las salidas, la base de datos y los secretos están excluidos en `.gitignore` y `.dockerignore`.
- **Carga controlada:** solo se aceptan ciertos tipos de archivo, con un máximo de 30 MB y nombre seguro.
- **Trazabilidad:** con `evaluar.py --bd`, cada carga guarda el hash SHA-256 del archivo y un hash encadenado al de la carga anterior. Si alguien altera una carga vieja, la cadena deja de coincidir.
- **Librerías con versión fija** en `requirements.txt`. Antes de cada entrega se revisan vulnerabilidades con `pip-audit -r requirements.txt`.

## 12. Estructura del repositorio

```
├── app.py                       aplicación web (Flask)
├── config.py                    rutas y las 25 columnas esperadas
├── cargar_datos.py              lectura de CSV / Excel como texto, con detección de encabezados
├── universo.py                  limpieza y universo conciliado
├── reglas.py                    las 14 reglas, evaluación y verificación del 100%
├── scripts/
│   ├── generar_datos_simulados.py
│   ├── perfilado.py
│   ├── crear_bd.py
│   └── evaluar.py
├── tests/test_reglas.py         12 pruebas (unittest)
├── templates/                   páginas HTML (Dashboard, Universo, Reglas, Cobertura, Gráficas)
├── static/                      estilos, Plotly y mapa (topojson)
├── db/esquema.sql               tablas: cargas, equipos, resultados, reportes
├── datos/simulados/             datos simulados y cómo se generan
├── docs/                        diccionario, modelo de datos, supuestos, stack
├── uploads/                     archivos subidos desde la aplicación (no se suben al repo)
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 13. Documentación

| Archivo | Contenido |
|---|---|
| `docs/diccionario_datos.csv` | Qué significa cada columna |
| `docs/modelo_datos.md` | Modelo de la base de datos |
| `docs/dudas_y_supuestos.md` | Dudas para FEMSA y supuestos de trabajo |
| `docs/stack.md` | Herramientas, versiones y reglas del equipo |
| `datos/simulados/LEEME_datos_simulados.md` | Cómo se generan los datos simulados |

## 14. Siguientes pasos

- **Supuestos por validar.** Los supuestos de `docs/dudas_y_supuestos.md` y las severidades de las reglas son una propuesta del equipo y FEMSA tiene que validarlos.
- **Historial y alertas.** La aplicación muestra la última evaluación. Con `evaluar.py --bd` ya se guarda cada carga con su hash SHA-256 encadenado; el siguiente paso es comparar cortes desde la aplicación, verificar la cadena de hashes y generar alertas cuando un equipo deja de estar cifrado.
- **Reporte firmado y excepciones.** Exportar el dashboard como PDF con firma digital y permitir marcar equipos como excepción autorizada (quién la aprobó y hasta cuándo).

## Equipo

Diana Gabriela Rivera Reyes · Aranza Narcia González · María Ximena Peña Hernández · Cecilia Correa Gálvez · Patricio Hernández Campuzano

Tecnológico de Monterrey · Aplicación de criptografía y seguridad · 2026
