# Análisis Técnico Detallado - Implementación "Brick Tanks" (Actividad 5)
**Integrantes del Equipo (Participación Equitativa 50% - 50%):** David Gonzalez & Daniel David Florez Bocanegra  
**Asignatura:** Teoría de Lenguajes de Programación (TLP 2026-2S)  
**Proyecto:** Ecosistema BrickScript - Motor de Videojuegos DSL

---

## 1. Introducción y Objetivos de la Actividad

La **Actividad 5: Diseño Integral de "Brick Tanks" [30%]** plantea el desafío de diseñar e implementar desde cero un videojuego de combate de tanques en 2D basado en cuadrícula (*grid-based combat*) utilizando el lenguaje de dominio específico (*DSL*) BrickScript.

Los requerimientos fundamentales abordados son:
1. **Distinción Semántica Rigurosa:** Diferenciación inequívoca entre el tanque del jugador y múltiples variantes de tanques enemigos directamente desde la gramática formal y el compilador, evitando cualquier ambigüedad en el runtime.
2. **Sistema Balístico y Escenario Destructible:** Modelado de proyectiles (`BULLET`) con movimiento autónomo, colisiones celda a celda, destrucción de muros de ladrillo (`BRICK_WALL`) e indestructibilidad de muros de acero (`STEEL_WALL`).
3. **Mecánica de Recuperación de Resistencia:** Ítem aleatorio tipo martillito (`HAMMER`) que restaura puntos de vida al ser recolectado por el tanque jugador.
4. **Entidad Colosal "Final Boss":** Formalización de una regla gramatical `BOSS` para definir una fortaleza o súper tanque de matriz 3x3, con elevada resistencia (HP), daño masivo superior (25 HP vs 10 HP normal), transición por puntuación (`ON TARGET_SCORE`) y culminación en un estado ceremonial de victoria (`ON VICTORY`).
5. **Retrocompatibilidad Total:** Garantía absoluta de que el mismo compilador (`compiler.py`) y el mismo motor de ejecución (`runtime.py`) ejecutan sin alterar una sola línea de código los juegos anteriores: Tetris clásico, Tetris Reborn, Snake clásico y Snake Evolved.

---

## 2. Literal A: Especificación del Tanque Jugador y Enemigos

### A.1. Gramática Formal y Etiquetas Semánticas

En el archivo de gramática formal [gramaticas bnf/tanks.bnf](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/gramaticas%20bnf/tanks.bnf), se formalizó la regla `<propiedad_shape>` extendida con el atributo `<tipo_entidad>`:

```bnf
<propiedad_shape> ::= "TYPE" ":" <tipo_entidad>
                    | "COLOR" ":" <hex_color>
                    | "HP" ":" <numero>
                    | "DAMAGE" ":" <numero>
                    | "SPEED" ":" <decimal_o_num>
                    | "POINTS" ":" <numero>
                    | "HEAL" ":" <numero>
                    | "DESTRUCTIBLE" ":" <numero>

<tipo_entidad>    ::= "PLAYER" | "ENEMY" | "BULLET" | "ITEM" | "WALL" | "OBSTACLE"
```

### A.2. Definición Declarativa en `games/tanks.brick`

El código fuente `.brick` define las propiedades intrínsecas de cada entidad:

```brick
DEFINE SHAPE PLAYER_TANK:
  TYPE: PLAYER
  COLOR: #00E5FF
  HP: 100
  DAMAGE: 1
  SPEED: 1
  STATE 1:
    [1]
END

DEFINE SHAPE ENEMY_SCOUT:
  TYPE: ENEMY
  COLOR: #EF4444
  HP: 1
  POINTS: 50
  DAMAGE: 10
  SPEED: 2
  STATE 1:
    [1]
END

DEFINE SHAPE ENEMY_HEAVY:
  TYPE: ENEMY
  COLOR: #8B5CF6
  HP: 2
  POINTS: 100
  DAMAGE: 20
  SPEED: 1
  STATE 1:
    [1]
END

DEFINE SHAPE ENEMY_SNIPER:
  TYPE: ENEMY
  COLOR: #F59E0B
  HP: 1
  POINTS: 75
  DAMAGE: 15
  SPEED: 3
  STATE 1:
    [1]
END
```

