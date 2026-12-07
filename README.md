# BrickScript - Proyecto Unificado (Actividad 6)

**Asignatura:** Teoría de Lenguajes de Programación (TLP 2026-2S)  
**Integrantes (50% / 50%):** David Gonzalez & Daniel David Florez Bocanegra

BrickScript es un Lenguaje de Dominio Específico (DSL) para videojuegos de cuadrícula 2D que unifica un compilador único ([compiler.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/compiler.py)) y un motor polimórfico ([runtime.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/runtime.py)) capaces de compilar y ejecutar sin modificaciones entre sí:
- **Escenario A (Originales):** `tetris_viejo.brick` y `snake.brick`
- **Escenario B (Remake Tetris):** `tetris.brick` (rotaciones, colores, `CHANCE`, Power-Up 1x1)
- **Escenario C (Remake Snake):** `snake_evolved.brick` (3 niveles, geometrías, veneno, nubes, Nyan Cat, Power-Up "No Morir")
- **Escenario D (Nuevo Juego):** `tanks.brick` (distinción semántica `PLAYER`/`ENEMY`, muros, martillito, `BOSS` 3x3 y victoria)

## Uso Rápido

En macOS / Linux:
```bash
./jugar.sh tetris_viejo
./jugar.sh tetris
./jugar.sh snake
./jugar.sh snake_evolved
./jugar.sh tanks
```

En Windows:
```bat
jugar.bat tetris_viejo
jugar.bat tetris
jugar.bat snake
jugar.bat snake_evolved
jugar.bat tanks
```

## Documentación y Guías

- [README.txt](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/README.txt): Manual de Usuario Final (controles, juegos y enlace de video).
- [MANUAL.txt](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/MANUAL.txt): Manual Técnico (cómo agregar nuevos juegos y referencia de etiquetas).
- [gramaticas bnf/brickscript_master.bnf](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/gramaticas%20bnf/brickscript_master.bnf): Gramática Maestra Unificada.
- [TECHNICAL_DETAILS_ACT6.md](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/TECHNICAL_DETAILS_ACT6.md): Análisis técnico detallado de la integración total.
- [GUION_VIDEO_DEMO_ACT6.md](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/GUION_VIDEO_DEMO_ACT6.md): Guion paso a paso para el Video de Integración.
