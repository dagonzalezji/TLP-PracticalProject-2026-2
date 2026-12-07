# Guión Oficial para Video de Integración Final - Actividad 6 (Proyecto Unificado)

**Asignatura:** Teoría de Lenguajes de Programación (TLP 2026-2S)  
**Integrantes del Equipo (50% / 50%):** David Gonzalez & Daniel David Florez Bocanegra  
**Duración Estimada:** 3 a 4 minutos  
**Herramienta recomendada de grabación en Mac:** `Cmd + Shift + 5` (*Grabar pantalla seleccionada*) o *QuickTime Player* -> *Nueva grabación de pantalla*.

---

## 1. Preparación Antes de Grabar

1. **Disposición de Pantalla:**
   - **Izquierda:** Terminal ubicada en `/Users/davidgonzalez/Desktop/TLP 2026-2/tlp` (con fuente legible).
   - **Derecha:** Ventana gráfica de Tkinter que se abrirá con cada juego.
2. **Importante:** Todos los juegos se ejecutarán usando **exactamente los mismos archivos** `compiler.py` y `runtime.py` mediante `./jugar.sh <juego>` (o `jugar.bat <juego>` en Windows), sin modificar una sola línea de Python entre ejecuciones.
3. **Al finalizar la grabación:** Sube el video a YouTube (Oculto/Público) o Google Drive (con acceso público) y pega el enlace en la sección `VIDEO DE INTEGRACION` del archivo `README.txt` antes de cargar `ProyectoFinal.zip` en Moodle.

---

## 2. Cronograma y Escenas Paso a Paso

### Escena 1: Presentación de la Arquitectura Unificada (0:00 - 0:30)
* **Acción en Pantalla:**
  1. Mostrar en la terminal la estructura del proyecto (`ls -la`, `ls games/`, `ls "gramaticas bnf/"`) señalando `compiler.py`, `runtime.py`, `MANUAL.txt`, `README.txt`, `brickscript_master.bnf` y la colección completa en `games/`.
  2. Abrir brevemente `runtime.py` o mencionar el polimorfismo de `ModuloJuego` -> `ModuloTetris`, `ModuloSnake`, `ModuloTanks` registrados en `MODULOS_JUEGO`.
* **Guión de Voz / Locución:**
  > *"Cordial saludo. En este video presentamos la Actividad 6: Integración Total y Proyecto Unificado de BrickScript, realizada por David Gonzalez y Daniel Florez. Como pueden ver en nuestro repositorio, contamos con un único compilador, un motor de ejecución polimórfico desacoplado por módulos según el GAME_TYPE, nuestra Gramática Maestra unificada y toda la colección de juegos en la carpeta games. A continuación demostraremos los cuatro escenarios de retrocompatibilidad sin modificar el código Python entre ninguno de ellos."*

---

### Escena 2: Escenario A — Juegos Originales (`tetris_viejo` y `snake`) (0:30 - 1:15)
* **Acción en Pantalla:**
  1. Ejecutar en terminal:
     ```bash
     ./jugar.sh tetris_viejo
     ```
  2. Mostrar la compilación exitosa y la ventana de Tetris Clásico (`MODO: CLASICO`, piezas estándar en cian por defecto). Mover y rotar una o dos piezas con las flechas. Presionar `Q` para salir.
  3. Ejecutar en terminal:
     ```bash
     ./jugar.sh snake
     ```
  4. Mostrar que compila y arranca en `NIVEL: BABY` por defecto (`FORMA: RECTANGULAR`), sin veneno ni nubes. Mover la serpiente con las flechas y comer una fruta. Presionar `Q` para salir.
* **Guión de Voz / Locución:**
  > *"Iniciamos con el Escenario A: los archivos originales. Ejecutamos ./jugar.sh tetris_viejo. El compilador procesa el archivo minimalista sin atributos de color ni probabilidades, aplicando valores por defecto y activando el ModuloTetris en modo clásico. Ahora ejecutamos ./jugar.sh snake, el cual no define bloque LEVELS; el motor detecta la ausencia de niveles y activa automáticamente el modo BABY clásico, manteniendo su simplicidad inicial."*

---

### Escena 3: Escenario B — Tetris Extendido / Reborn (`tetris`) (1:15 - 1:50)
* **Acción en Pantalla:**
  1. Ejecutar en terminal:
     ```bash
     ./jugar.sh tetris
     ```
  2. Señalar en la barra lateral `MODO: REBORN`.
  3. Mostrar las piezas con colores personalizados (`#00FFFF`, `#FFA500`, `#800080`, etc.), rotaciones completas de 4 estados con la flecha `Arriba` y cómo se limpian líneas sumando puntos (+100). Presionar `Q` para salir.