### A.3. Diferenciación en el Código del Runtime (`runtime.py`)

La diferenciación en [runtime.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/runtime.py) se ejecuta de forma desacoplada y orientada a datos:

1. **El Tanque Jugador:**
   - Se parametriza a partir de la forma con `TYPE: PLAYER` o `PLAYER_TANK`.
   - Control interactivo exclusivo mediante teclado: flechas direccionales para orientar el chasis/cañón y desplazarse; barra espaciadora (`SPACE`) para disparar.
   - Mantiene variables dedicadas: `self.player_x`, `self.player_y`, `self.player_dir`, `self.player_hp` (inicialmente 100 HP) y `self.cooldown_disparo_jugador`.
   - Visualización: Color cian brillante (`#00E5FF`), torreta central con relieve azul y barra de vida gráfica en el marco lateral de la interfaz:
     ```python
     hp_pct = max(0, min(100, int((self.player_hp / float(self.player_max_hp)) * 100)))
     bloques = hp_pct // 10
     barra = "█" * bloques + "░" * (10 - bloques)
     color_hp = '#10B981' if hp_pct > 50 else ('#F59E0B' if hp_pct > 25 else '#EF4444')
     self.label_nivel.config(text="VIDA JUGADOR\n[{}]\n{}/{} HP".format(barra, self.player_hp, self.player_max_hp), fg=color_hp)
     ```

2. **Los Tanques Enemigos:**
   - Se instancian en la lista dinámica `self.enemigos` a partir del diccionario `self.enemy_templates`.
   - Cada enemigo posee su identificador unívoco `id`, tipo (`SCOUT`, `HEAVY`, `SNIPER`), coordenadas independientes `(x, y)`, vector de avance `dir`, resistencia `hp` y recompensa en puntuación (`points`).
   - **Variaciones Cromáticas y Funcionales:**
     - `ENEMY_SCOUT`: Rojo carmesí (`#EF4444`), 1 HP, velocidad rápida, daño moderado (10 HP), recompensa 50 pts.
     - `ENEMY_HEAVY`: Púrpura acorazado (`#8B5CF6`), 2 HP (requiere dos impactos directos), velocidad pesada, daño alto (20 HP), recompensa 100 pts.
     - `ENEMY_SNIPER`: Ámbar/Amarillo (`#F59E0B`), 1 HP, cadencia alta (daño 15 HP), recompensa 75 pts.

3. **Inteligencia Artificial de Persecución y Combate:**
   En el método `tanks_actualizar_enemigos()`:
   ```python
   dx_jug = self.player_x - enemigo['x']
   dy_jug = self.player_y - enemigo['y']
   if random.random() < 0.6:
       if abs(dx_jug) > abs(dy_jug):
           dir_deseada = (1, 0) if dx_jug > 0 else (-1, 0)
       else:
           dir_deseada = (0, 1) if dy_jug > 0 else (0, -1)
   else:
       dir_deseada = random.choice(direcciones)
   ```
   Los enemigos evitan colisiones con muros (`self.paredes`), con otros tanques y con el Final Boss, y disparan proyectiles balísticos autónomos hacia la posición del jugador mediante `tanks_disparo_enemigos()`.

---

## 3. Literal B: Mecánica del Ítem de Reparación (Martillito)

### B.1. Definición en la Gramática y el `.brick`
```brick
DEFINE SHAPE HAMMER:
  TYPE: ITEM
  COLOR: #FACC15
  HEAL: 25
  STATE 1:
    [1]
END
```

### B.2. Generación Aleatoria y Consumo en `runtime.py`
- **Spawneo Aleatorio:** Al abatir a un enemigo en combate, existe una probabilidad del 35% de que emerja un martillito en una celda transitable libre de obstáculos:
  ```python
  if random.random() < 0.35 and not self.martillo:
      self.tanks_spawn_martillo()
  ```
  También se puede generar de forma directa para validación y demostración pulsando la tecla `H`.
