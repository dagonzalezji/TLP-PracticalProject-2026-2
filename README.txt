===============================================================================
          BRICKSCRIPT - MANUAL DE USUARIO FINAL (README.txt)
          Proyecto Unificado: Tetris, Snake y Brick Tanks
===============================================================================
Asignatura: Teoria de Lenguajes de Programacion (TLP 2026-2S)
Integrantes (Participacion Equitativa 50% - 50%):
  - David Gonzalez (50%)
  - Daniel David Florez Bocanegra (50%)

-------------------------------------------------------------------------------
VIDEO DE INTEGRACION Y DEMOSTRACION FINAL
-------------------------------------------------------------------------------
Link del Video de Integracion (YouTube / Google Drive):
[PEGAR AQUI EL LINK DE YOUTUBE O GOOGLE DRIVE DEL VIDEO DE INTEGRACION]
(Nota: Ver GUION_VIDEO_DEMO_ACT6.md para el guion completo paso a paso).

===============================================================================
1. REQUISITOS E INICIO RAPIDO
===============================================================================
* Requisitos: Python 3 con libreria estandar Tkinter instalada.
  - En Ubuntu/Debian: sudo apt install python3-tk
  - En macOS / Windows: Incluido con la instalacion oficial de Python 3.

* Como compilar y jugar desde la terminal:
  - En Windows (CMD / PowerShell):
      jugar.bat <nombre_del_juego>

  - En macOS / Linux (Bash):
      ./jugar.sh <nombre_del_juego>

  - Ejecucion manual paso a paso (cualquier SO):
      python3 compiler.py games/<nombre_del_juego>.brick
      python3 runtime.py games/<nombre_del_juego>.json

===============================================================================
2. CATALOGO DE JUEGOS Y COMO JUGAR CADA UNO
===============================================================================

-------------------------------------------------------------------------------
ESCENARIO A1: TETRIS ORIGINAL (tetris_viejo)
-------------------------------------------------------------------------------
* Comando:
    jugar.bat tetris_viejo   (Windows)  |  ./jugar.sh tetris_viejo (Mac/Linux)
* Descripcion:
    Version clasica minimalista de Tetris con 3 piezas basicas (I, L, T),
    sin atributos de color ni probabilidades personalizadas (usa valores por
    defecto del motor). Ideal para verificar la retrocompatibilidad inicial.
* Controles:
    - Flecha Izquierda / Derecha : Mover pieza lateralmente.
    - Flecha Abajo               : Acelerar caida de la pieza.
    - Flecha Arriba              : Rotar pieza.
    - Tecla Q                    : Salir del juego.

-------------------------------------------------------------------------------
ESCENARIO B: TETRIS REBORN / EXTENDIDO (tetris)
-------------------------------------------------------------------------------
* Comando:
    jugar.bat tetris         (Windows)  |  ./jugar.sh tetris       (Mac/Linux)
* Descripcion:
    Version evolucionada con las 7 piezas clasicas completas (I, L, T, O, S, Z),
    rotaciones completas de 4 estados, colores hexadecimales personalizados,
    pesos probabilisticos (CHANCE) y una pieza especial Power-Up 1x1 blanca
    que aparece automaticamente tras limpiar 2 lineas para rellenar huecos.
* Controles:
    - Flecha Izquierda / Derecha : Mover pieza.
    - Flecha Abajo               : Bajar mas rapido.
    - Flecha Arriba              : Rotar pieza (4 estados).
    - Tecla Q                    : Salir del juego.

-------------------------------------------------------------------------------
ESCENARIO A2: SNAKE ORIGINAL (snake)
-------------------------------------------------------------------------------
* Comando:
    jugar.bat snake          (Windows)  |  ./jugar.sh snake        (Mac/Linux)
* Descripcion:
    Version clasica original de Snake en cuadricula 18x18 sin bloque LEVELS.
    El motor polimorfico detecta la ausencia de niveles y activa de forma
    automatica el modo BABY retrocompatible (velocidad 0.15s, sin veneno
    ni nubes obstaculo).
* Controles:
    - Flechas (Arriba, Abajo, Izq, Der) : Cambiar direccion de la serpiente.
    - Tecla Q                           : Salir del juego.

-------------------------------------------------------------------------------
ESCENARIO C: SNAKE EVOLVED (snake_evolved)
-------------------------------------------------------------------------------
* Comando:
    jugar.bat snake_evolved  (Windows)  |  ./jugar.sh snake_evolved (Mac/Linux)
* Descripcion:
    Snake multinivel con formas geometricas configurables (circulos y
    triangulos), frutas venenosas moradas, Power-Up dorado "No Morir"
    (invulnerabilidad temporal de 6 segundos) y nubes obstaculo fijas.
    Niveles:
      1. BABY (0 pts, 0.15s)       : Modo clasico seguro.
      2. ENTUSIASTA (30 pts, 0.10s): Activa fruta venenosa (-10 pts) y Power-Up.
      3. NYAN_CAT (80 pts, 0.05s)  : Cabeza de gato, cola arcoiris animada y
         3 nubes obstaculo (si chocas con puntos los pierdes todos; con 0 pts
         es Game Over inmediato).
* Controles:
    - Flechas       : Mover serpiente.
    - Teclas 1/2/3  : Cambiar manualmente entre BABY, ENTUSIASTA y NYAN_CAT.
    - Tecla P       : Activar Power-Up "No Morir" (demostracion).
    - Tecla V       : Generar fruta venenosa en el mapa.
    - Teclas C/T/R  : Alternar geometria entre Circular, Triangular y Rectangular.
    - Tecla Q       : Salir del juego.

-------------------------------------------------------------------------------
ESCENARIO D: BRICK TANKS (tanks)
-------------------------------------------------------------------------------
* Comando:
    jugar.bat tanks          (Windows)  |  ./jugar.sh tanks        (Mac/Linux)
* Descripcion:
    Juego integral de combate de tanques en cuadricula 20x20. Controlas al
    PLAYER_TANK (cian, 100 HP) frente a tres clases de tanques enemigos
    (Scout rojo, Heavy morado de 2 HP, Sniper ambar) en un mapa tactico con
    muros de ladrillo destructibles y pilares de acero indestructibles.
    Al destruir enemigos pueden aparecer martillitos dorados que restauran
    +25 HP. Al alcanzar 300 puntos emerge el Final Boss (MEGA_FORTRESS,
    matriz 3x3 con 10 HP y rafagas de 25 de danio). Derrotarlo muestra la
    pantalla de Victoria Total.
* Controles:
    - Flechas        : Orientar canon y desplazar tanque en 4 direcciones.
    - Barra Espacio  : Disparar proyectil balistico.
    - Teclas 1/2/3   : Cambiar velocidad (1: Lento 6x recomendado, 2: Medio, 3: Rapido).
    - Teclas + / -   : Ajuste fino de velocidad en tiempo real.
    - Tecla H        : Spawnear martillito de reparacion (+25 HP).
    - Tecla B        : Invocar al Final Boss inmediatamente (ON_TARGET_SCORE).
    - Tecla K        : Aplicar impacto critico de prueba al Final Boss (-3 HP).
    - Tecla Q        : Salir del juego.

===============================================================================
3. VERIFICACION AUTOMATIZADA DE RETROCOMPATIBILIDAD
===============================================================================
Puedes verificar de forma automatica todos los escenarios (A, B, C y D)
ejecutando la suite de pruebas unificada:
    python3 scratch/test_actividad6.py
===============================================================================
