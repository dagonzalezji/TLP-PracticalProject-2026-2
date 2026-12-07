# Análisis Técnico Detallado - Integración Total y Proyecto Unificado (Actividad 6)

**Integrantes del Equipo (Participación Equitativa 50% - 50%):** David Gonzalez & Daniel David Florez Bocanegra  
**Asignatura:** Teoría de Lenguajes de Programación (TLP 2026-2S)  
**Proyecto:** Ecosistema BrickScript Unificado (`ProyectoFinal.zip`)

---

## 1. Objetivo y Alcance de la Actividad 6

La **Actividad 6: Integración Total y Proyecto Unificado [10%]** consolida el repositorio definitivo de **BrickScript**, demostrando que un único compilador ([compiler.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/compiler.py)) y un único motor de ejecución polimórfico ([runtime.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/runtime.py)) operan con retrocompatibilidad absoluta sobre los 4 escenarios requeridos sin modificar código Python entre ejecuciones:

- **Escenario A (Originales):** `games/tetris_viejo.brick` y `games/snake.brick`.
- **Escenario B (Tetris Extendido / Reborn):** `games/tetris.brick` (rotaciones de 4 estados, colores, `CHANCE`, Power-Up 1x1).
- **Escenario C (Snake Evolucionado):** `games/snake_evolved.brick` (3 niveles, geometrías circulares/triangulares, veneno, nubes, Nyan Cat, Power-Up "No Morir").
- **Escenario D (Brick Tanks):** `games/tanks.brick` (etiquetas semánticas `PLAYER`/`ENEMY`, proyectiles `BULLET`, muros destructibles, martillito `HAMMER`, `BOSS` 3x3 y victoria).

---

## 2. Compilador Único y Flexible (`compiler.py`)

### 2.1. Reutilización mediante Helper Compartido (`_parsear_propiedades_y_estados`)
En [compiler.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/compiler.py), se unificó el análisis de atributos `CLAVE: VALOR` y matrices `STATE N: [...]` de `DEFINE SHAPE` y `BOSS` en un método compartido `_parsear_propiedades_y_estados()`, evitando duplicación de código entre `parsear_shape()` y `parsear_boss()`.

### 2.2. Tolerancia de Etiquetas y Valores por Defecto (`_normalizar_defaults`)
Para garantizar que ningún archivo antiguo falle por falta de etiquetas modernas ni un archivo mezclado falle por etiquetas ajenas, `Parser.parse()` invoca `self._normalizar_defaults()`:

```python
PROPIEDADES_POR_JUEGO = {
    'TETRIS': {'COLOR', 'CHANCE', 'TYPE'},
    'SNAKE': {'TYPE', 'COLOR', 'DURATION', 'CHANCE'},
    'TANKS': {'TYPE', 'COLOR', 'HP', 'DAMAGE', 'SPEED', 'POINTS', 'HEAL', 'DESTRUCTIBLE'}
}
```

1. **Filtrado tolerante de propiedades no usadas:** Si un `.brick` declara etiquetas ajenas a su `GAME_TYPE` (por ejemplo, `CHANCE` dentro de `TANKS` o `HP` dentro de `TETRIS`), el parser las lee sintácticamente sin error y `_normalizar_defaults()` descarta las que no aplican al módulo destino.
2. **Asignación de valores por defecto retrocompatibles:**
   - Si falta `GAME_GRID`, asigna `[10, 20]` (Tetris), `[18, 18]` (Snake) o `[20, 20]` (Tanks).
   - Para `SNAKE` sin bloque `LEVELS` (como `snake.brick` original), preserva `ast['levels'] = {}` (retrocompatibilidad estricta) y registra `config['default_level'] = 'BABY'` y `config['default_tick_speed'] = 0.15`.
   - Para `TETRIS` sin `COLOR` o `CHANCE` (como `tetris_viejo.brick`), registra `config['default_color'] = '#00FFFF'` y `config['default_chance'] = 10`.
   - Para `TANKS` sin `TARGET_SCORE`, registra `config['target_score'] = 300`.

---

## 3. Motor de Ejecución Polimórfico (`runtime.py`)

### 3.1. Desacoplamiento mediante Patrón Strategy (`ModuloJuego`)
Anteriormente, `Juego` mezclaba condicionales `if self.tipo_juego == ...` dentro de `game_loop`, `dibujar`, `manejar_input_gui` y `ejecutar_evento`. En la versión final de [runtime.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/runtime.py), se desacopló por completo cada juego en su propio módulo polimórfico heredado de `ModuloJuego`:

```
                      ┌─────────────────────┐
                      │     ModuloJuego     │
                      │ (Interfaz Base ABC) │
                      └──────────┬──────────┘
           ┌─────────────────────┼─────────────────────┐
           ▼                     ▼                     ▼
┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
│    ModuloTetris     │ │     ModuloSnake     │ │     ModuloTanks     │
│ - Spawn ponderado   │ │ - Niveles (Baby/    │ │ - Jugador/Enemigos  │
│ - Rotacion 4 est.   │ │   Entusiasta/Nyan)  │ │ - Balistica/Muros   │
│ - PowerUp 2 lineas  │ │ - Nubes/Veneno/Star │ │ - Martillo y Boss   │
└─────────────────────┘ └─────────────────────┘ └─────────────────────┘
```

### 3.2. Registro Dinámico por `GAME_TYPE` (`MODULOS_JUEGO`)
En [runtime.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/runtime.py), la detección en tiempo de arranque se realiza mediante una tabla de despacho polimórfica:

```python
MODULOS_JUEGO = {
    'TETRIS': ModuloTetris,
    'SNAKE': ModuloSnake,
    'TANKS': ModuloTanks
}
```

Dentro de `Juego.__init__()`:
1. Lee `self.tipo_juego = self.datos_juego.get('tipo_juego', 'TETRIS')`.
2. Selecciona e instancia el módulo: `clase_modulo = MODULOS_JUEGO.get(self.tipo_juego, ModuloTetris)` y `self.modulo = clase_modulo(self)`.
3. Configura la barra lateral con `self.modulo.texto_controles()` y `self.modulo.configurar_barra_lateral()`.

### 3.3. Ciclo Principal y Renderizado sin Bifurcaciones
Los métodos centrales de `Juego` delegan directamente al módulo polimórfico activo:
- `game_loop()` llama `self.modulo.actualizar_loop()`.
- `manejar_input_gui(event)` llama `self.modulo.manejar_tecla(key)`.
- `dibujar()` actualiza la puntuación global, delega la barra lateral a `self.modulo.actualizar_hud()` y el canvas a `self.modulo.dibujar_entidades()`.
- `ejecutar_evento(nombre_evento)` procesa acciones globales (`INCREASE_SCORE`, `GAME_OVER`, `VICTORY`) y delega las específicas a `self.modulo.ejecutar_accion(verbo, objeto, accion)`.

Además, `Juego.__getattr__` y `Juego.__setattr__` redirigen de manera transparente atributos y métodos propios de cada módulo (por ejemplo, `nivel_actual`, `cambiar_nivel`, `player_hp`, `tanks_mover_balas`), preservando compatibilidad binaria con todas las suites de prueba de actividades anteriores (`test_actividad4.py` y `test_actividad5.py`).

---

## 4. Gramática Maestra Unificada y Gramáticas Individuales

En el directorio [gramaticas bnf/](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/gramaticas%20bnf/) se mantuvieron todas las gramáticas específicas por juego (`tetris.bnf`, `snake.bnf`, `snake_evolved.bnf`, `tanks.bnf`) y se añadió la **Gramática Maestra**:
- [gramaticas bnf/brickscript_master.bnf](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/gramaticas%20bnf/brickscript_master.bnf)

Esta gramática formaliza la sintaxis unificada del lenguaje BrickScript completo:
- Cabecera polimórfica `<tipo_juego> ::= "GAME_TYPE" ("TETRIS" | "SNAKE" | "TANKS")` y `<grid_opcional>`.
- Bloques opcionales `<bloque_levels>` y `<bloque_target_score>`.
- Propiedades unificadas de `DEFINE SHAPE` (`COLOR`, `CHANCE`, `TYPE`, `DURATION`, `HP`, `DAMAGE`, `SPEED`, `POINTS`, `HEAL`, `DESTRUCTIBLE`).
- Bloque `<bloque_boss_opcional>` para entidades multicelda.
- Catálogo completo de eventos `<nombre_evento>` y verbos `<accion>`.

---

## 5. Verificación Integral de los 4 Escenarios

Se diseñó la suite automatizada [scratch/test_actividad6.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/scratch/test_actividad6.py) junto con las suites previas [scratch/test_actividad4.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/scratch/test_actividad4.py) y [scratch/test_actividad5.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/scratch/test_actividad5.py), validando:

1. **Escenario A (`tetris_viejo.brick` y `snake.brick`):** Compilación con valores por defecto, `ModuloTetris` en modo clásico (`#00FFFF`, peso `10`) y `ModuloSnake` en modo `BABY` (`0.15s`, sin veneno ni nubes).
2. **Escenario B (`tetris.brick`):** `ModuloTetris` detecta `CHANCE`, `COLOR` personalizado, rotaciones de 4 estados y pieza `POWERUP_PIECE` tras limpiar 2 líneas.
3. **Escenario C (`snake_evolved.brick`):** `ModuloSnake` con `BABY` -> `ENTUSIASTA` -> `NYAN_CAT`, formas `CIRCULAR`/`TRIANGULAR`, veneno, nubes y State Manager "No Morir".
4. **Escenario D (`tanks.brick`):** `ModuloTanks` con `PLAYER_TANK`, 3 variantes enemigas, muros destructibles/acero, `HAMMER`, `TARGET_SCORE` -> `BOSS MEGA_FORTRESS` y estado `VICTORY`.
5. **Tolerancia de etiquetas cruzadas:** Compilación exitosa de un `.brick` sintético que incluye etiquetas ajenas (ej. `CHANCE` dentro de `GAME_TYPE TANKS`), verificando que el compilador las ignora sin fallar.

---

## 6. Matriz de Aportes del Equipo (50% - 50%)

- **David Gonzalez (50%):** Diseño de la Gramática Maestra `brickscript_master.bnf`, refactorización del compilador único (`_parsear_propiedades_y_estados`, `_normalizar_defaults`), diseño de la jerarquía polimórfica `ModuloJuego` en `runtime.py`, elaboración de `MANUAL.txt` y suite de validación integral `test_actividad6.py`.
- **Daniel David Florez Bocanegra (50%):** Desacoplamiento y migración de los módulos `ModuloTetris`, `ModuloSnake` y `ModuloTanks`, pruebas cruzadas de los 4 escenarios (A, B, C y D), elaboración de `README.txt` (Manual de Usuario Final) y estructuración del guion de video de integración `GUION_VIDEO_DEMO_ACT6.md`.