- **Renderizado Gráfico (`dibujar_martillo`):** Se dibuja en el canvas una empuñadura diagonal plateada (`#94A3B8`) coronada por una cabeza metálica dorada (`#FACC15`) con aura de resplandor.
- **Recolección y Curación:** Cuando las coordenadas del jugador coinciden con `self.martillo`:
  ```python
  if self.martillo and (self.player_x, self.player_y) == self.martillo:
      recuperado = min(self.player_max_hp - self.player_hp, self.hammer_heal)
      self.player_hp = min(self.player_max_hp, self.player_hp + self.hammer_heal)
      self.puntuacion += 25
      self.martillo = None
  ```
  Se incrementa la resistencia del jugador en +25 HP (sin superar el límite de 100 HP), otorgando un bono de +25 puntos y eliminando el ítem del mapa.

---

## 4. Literal C: El "Final Boss" (Fortaleza / Súper Tanque)

### C.1. Regla Gramatical de Primer Nivel (`tanks.bnf`)
Para reflejar que el Final Boss es una entidad de naturaleza colosal y superior, se incorporó la regla sintáctica `<bloque_boss>`:

```bnf
<bloque_boss>       ::= "BOSS" <identificador> ":" <propiedades_boss> <estados> "END"
<propiedades_boss>  ::= <vacio> | <propiedad_boss> <propiedades_boss>
<propiedad_boss>    ::= "HP" ":" <numero>
                      | "COLOR" ":" <hex_color>
                      | "DAMAGE" ":" <numero>
                      | "SPEED" ":" <decimal_o_num>
```

En `games/tanks.brick`:
```brick
BOSS MEGA_FORTRESS:
  HP: 10
  COLOR: #DC2626
  DAMAGE: 25
  SPEED: 1
  STATE 1:
    [1, 1, 1]
    [1, 1, 1]
    [1, 1, 1]
END
```

### C.2. Compilador (`compiler.py` - Método `parsear_boss`)
En [compiler.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/compiler.py), el parser captura la entidad jefe y construye el nodo específico `ast['boss']`, registrando al mismo tiempo su matriz tridimensional en `ast['shapes']` y sus atributos en `ast['shape_properties']`:

```python
def parsear_boss(self):
    self.consumir('BOSS')
    nombre_boss = self.consumir()
    self.consumir(':')
    props = {}
    while self.posicion < len(self.tokens) and self.tokens[self.posicion] not in ['STATE', 'END']:
        if self.posicion + 1 < len(self.tokens) and self.tokens[self.posicion + 1] == ':':
            prop = self.consumir()
            self.consumir(':')
            val = self.consumir()
            props[prop] = val
        else:
            break
    # ... parseo de matrices de estados ...
    self.ast['boss'] = {'name': nombre_boss, 'properties': props, 'shape': estados}
    self.ast['shapes'][nombre_boss] = estados
    self.ast['shape_properties'][nombre_boss] = props
```

### C.3. Transición por Puntuación (`ON TARGET_SCORE`)
1. **Directiva de Umbral:** Se especificó `TARGET_SCORE 300` en la cabecera del archivo `.brick`.
2. **Evento de Invocación:**
   ```brick
   ON TARGET_SCORE:
     SPAWN BOSS AT (8, 2)
   END
   ```
3. **Mecanismo en el Runtime:** En cada ciclo del `game_loop`, se evalúa:
   ```python
   if self.puntuacion >= self.target_score and not self.score_alcanzado_boss and not self.boss_activo:
       self.score_alcanzado_boss = True
       self.ejecutar_evento('ON_TARGET_SCORE')
   ```
   Al ejecutarse el evento, se invoca `tanks_spawn_boss()`, la cual sitúa al jefe en `(8, 2)`, limpia de inmediato los muros y enemigos ordinarios del cuadrante 3x3 y fija `self.boss_activo = True`.

