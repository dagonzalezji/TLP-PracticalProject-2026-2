# Guión Oficial para Video Demostrativo - Actividad 5 (Brick Tanks)
**Asignatura:** Teoría de Lenguajes de Programación (TLP 2026-2S)  
**Integrantes del Equipo (50% / 50%):** David Gonzalez & Daniel David Florez Bocanegra  
**Duración Estimada:** 3 a 3.5 minutos  
**Herramienta recomendada de grabación:** macOS nativo (`Cmd + Shift + 5` -> *Grabar pantalla seleccionada*) o *QuickTime Player* -> *Nueva grabación de pantalla*.

---

## 1. Configuración Previa de Grabación

1. **Resolución de Pantalla:** 1080p (Full HD) o ventana centrada de alta nitidez.
2. **Disposición de Ventanas:**
   - Mitad izquierda: Terminal abierta en el directorio del proyecto `/tlp`.
   - Mitad derecha: Ventana gráfica del juego (Tkinter) al ejecutar `./jugar.sh tanks`.
3. **Comando de arranque:**
   ```bash
   ./jugar.sh tanks
   ```
4. **Atajos de Teclado de Apoyo para Demostración Fluida:**
   - `Flechas`: Mover y rotar tanque en 4 direcciones de forma controlada.
   - `ESPACIO`: Disparar cañón.
   - `1 / 2 / 3`: Seleccionar velocidad (1: Lento / 6x reducido por defecto, 2: Medio, 3: Rápido).
   - `+ / -`: Ajuste fino de velocidad en tiempo real.
   - `H`: Generar martillito de reparación instantáneo en celda cercana.
   - `B`: Invocar al Final Boss inmediatamente (fuerza la transición `ON_TARGET_SCORE`).
   - `K`: Aplicar impacto crítico al Final Boss (-3 HP) para agilizar la victoria en video.
   - `Q`: Salir del juego de forma limpia.

---

## 2. Cronograma y Escenas Paso a Paso

### Escena 1: Introducción, Gramática y Compilación (0:00 - 0:35)
* **Acción en Pantalla:**
  1. Mostrar brevemente en el editor o terminal el archivo `gramaticas bnf/tanks.bnf` señalando:
     - La etiqueta semántica `TYPE: PLAYER` y `TYPE: ENEMY`.
     - El bloque `BOSS <identificador>: HP, COLOR, DAMAGE`.
     - El evento `ON TARGET_SCORE:` y `MOVE BULLET FORWARD`.
  2. Mostrar en `games/tanks.brick` la definición del `PLAYER_TANK`, los 3 tipos de enemigos (`SCOUT`, `HEAVY`, `SNIPER`), el `HAMMER` y la fortaleza `MEGA_FORTRESS`.
  3. Ejecutar en la terminal:
     ```bash
     ./jugar.sh tanks
     ```
  4. Observar la compilación exitosa (`games/tanks.brick -> games/tanks.json`) y la apertura inmediata de la ventana retro de Tkinter.
* **Guión de Voz / Locución:**
  > *"Cordial saludo. En este video presentamos la demostración formal de la Actividad 5: Diseño Integral de Brick Tanks para la asignatura Teoría de Lenguajes de Programación. Nuestro equipo está conformado por David Gonzalez y Daniel Florez. Observamos en la gramática formal y en el archivo .brick la distinción estricta de entidades con TYPE PLAYER y TYPE ENEMY, la definición del bloque BOSS con matriz 3x3 y el evento TARGET SCORE. Ejecutamos ./jugar.sh tanks; el compilador procesa todo el AST y abre nuestro motor gráfico."*

---

### Escena 2: Movimiento, Distinción del Tanque Jugador y Enemigos (0:35 - 1:05)
* **Acción en Pantalla:**
  1. Señalar la barra lateral: `BRICK TANKS`, `PUNTUACION: 0`, `VIDA JUGADOR: [██████████] 100/100 HP`, `OBJETIVO BOSS: 0/300 PTS`.
  2. Mover el tanque jugador (color cian `#00E5FF`) con las flechas: notar cómo el chasis y el cañón rotan fluidamente hacia Arriba, Abajo, Izquierda y Derecha.
  3. Mostrar los tanques enemigos en la parte superior:
     - Notar la distinción cromática: tanques rojos (`SCOUT`), morados (`HEAVY`) y amarillos (`SNIPER`).
  4. Observar que los tanques enemigos patrullan autónomamente y disparan proyectiles hacia el jugador.