* **Guión de Voz / Locución:**
  > *"Pasamos al Escenario B: la versión extendida de Tetris. Ejecutamos ./jugar.sh tetris usando exactamente el mismo compilador y runtime. Aquí el ModuloTetris lee los colores hexadecimales personalizados, los pesos probabilísticos CHANCE, las rotaciones completas de cuatro estados y habilita la pieza especial Power-Up tras limpiar dos líneas."*

---

### Escena 4: Escenario C — Snake Evolucionado (`snake_evolved`) (1:50 - 2:35)
* **Acción en Pantalla:**
  1. Ejecutar en terminal:
     ```bash
     ./jugar.sh snake_evolved
     ```
  2. Mostrar el inicio en `BABY` con segmentos circulares.
  3. Presionar `T` y luego `C` para alternar la geometría entre triángulos y círculos.
  4. Presionar `2` para pasar a `ENTUSIASTA` (aparece fruta venenosa morada y estrella dorada), y pulsar `P` para mostrar el State Manager `★ NO MORIR ★`.
  5. Presionar `3` para pasar a `NYAN_CAT` y mostrar la cabeza de gato, la cola multicolor arcoíris y las 3 nubes obstáculo. Presionar `Q` para salir.
* **Guión de Voz / Locución:**
  > *"Continuamos con el Escenario C: Snake Evolucionado. Ejecutamos ./jugar.sh snake_evolved. El ModuloSnake carga la geometría circular, los tres niveles configurados y el State Manager del Power-Up 'No Morir'. Al cambiar a Entusiasta y Nyan Cat vemos la fruta venenosa, la estrella dorada de invulnerabilidad, las tres nubes obstáculo, la cabeza de Nyan Cat y la cola arcoíris en movimiento."*

---

### Escena 5: Escenario D — Brick Tanks con Final Boss (`tanks`) (2:35 - 3:25)
* **Acción en Pantalla:**
  1. Ejecutar en terminal:
     ```bash
     ./jugar.sh tanks
     ```
  2. Mostrar el tanque jugador cian (`PLAYER_TANK`), los enemigos diferenciados (`SCOUT` rojo, `HEAVY` morado, `SNIPER` ámbar), los muros de ladrillo y acero.
  3. Disparar con `ESPACIO` para destruir un muro de ladrillo o un enemigo.
  4. Pulsar `H` y recoger el martillito para mostrar la recuperación de vida.
  5. Pulsar `B` para disparar `ON_TARGET_SCORE` y mostrar la aparición del Final Boss `MEGA_FORTRESS` (matriz 3x3, barra de 10 HP).
  6. Disparar al Boss (y usar `K` si se desea agilizar) hasta llevar su HP a 0 y mostrar en pantalla el cartel `★ ¡VICTORIA TOTAL! ★ - FINAL BOSS DERROTADO`. Presionar `Q` para salir.
* **Guión de Voz / Locución:**
  > *"Finalmente, ejecutamos el Escenario D: Brick Tanks con ./jugar.sh tanks. Aquí se activa el ModuloTanks. Vemos la distinción semántica entre nuestro tanque jugador cian y los múltiples tipos de enemigos, la destrucción de muros de ladrillo con proyectiles, la recolección del martillito de reparación y, al dispararse el evento TARGET_SCORE, la aparición de la fortaleza Final Boss 3x3 con su barra de vida independiente. Al reducir su resistencia a cero, obtenemos el mensaje de Victoria Total."*

---

### Escena 6: Suite Automatizada y Cierre (3:25 - 3:45)
* **Acción en Pantalla:**
  1. En la terminal, ejecutar la prueba integral unificada:
     ```bash
     python3 scratch/test_actividad6.py
     ```
  2. Mostrar en pantalla que todos los escenarios A, B, C y D, el polimorfismo del runtime y la tolerancia del compilador pasan al 100%.
* **Guión de Voz / Locución:**
  > *"Por último, ejecutamos nuestra suite automatizada de integración que valida en conjunto los cuatro escenarios, el compilador único y el motor polimórfico, aprobando el 100% de las pruebas. Con esto demostramos la estabilidad y retrocompatibilidad total del ecosistema BrickScript. Muchas gracias."*