### C.4. Geometría Multicelda, Puntos de Resistencia y Combate
- **Dimensiones:** Ocupa un área de $3 \times 3$ celdas ($75 \times 75$ píxeles).
- **Bounding Box para Detección de Daño:**
  Cualquier proyectil disparado por el jugador cuyas coordenadas `(cx, cy)` cumplan:
  $$\text{boss\_x} \le cx < \text{boss\_x} + 3 \quad \land \quad \text{boss\_y} \le cy < \text{boss\_y} + 3$$
  impacta al Boss, destruye el proyectil y decrementa su resistencia:
  ```python
  self.boss_hp -= 1
  ```
- **Daño Masivo Superior:** Cada 1.2 segundos, el Boss dispara un proyectil pesado de gran calibre (`#FF0055`) que inflige **25 puntos de daño** al jugador (250% del daño de tanques normales).
- **Barra de Vida Flotante:** Sobre la fortaleza se renderiza en tiempo real una barra proporcional de salud junto con el rótulo `FINAL BOSS: MEGA_FORTRESS`.
- **Estado de Victoria:** Al alcanzar `self.boss_hp <= 0`, se desencadena la victoria:
  ```python
  self.boss_derrotado = True
  self.boss_activo = False
  self.victoria = True
  self.puntuacion += 500
  self.ejecutar_evento('ON_VICTORY')
  ```
  Se detiene el combate y se superpone en el Canvas el cartel ceremonial con reborde dorado:  
  `★ ¡VICTORIA TOTAL! ★`  
  `FINAL BOSS DERROTADO`  
  `PUNTUACION FINAL: [PUNTOS]`

---

## 5. Literal D: Reglas de Combate, Proyectiles, Muros y Calibración de Velocidad

### D.1. Calibración de Velocidad y Jugabilidad (Reducción de 6 Veces)
Inicialmente, la tasa de evaluación descontrolada ejecutaba el avance balístico cada 50 ms (20 celdas por segundo), haciendo que los proyectiles y los enemigos cruzaran el mapa en menos de un segundo e impidiendo una experiencia jugable justa. Se implementó una **reducción de velocidad de 6 veces**:
- **Proyectiles:** Pasan de 0.05s a **0.25s por celda** (velocidad balística clara, esquivable y visible).
- **Enemigos:** Pasan de 0.25s a **1.30s por paso**, otorgando un ritmo de combate táctico.
- **Cadencia de Disparo Enemigo:** Se espació a **4.5 segundos** entre disparos.
- **Final Boss:** Movimiento cada **1.80s** y ráfagas pesadas cada **5.0s**.
- **Limitador de Desplazamiento del Jugador (`cooldown_mov_jugador = 0.16s`):** Filtra los eventos de repetición acelerada de teclado del sistema operativo, garantizando pasos limpios celda a celda.
- **Controles Dinámicos de Velocidad:**
  - Tecla `1`: Modo Lento (reducción 6x por defecto, control total).
  - Tecla `2`: Modo Medio (reducción 3x, velocidad equilibrada).
  - Tecla `3`: Modo Rápido (arcade intenso).
  - Teclas `+` y `-`: Micro-ajuste continuo de la velocidad en vivo.

### D.2. Movimiento Balístico Celda a Celda (`tanks_mover_balas`)
Para evitar el error de "túnel" (*bullet tunneling* o salto de obstáculos), cada proyectil se desplaza exactamente 1 celda por evaluación:
1. Se avanza la coordenada: `bala['x'] += bala['dx']`, `bala['y'] += bala['dy']`.
2. Se redondea a celda entera: `cx = int(round(bala['x']))`, `cy = int(round(bala['y']))`.
3. Se verifican colisiones en cascada:
   - **Bordes del mapa:** Si sale de `[0, ancho)` o `[0, alto)`, la bala es descartada.
   - **Muros:**
     - Si impacta un `BRICK_WALL`, el muro de ladrillo es destruido (`del self.paredes[(cx, cy)]`) y la bala se extingue.
     - Si impacta un `STEEL_WALL`, la bala se extingue y el muro permanece intacto.
   - **Colisión Bala vs Bala:** Si un proyectil del jugador coincide en la misma celda con un proyectil enemigo o del Boss, ambos se anulan en el aire.
   - **Bala Jugador vs Enemigos:** Descuenta vida al enemigo; si llega a 0, se remueve el enemigo, se otorgan puntos y se evalúa el spawn del martillito.
   - **Bala Jugador vs Boss:** Descuenta 1 punto de vida al Boss.
   - **Bala Enemiga/Boss vs Jugador:** Resta 10, 15, 20 o 25 HP según el emisor. Si la vida del jugador llega a 0, se desencadena `GAME_OVER`.