* **Guión de Voz / Locución:**
  > *"Aquí tenemos el campo de batalla de Brick Tanks. En la barra lateral apreciamos el indicador en tiempo real de nuestra resistencia con 100 puntos de vida. Nuestro tanque jugador, distinguido en color cian brillante, se desplaza y orienta su cañón en cuatro direcciones. En la parte superior observamos múltiples tipos de tanques enemigos con variaciones cromáticas según su resistencia y velocidad: los Scouts rojos, los Heavy morados acorazados y los Snipers amarillos, todos con inteligencia de patrullaje y disparo activo."*

---

### Escena 3: Disparo, Destrucción de Muros y Combate contra Enemigos (1:05 - 1:40)
* **Acción en Pantalla:**
  1. Presionar la barra espaciadora (`ESPACIO`) para disparar contra los muros de ladrillo café (`BRICK_WALL`). Mostrar cómo los proyectiles destruyen los bloques de ladrillo abriendo caminos.
  2. Disparar contra una columna gris de acero (`STEEL_WALL`): mostrar que el proyectil choca y se destruye sin dañar el acero (cobertura indestructible).
  3. Apuntar y abatir a dos tanques enemigos:
     - Al impactar un Scout o Sniper, se destruye de 1 disparo y suma puntos (+50 o +75 pts).
     - Si impacta un Heavy morado, resiste el primer impacto y requiere un segundo tiro.
     - La puntuación sube en el marcador lateral (+50, +100, +175...).
* **Guión de Voz / Locución:**
  > *"Procedemos a probar el sistema balístico. Al pulsar la barra espaciadora, nuestro tanque dispara proyectiles que viajan por la cuadrícula. Al impactar los muros de ladrillo café, estos son destruidos dinámicamente abriendo líneas de tiro, mientras que las columnas de acero gris actúan como blindaje indestructible. Al combatir a los enemigos, los tanques ligeros mueren de un impacto sumando puntos, mientras que los blindados morados exigen dos impactos directos, validando la lógica balística."*

---

### Escena 4: Daño Recibido y Recolección del Martillito de Reparación (1:40 - 2:15)
* **Acción en Pantalla:**
  1. Dejar que un proyectil enemigo impacte intencionalmente al tanque del jugador:
     - Mostrar cómo la barra de vida baja en el lateral: por ejemplo, de 100 HP a 80 o 70 HP, y se imprime en terminal: `>>> ¡JUGADOR IMPACTADO! Resistencia restante: 80/100 <<<`.
  2. Mostrar la aparición del **martillito de reparación** en el mapa (ícono dorado con mango). Si no ha aparecido aleatoriamente, pulsar la tecla `H` para forzar su spawn:
     - En el lateral se ilumina: `MARTILLO: ¡EN EL MAPA!`.
  3. Conducir el tanque hasta la celda del martillito:
     - Al recogerlo, la barra de vida se incrementa inmediatamente (+25 HP, subiendo a 95 o 100 HP).
     - En la terminal se anuncia: `>>> ¡MARTILLITO RECOGIDO! Resistencia recuperada (+25 HP) <<<`.
* **Guión de Voz / Locución:**
  > *"Probamos ahora el sistema de daño y recuperación de resistencia. Al recibir el impacto de un proyectil enemigo, observamos cómo nuestra barra de salud desciende a 80 HP. Acto seguido, en el campo de batalla aparece el martillito de reparación dorado. Conducimos nuestro tanque hacia él y, al recogerlo, recuperamos inmediatamente 25 puntos de resistencia, restaurando la salud de nuestro tanque y cumpliendo a cabalidad el requerimiento A."*

---

### Escena 5: Transición por Puntuación y Aparición del Final Boss (2:15 - 2:45)
* **Acción en Pantalla:**
  1. Destruir enemigos hasta superar los 300 puntos, o presionar la tecla `B` para forzar la transición `ON_TARGET_SCORE`.
  2. En la terminal y en la pantalla se produce el evento de alarma:
     `>>> ¡ALERTA MAXIMA! HA APARECIDO EL FINAL BOSS: MEGA_FORTRESS <<<`
  3. Mostrar en la parte superior la aparición imponente de la **Mega Fortaleza (matriz 3x3)**:
     - Blindaje carmesí reforzado (`#DC2626`).
     - 3 cañones frontales amenazantes.
     - Barra de vida flotante sobre la fortaleza: `FINAL BOSS: MEGA_FORTRESS` y `10/10 HP`.
     - En el panel lateral, el indicador cambia a: `¡BOSS ACTIVO! [██████████] 10/10 HP`.
* **Guión de Voz / Locución:**
  > *"Al alcanzar la puntuación objetivo de 300 puntos, se dispara automáticamente el evento ON TARGET SCORE. Como pueden apreciar, hace su entrada triunfal el Final Boss: la fortaleza colosal MEGA FORTRESS. Se trata de una entidad de gran tamaño de 3x3 celdas, con blindaje pesado carmesí, reactor central, tres cañones frontales y una barra de vida independiente de 10 puntos de resistencia, tal como fue especificado en el bloque BOSS de nuestra gramática."*

---

### Escena 6: Combate contra el Final Boss y Pantalla de Victoria (2:45 - 3:20)
* **Acción en Pantalla:**
  1. Observar cómo el Boss patrulla horizontalmente y dispara proyectiles pesados de gran calibre (color magenta `#FF0055`).
  2. Recibir un impacto del Boss para mostrar que inflige **daño masivo (25 HP)**, mucho mayor que los tanques ordinarios.
  3. Cubrirse tras los pilares de acero y abrir fuego continuo contra la fortaleza:
     - Cada proyectil del jugador reduce la barra de vida del Boss: `9/10`, `8/10`, `7/10`... (se pueden pulsar disparos o la tecla `K` para acelerar la demostración de impactos críticos).
  4. Al impactar el tiro final que reduce la vida del Boss a `0/10`:
     - El Final Boss explota y es eliminado.
     - Se suman +500 puntos de bonificación.
     - Aparece de inmediato sobre el Canvas la **Pantalla de Victoria Final**:
       `★ ¡VICTORIA TOTAL! ★`
       `FINAL BOSS DERROTADO`
       `PUNTUACION FINAL: [PUNTOS]`
     - En consola se anuncia: `>>> ¡VICTORIA TOTAL! EL FINAL BOSS HA SIDO DERROTADO <<<`.
* **Guión de Voz / Locución:**
  > *"Iniciamos el combate final. El Boss despliega ráfagas pesadas que infligen 25 puntos de daño crítico. Utilizando la cobertura de los muros de acero, maniobramos y conectamos proyectiles directos contra su chasis. Noten cómo su barra de vida desciende gradualmente con cada colisión balística. Al asestar el décimo y último impacto, la fortaleza es completamente derrotada, se activa el evento ON VICTORY y nuestro runtime despliega el cartel ceremonial de Victoria Total con la puntuación final."*

---

### Escena 7: Verificación Rápida de Retrocompatibilidad Total (3:20 - 3:40)
* **Acción en Pantalla:**
  1. Presionar `Q` para cerrar la ventana de Tanks de forma limpia.
  2. En la terminal ejecutar:
     ```bash
     ./jugar.sh snake_evolved
     ```
     Mostrar que Snake Evolved compila y corre con sus 3 niveles y Nyan Cat.
  3. Cerrar con `Q` y ejecutar:
     ```bash
     ./jugar.sh tetris
     ```
     Mostrar que Tetris compila y juega con sus rotaciones y gravedad.
* **Guión de Voz / Locución:**
  > *"Para concluir, certificamos la retrocompatibilidad total del proyecto: el mismo compilador y el mismo motor gráfico ejecutan sin ninguna modificación el Snake Evolved con todos sus niveles y el Tetris Reborn de actividades previas. Con esto completamos exitosamente el 100% de los requerimientos de la Actividad 5. Muchas gracias."*