### D.2. Escenario Táctico
El método `tanks_spawn_paredes()` construye un campo de batalla balanceado:
- Bunkers laterales y centrales con combinaciones de ladrillo y columnas de acero.
- Muro de protección con apertura frontal alrededor del tanque jugador.
- Cuadrante superior despejado para maniobras de enemigos y el Final Boss.

---

## 6. Literal E: Análisis de Retrocompatibilidad Total

El ecosistema unificado fue probado contra todos los juegos históricos del repositorio:

```
┌──────────────────────────────┬───────────────────┬──────────────┬──────────────────────────────────────────┐
│ Juego                        │ Archivo .brick    │ Compilación  │ Comportamiento en runtime.py             │
├──────────────────────────────┼───────────────────┼──────────────┼──────────────────────────────────────────┤
│ Tetris Original (Act. 1 y 2) │ tetris.brick      │ OK           │ Piezas estándar, gravedad, rotación      │
│ Tetris Reborn (Act. 3)       │ tetris.brick      │ OK           │ Probabilidades (CHANCE), colores         │
│ Snake Original (Act. 2)      │ snake.brick       │ OK           │ Modo BABY por defecto, sin nubes/veneno  │
│ Snake Evolved (Act. 4)       │ snake_evolved.brick│ OK          │ 3 niveles, veneno, nubes, Nyan Cat       │
│ Brick Tanks (Act. 5)         │ tanks.brick       │ OK           │ Combate completo, martillo, Final Boss   │
└──────────────────────────────┴───────────────────┴──────────────┴──────────────────────────────────────────┘
```

### Mecanismos Clave de Retrocompatibilidad en el Código:
1. **Valores por defecto en el AST:** Si el `.brick` no incluye `BOSS`, `LEVELS` o `TARGET_SCORE`, el compilador genera diccionarios vacíos `{}` sin abortar la ejecución.
2. **Aislamiento por `tipo_juego`:** Las rutinas de combate de tanques se encuentran estrictamente encapsuladas bajo la condición `if self.tipo_juego == 'TANKS':`, garantizando que la física de Tetris o Snake no sea interferida.

---

## 7. Resultados de la Suite de Pruebas Automatizadas

Se ejecutó la suite de pruebas [scratch/test_actividad5.py](file:///Users/davidgonzalez/Desktop/TLP%202026-2/tlp/scratch/test_actividad5.py):

```
=======================================================
  INICIANDO SUITE DE PRUEBAS AUTOMATIZADAS - ACTIVIDAD 5
=======================================================
  [OK] Compilacion de games/tanks.brick -> games/tanks.json
  [OK] Verificacion de AST: PLAYER, ENEMY (multiples), bloque BOSS (3x3), BULLET, HAMMER y TARGET_SCORE
  [OK] Retrocompatibilidad compilacion: games/tetris.brick
  [OK] Retrocompatibilidad compilacion: games/tetris_viejo.brick
  [OK] Retrocompatibilidad compilacion: games/snake.brick
  [OK] Retrocompatibilidad compilacion: games/snake_evolved.brick
  [OK] Mecanicas de combate: disparo, destruccion de muros, muerte de enemigos, martillo de recuperacion, Final Boss HP y estado de Victoria

----------------------------------------------------------------------
Ran 4 tests in 0.375s

OK (100% Pruebas Aprobadas)
```

Asimismo, se ejecutó `scratch/test_actividad4.py`, revalidando que Snake Evolved y Tetris siguen aprobando el 100% de sus pruebas de aceptación.
