# -*- coding: utf-8 -*-
# runtime.py (VERSION CON INTERFAZ GRAFICA USANDO Tkinter y caracteres ASCII unicamente)
# Adaptado para Python 3 - Soporte Ecosistema BrickScript (Tetris, Snake y Brick Tanks - Actividad 5)

import sys
import json
import time
import random
import tkinter as tk
from tkinter import messagebox as tkMessageBox

class Juego:
    def __init__(self, datos_juego):
        self.datos_juego = datos_juego
        self.tipo_juego = self.datos_juego.get('tipo_juego', 'TETRIS')
        config = self.datos_juego.get('config', {})
        self.ancho = config.get('grid_size', [10, 20])[0]
        self.alto = config.get('grid_size', [10, 20])[1]
        self.grid = [[0 for _ in range(self.ancho)] for _ in range(self.alto)]
        self.puntuacion = 0
        self.juego_terminado = False
        self.victoria = False
        
        # --- Configuracion de la GUI ---
        self.root = tk.Tk()
        self.root.title("BrickScript - " + self.tipo_juego)
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_ventana)
        
        self.taman_celda = 25 # Pixeles por celda
        self.ancho_canvas = self.ancho * self.taman_celda
        self.alto_canvas = self.alto * self.taman_celda
        
        # Canvas para dibujar el juego con estilo retro oscuro
        self.canvas = tk.Canvas(self.root, width=self.ancho_canvas, height=self.alto_canvas, bg='#111827', highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, padx=10, pady=10)

        # Marco lateral para la puntuacion, niveles, estados y controles
        self.marco_score = tk.Frame(self.root, width=200, height=self.alto_canvas, bg='#1F2937')
        self.marco_score.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Titulo del juego en lateral
        self.label_titulo = tk.Label(self.marco_score, text=self.tipo_juego, bg='#1F2937', fg='#60A5FA', font=('Consolas', 14, 'bold'))
        self.label_titulo.pack(pady=(15, 5), padx=10)

        # Puntuacion
        self.label_score = tk.Label(self.marco_score, text="PUNTUACION\n0", bg='#1F2937', fg='white', font=('Consolas', 15, 'bold'))
        self.label_score.pack(pady=10, padx=10)
        
        # Indicador de Nivel o Vida del Jugador
        self.label_nivel = tk.Label(self.marco_score, text="", bg='#1F2937', fg='#10B981', font=('Consolas', 11, 'bold'))
        self.label_nivel.pack(pady=5, padx=10)

        # Estado del Power-Up o Boss Status
        self.label_powerup = tk.Label(self.marco_score, text="", bg='#1F2937', fg='#9CA3AF', font=('Consolas', 10, 'bold'))
        self.label_powerup.pack(pady=5, padx=10)

        # Forma de la serpiente o Estado del Martillo
        self.label_forma = tk.Label(self.marco_score, text="", bg='#1F2937', fg='#A78BFA', font=('Consolas', 9))
        self.label_forma.pack(pady=2, padx=10)

        # Controles
        controles_texto = "CONTROLES\nFlechas: Mover\nQ: Salir"
        if self.tipo_juego == 'SNAKE':
            controles_texto = "CONTROLES\nFlechas: Mover\n1/2/3: Nivel\nP: Power-Up\nC/T/R: Forma\nQ: Salir"
        elif self.tipo_juego == 'TANKS':
            controles_texto = "CONTROLES\nFlechas: Mover\nEspacio: Disparo\n1: Lento (6x)\n2: Medio | 3: Rap\n+/-: Ajustar Vel\nH: Martillo\nB: Boss | K: Danio\nQ: Salir"
            self.label_titulo.config(text="BRICK TANKS", fg='#00E5FF')

        self.label_controles = tk.Label(self.marco_score, text=controles_texto, bg='#1F2937', fg='#9CA3AF', font=('Consolas', 9), justify=tk.LEFT)
        self.label_controles.pack(side=tk.BOTTOM, pady=15, padx=10)

        # Configurar eventos de teclado
        self.root.bind('<Key>', self.manejar_input_gui)
        
        # --- Estado especifico para TETRIS ---
        if self.tipo_juego == 'TETRIS':
            self.pieza_actual = None
            self.pieza_x, self.pieza_y, self.pieza_rotacion = 0, 0, 0
            self.velocidad_gravedad = 0.4
            self.lineas_limpias_total = 0
            self.spawn_powerup = False
        
        # --- Estado especifico para SNAKE ---
        if self.tipo_juego == 'SNAKE':
            self.serpiente_cuerpo = []
            self.serpiente_direccion = (1, 0)
            self.posicion_comida = None
            self.posicion_veneno = None
            self.posicion_powerup = None
            self.nubes = []
            
            self.niveles_config = self.datos_juego.get('levels', {})
            if not self.niveles_config:
                self.niveles_config = {
                    'BABY': {'TICK_SPEED': '0.15', 'SCORE_THRESHOLD': '0'}
                }
            
            self.nivel_actual = 'BABY'
            self.velocidad_gravedad = float(self.obtener_prop_nivel('TICK_SPEED', 0.15))
            
            self.powerup_activo = False
            self.powerup_tiempo_restante = 0.0
            
            props_shapes = self.datos_juego.get('shape_properties', {})
            props_powerup = props_shapes.get('POWERUP_FOOD', {})
            self.powerup_duracion_config = float(props_powerup.get('DURATION', self.niveles_config.get('ENTUSIASTA', {}).get('POWERUP_DURATION', 6)))

            props_body = props_shapes.get('SNAKE_BODY', {})
            props_pixel = props_shapes.get('PIXEL', {})
            self.forma_cuerpo = props_body.get('TYPE', props_pixel.get('TYPE', 'RECTANGULAR')).upper()
            
            self.color_cabeza = props_shapes.get('SNAKE_HEAD', {}).get('COLOR', '#00FF00')
            self.color_cuerpo = props_body.get('COLOR', '#33CC33')
            self.color_comida = props_shapes.get('FOOD', {}).get('COLOR', '#FF1744')
            self.color_veneno = props_shapes.get('POISON_FOOD', {}).get('COLOR', '#9900EF')
            self.color_powerup = props_shapes.get('POWERUP_FOOD', {}).get('COLOR', '#FFD700')
            self.color_nube = props_shapes.get('CLOUD_OBSTACLE', {}).get('COLOR', '#BAE6FD')

            self.colores_rainbow = ['#FF0000', '#FF7F00', '#FFFF00', '#00FF00', '#0099FF', '#4B0082', '#8F00FF']
            self.rainbow_offset = 0

        # --- Estado especifico para TANKS (Actividad 5) ---
        if self.tipo_juego == 'TANKS':
            # Velocidad reducida 6 veces para una jugabilidad tactica, balanceada y comoda
            self.velocidad_gravedad = 0.30 # Tick de juego reducido 6 veces (de 0.05 a 0.30s)
            self.target_score = int(self.datos_juego.get('config', {}).get('target_score', 300))
            self.score_alcanzado_boss = False
            
            props_shapes = self.datos_juego.get('shape_properties', {})
            props_player = props_shapes.get('PLAYER_TANK', {})
            self.player_max_hp = int(props_player.get('HP', 100))
            self.player_hp = self.player_max_hp
            self.player_color = props_player.get('COLOR', '#00E5FF')
            self.player_x = 9
            self.player_y = 17
            self.player_dir = (0, -1) # Inicia apuntando hacia arriba (UP)
            self.cooldown_disparo_jugador = 0.0
            self.cooldown_mov_jugador = 0.0 # Evita que el jugador se mueva a velocidad descontrolada

            # Proyectil
            props_bullet = props_shapes.get('BULLET', {})
            self.bullet_color = props_bullet.get('COLOR', '#FDE047')
            self.bullet_damage = int(props_bullet.get('DAMAGE', 1))

            # Martillo de curacion
            props_hammer = props_shapes.get('HAMMER', {})
            self.hammer_color = props_hammer.get('COLOR', '#FACC15')
            self.hammer_heal = int(props_hammer.get('HEAL', 25))
            self.martillo = None

            # Paredes / Muros
            self.color_brick_wall = props_shapes.get('BRICK_WALL', {}).get('COLOR', '#B45309')
            self.color_steel_wall = props_shapes.get('STEEL_WALL', {}).get('COLOR', '#64748B')
            self.paredes = {}

            # Plantillas de Enemigos definidas en la gramatica
            self.enemy_templates = {}
            for nombre_sh, props in props_shapes.items():
                if props.get('TYPE') == 'ENEMY' or nombre_sh.startswith('ENEMY_'):
                    self.enemy_templates[nombre_sh] = {
                        'name': nombre_sh,
                        'color': props.get('COLOR', '#EF4444'),
                        'hp': int(props.get('HP', 1)),
                        'max_hp': int(props.get('HP', 1)),
                        'points': int(props.get('POINTS', 50)),
                        'damage': int(props.get('DAMAGE', 10)),
                        'speed': float(props.get('SPEED', 1))
                    }
            if not self.enemy_templates:
                self.enemy_templates['ENEMY_SCOUT'] = {
                    'name': 'ENEMY_SCOUT', 'color': '#EF4444', 'hp': 1, 'max_hp': 1,
                    'points': 50, 'damage': 10, 'speed': 2
                }

            # Entidades activas de combate
            self.enemigos = []
            self.balas = []
            self.proximo_enemigo_id = 1
            
            # --- Calibracion de Velocidad Reducida 6 Veces ---
            self.timer_balas = 0.0
            self.intervalo_balas = 0.25 # Proyectiles avanzan cada 0.25s (reducido ~6 veces)
            self.timer_mov_enemigos = 0.0
            self.intervalo_enemigos_mov = 1.30 # Enemigos avanzan cada 1.30s (reducido ~6 veces)
            self.timer_disparo_enemigos = 0.0
            self.intervalo_enemigos_disparo = 4.50 # Disparo enemigo cada 4.50s (reducido ~6 veces)

            # Configuracion del Final Boss desde el bloque BOSS
            boss_data = self.datos_juego.get('boss', {})
            self.boss_name = boss_data.get('name', 'MEGA_FORTRESS')
            b_props = boss_data.get('properties', {})
            self.boss_max_hp = int(b_props.get('HP', 10))
            self.boss_hp = self.boss_max_hp
            self.boss_color = b_props.get('COLOR', '#DC2626')
            self.boss_damage = int(b_props.get('DAMAGE', 25))
            self.boss_matrix = boss_data.get('shape', [[[1, 1, 1], [1, 1, 1], [1, 1, 1]]])[0]
            self.boss_alto = len(self.boss_matrix)
            self.boss_ancho = len(self.boss_matrix[0]) if self.boss_matrix else 3
            self.boss_activo = False
            self.boss_derrotado = False
            self.boss_pos = [self.ancho // 2 - self.boss_ancho // 2, 2]
            self.boss_dir_x = 1
            self.timer_boss_mov = 0.0
            self.intervalo_boss_mov = 1.80 # Movimiento del Boss cada 1.80s (reducido ~6 veces)
            self.timer_boss_disparo = 0.0
            self.intervalo_boss_disparo = 5.0 # Rafaga del Boss cada 5.0s (reducido ~6 veces)

        self.timer_gravedad = 0
        self.ejecutar_evento('ON_START')
        self.timer_id = None

    def obtener_prop_nivel(self, prop, default=None):
        nivel_datos = self.niveles_config.get(self.nivel_actual, {})
        return nivel_datos.get(prop, default)

    def run(self):
        self.root.after(50, self.game_loop) 
        self.root.mainloop() 

    def game_loop(self):
        if self.victoria:
            self.dibujar()
            self.timer_id = self.root.after(100, self.game_loop)
            return

        if self.juego_terminado:
            self.mostrar_game_over()
            return

        # Logica especifica de Snake
        if self.tipo_juego == 'SNAKE':
            if self.powerup_tiempo_restante > 0:
                self.powerup_tiempo_restante = max(0.0, self.powerup_tiempo_restante - 0.05)
                if self.powerup_tiempo_restante <= 0:
                    self.powerup_activo = False
                    print(">>> EL POWER-UP 'NO MORIR' HA EXPIRADO <<<")
            
            if self.nivel_actual == 'NYAN_CAT':
                self.rainbow_offset = (self.rainbow_offset + 1) % len(self.colores_rainbow)

        # Logica especifica de Tanks (Actividad 5)
        if self.tipo_juego == 'TANKS':
            if self.cooldown_disparo_jugador > 0:
                self.cooldown_disparo_jugador = max(0.0, self.cooldown_disparo_jugador - 0.05)
            if self.cooldown_mov_jugador > 0:
                self.cooldown_mov_jugador = max(0.0, self.cooldown_mov_jugador - 0.05)

            # 1. Movimiento de proyectiles (6 veces mas lento)
            self.timer_balas += 0.05
            if self.timer_balas >= self.intervalo_balas:
                self.timer_balas = 0.0
                self.tanks_mover_balas()

            # 2. Movimiento de enemigos (6 veces mas lento)
            self.timer_mov_enemigos += 0.05
            if self.timer_mov_enemigos >= self.intervalo_enemigos_mov:
                self.timer_mov_enemigos = 0.0
                self.tanks_actualizar_enemigos()

            # 3. Disparo periodico de enemigos (6 veces mas lento)
            self.timer_disparo_enemigos += 0.05
            if self.timer_disparo_enemigos >= self.intervalo_enemigos_disparo:
                self.timer_disparo_enemigos = 0.0
                self.tanks_disparo_enemigos()

            # 4. Actualizacion del Final Boss (6 veces mas lento)
            if self.boss_activo and not self.boss_derrotado:
                self.tanks_actualizar_boss()
            elif not self.boss_derrotado and not self.boss_activo:
                if len(self.enemigos) < 3:
                    self.tanks_spawn_enemigo_aleatorio()

            # 5. Comprobar puntuacion de transicion hacia el Final Boss
            if self.puntuacion >= self.target_score and not self.score_alcanzado_boss and not self.boss_activo:
                self.score_alcanzado_boss = True
                print("\n=======================================================")
                print(">>> PUNTUACION OBJETIVO ALCANZADA ({} PTS) <<<".format(self.puntuacion))
                print(">>> DISPARANDO EVENTO: ON_TARGET_SCORE (SPAWN DEL FINAL BOSS) <<<")
                print("=======================================================\n")
                self.ejecutar_evento('ON_TARGET_SCORE')

        # Logica de TICK general
        self.timer_gravedad += 0.05 
        if self.timer_gravedad >= self.velocidad_gravedad:
            self.timer_gravedad = 0
            self.ejecutar_evento('ON_TICK')

        self.dibujar()
        self.timer_id = self.root.after(50, self.game_loop)
        
    def cerrar_ventana(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.root.destroy()
        sys.exit(0)

    def manejar_input_gui(self, event):
        key = event.keysym.upper()
        
        if key == 'Q':
            self.cerrar_ventana()
            return

        # Mapeo para Tetris
        if self.tipo_juego == 'TETRIS':
            if key == 'UP': self.ejecutar_evento('ON_KEY_UP')
            elif key == 'DOWN': self.ejecutar_evento('ON_KEY_DOWN')
            elif key == 'LEFT': self.ejecutar_evento('ON_KEY_LEFT')
            elif key == 'RIGHT': self.ejecutar_evento('ON_KEY_RIGHT')

        # Mapeo para Snake
        elif self.tipo_juego == 'SNAKE':
            if key == 'UP': self.snake_cambiar_direccion('UP')
            elif key == 'DOWN': self.snake_cambiar_direccion('DOWN')
            elif key == 'LEFT': self.snake_cambiar_direccion('LEFT')
            elif key == 'RIGHT': self.snake_cambiar_direccion('RIGHT')
            elif key == '1': self.cambiar_nivel('BABY')
            elif key == '2': self.cambiar_nivel('ENTUSIASTA')
            elif key == '3': self.cambiar_nivel('NYAN_CAT')
            elif key == 'P':
                dur = float(self.obtener_prop_nivel('POWERUP_DURATION', self.powerup_duracion_config))
                self.activar_powerup(dur)
            elif key == 'V': self.snake_spawn_veneno()
            elif key == 'C': self.forma_cuerpo = 'CIRCULAR'
            elif key == 'T': self.forma_cuerpo = 'TRIANGULAR'
            elif key == 'R': self.forma_cuerpo = 'RECTANGULAR'

        # Mapeo para Tanks (Actividad 5)
        elif self.tipo_juego == 'TANKS':
            if self.victoria or self.juego_terminado:
                return

            if key in ['UP', 'DOWN', 'LEFT', 'RIGHT']:
                if self.cooldown_mov_jugador > 0:
                    return
                self.cooldown_mov_jugador = 0.16 # Paso controlado (evita que el tanque vuele por repeticion de tecla)
                if key == 'UP':
                    self.tanks_cambiar_direccion(0, -1)
                    self.tanks_mover_jugador(0, -1)
                elif key == 'DOWN':
                    self.tanks_cambiar_direccion(0, 1)
                    self.tanks_mover_jugador(0, 1)
                elif key == 'LEFT':
                    self.tanks_cambiar_direccion(-1, 0)
                    self.tanks_mover_jugador(-1, 0)
                elif key == 'RIGHT':
                    self.tanks_cambiar_direccion(1, 0)
                    self.tanks_mover_jugador(1, 0)
            elif key == 'SPACE':
                self.tanks_disparar_jugador()
            elif key == 'H':
                print(">>> TECLA 'H' PULSADA: Spawneando martillo de reparacion <<<")
                self.tanks_spawn_martillo()
            elif key == 'B':
                print(">>> TECLA 'B' PULSADA: Forzando transicion al Final Boss <<<")
                self.tanks_forzar_spawn_boss()
            elif key == 'K':
                print(">>> TECLA 'K' PULSADA: Aplicando impacto critico al Final Boss (Demo) <<<")
                self.tanks_demo_golpear_boss()
            elif key in ['PLUS', 'EQUAL']:
                self.tanks_ajustar_velocidad(-0.04)
            elif key in ['MINUS', 'UNDERSCORE']:
                self.tanks_ajustar_velocidad(+0.05)
            elif key == '1':
                self.tanks_set_modo_velocidad('LENTO')
            elif key == '2':
                self.tanks_set_modo_velocidad('MEDIO')
            elif key == '3':
                self.tanks_set_modo_velocidad('RAPIDO')

    # =========================================================================
    # METODOS DE DIBUJO Y RENDERIZADO GRAFICO
    # =========================================================================

    def dibujar_celda(self, x, y, color, forma='RECTANGULAR'):
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts

        if forma == 'CIRCULAR':
            self.canvas.create_oval(x1 + 1, y1 + 1, x2 - 1, y2 - 1, fill=color, outline='#000000', width=1)
        elif forma == 'TRIANGULAR':
            pts = [(x1 + x2) / 2.0, y1 + 1, x1 + 1, y2 - 1, x2 - 1, y2 - 1]
            self.canvas.create_polygon(pts, fill=color, outline='#000000', width=1)
        else:
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='#000000', width=1)

    def dibujar_cabeza_nyan_cat(self, x, y):
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0

        self.canvas.create_polygon([x1 + 2, y1 + 7, x1 + 6, y1 + 1, x1 + 10, y1 + 7], fill='#F472B6', outline='#000000')
        self.canvas.create_polygon([x2 - 10, y1 + 7, x2 - 6, y1 + 1, x2 - 2, y1 + 7], fill='#F472B6', outline='#000000')

        color_cara = '#FCD34D' if self.powerup_activo else '#E5E7EB'
        self.canvas.create_oval(x1 + 2, y1 + 4, x2 - 2, y2 - 1, fill=color_cara, outline='#000000', width=1.5)

        self.canvas.create_oval(cx - 5, cy - 2, cx - 2, cy + 1, fill='#000000')
        self.canvas.create_oval(cx + 2, cy - 2, cx + 5, cy + 1, fill='#000000')
        self.canvas.create_oval(cx - 7, cy + 2, cx - 5, cy + 4, fill='#FB7185', outline='')
        self.canvas.create_oval(cx + 5, cy + 2, cx + 7, cy + 4, fill='#FB7185', outline='')
        self.canvas.create_oval(cx - 1, cy + 2, cx + 1, cy + 4, fill='#BE185D', outline='')

    def dibujar_nube(self, x, y):
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts
        self.canvas.create_oval(x1 + 1, y1 + 6, x1 + 15, y2 - 2, fill='#BAE6FD', outline='#38BDF8', width=1)
        self.canvas.create_oval(x1 + 10, y1 + 5, x2 - 1, y2 - 2, fill='#BAE6FD', outline='#38BDF8', width=1)
        self.canvas.create_oval(x1 + 5, y1 + 2, x1 + 19, y2 - 4, fill='#FFFFFF', outline='#38BDF8', width=1.5)

    def dibujar_fruta_venenosa(self, x, y):
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        self.canvas.create_oval(x1 + 3, y1 + 3, x2 - 3, y2 - 3, fill=self.color_veneno, outline='#4C1D95', width=1.5)
        self.canvas.create_line(cx, y1 + 3, cx + 3, y1 + 7, fill='#22C55E', width=2)
        self.canvas.create_text(cx, cy + 1, text="X", fill='#FFFFFF', font=('Consolas', 9, 'bold'))

    def dibujar_powerup(self, x, y):
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        self.canvas.create_oval(x1 + 2, y1 + 2, x2 - 2, y2 - 2, fill='#FBBF24', outline='#D97706', width=2)
        self.canvas.create_text(cx, cy, text="★", fill='#FFFFFF', font=('Arial', 13, 'bold'))

    # --- Renderizado Grafico para Tanks ---

    def dibujar_tanque(self, x, y, direccion, color, es_jugador=False, hp=None, max_hp=None):
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        dx, dy = direccion

        # Orugas y Chasis segun la orientacion
        if dx == 0: # Orientacion Vertical
            # Oruga izquierda
            self.canvas.create_rectangle(x1 + 1, y1 + 1, x1 + 5, y2 - 1, fill='#1E293B', outline='#000000')
            # Oruga derecha
            self.canvas.create_rectangle(x2 - 5, y1 + 1, x2 - 1, y2 - 1, fill='#1E293B', outline='#000000')
            # Chasis central
            self.canvas.create_rectangle(x1 + 5, y1 + 3, x2 - 5, y2 - 3, fill=color, outline='#000000', width=1)
            # Canon
            if dy < 0: # Apuntando hacia ARRIBA
                self.canvas.create_line(cx, cy, cx, y1 - 2, fill=color, width=3)
            else: # Apuntando hacia ABAJO
                self.canvas.create_line(cx, cy, cx, y2 + 2, fill=color, width=3)
        else: # Orientacion Horizontal
            # Oruga superior
            self.canvas.create_rectangle(x1 + 1, y1 + 1, x2 - 1, y1 + 5, fill='#1E293B', outline='#000000')
            # Oruga inferior
            self.canvas.create_rectangle(x1 + 1, y2 - 5, x2 - 1, y2 - 1, fill='#1E293B', outline='#000000')
            # Chasis central
            self.canvas.create_rectangle(x1 + 3, y1 + 5, x2 - 3, y2 - 5, fill=color, outline='#000000', width=1)
            # Canon
            if dx < 0: # Apuntando hacia IZQUIERDA
                self.canvas.create_line(cx, cy, x1 - 2, cy, fill=color, width=3)
            else: # Apuntando hacia DERECHA
                self.canvas.create_line(cx, cy, x2 + 2, cy, fill=color, width=3)

        # Torreta central circular
        color_torreta = '#0F172A' if not es_jugador else '#0284C7'
        self.canvas.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=color_torreta, outline='#FFFFFF' if es_jugador else '#000000')

        # Si el enemigo o jugador tiene vida multiple, mostrar barra mini
        if hp is not None and max_hp is not None and max_hp > 1:
            bw = ts - 4
            bh = 3
            bx1, by1 = x1 + 2, y1 - 4
            pct = max(0.0, min(1.0, hp / float(max_hp)))
            self.canvas.create_rectangle(bx1, by1, bx1 + bw, by1 + bh, fill='#374151', outline='')
            self.canvas.create_rectangle(bx1, by1, bx1 + bw * pct, by1 + bh, fill='#10B981' if pct > 0.5 else '#EF4444', outline='')

    def dibujar_martillo(self, x, y):
        """Renderiza el martillito de reparacion aleatorio que recupera resistencia."""
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0

        # Resplandor pulsante
        self.canvas.create_oval(x1 + 2, y1 + 2, x2 - 2, y2 - 2, outline='#FEF08A', width=1)
        # Mango del martillo
        self.canvas.create_line(x1 + 5, y2 - 5, cx + 2, cy - 2, fill='#94A3B8', width=3)
        # Cabeza metalica dorada del martillo
        self.canvas.create_rectangle(cx - 2, y1 + 4, x2 - 4, cy + 2, fill=self.hammer_color, outline='#B45309', width=1.5)

    def dibujar_pared(self, x, y, tipo):
        """Renderiza muros destructibles de ladrillo o indestructibles de acero."""
        ts = self.taman_celda
        x1, y1 = x * ts, y * ts
        x2, y2 = x1 + ts, y1 + ts
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0

        if tipo == 'BRICK':
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=self.color_brick_wall, outline='#78350F', width=1)
            self.canvas.create_line(x1, cy, x2, cy, fill='#78350F', width=1)
            self.canvas.create_line(cx, y1, cx, cy, fill='#78350F', width=1)
            self.canvas.create_line(x1 + 6, cy, x1 + 6, y2, fill='#78350F', width=1)
            self.canvas.create_line(x2 - 6, cy, x2 - 6, y2, fill='#78350F', width=1)
        else: # STEEL
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=self.color_steel_wall, outline='#334155', width=1)
            # Remaches en esquinas
            self.canvas.create_oval(x1 + 2, y1 + 2, x1 + 5, y1 + 5, fill='#CBD5E1', outline='')
            self.canvas.create_oval(x2 - 5, y1 + 2, x2 - 2, y1 + 5, fill='#CBD5E1', outline='')
            self.canvas.create_oval(x1 + 2, y2 - 5, x1 + 5, y2 - 2, fill='#CBD5E1', outline='')
            self.canvas.create_oval(x2 - 5, y2 - 5, x2 - 2, y2 - 2, fill='#CBD5E1', outline='')

    def dibujar_boss(self):
        """Renderiza la entidad de gran tamano (Final Boss: Mega Fortress de 3x3 celdas)."""
        ts = self.taman_celda
        bx, by = self.boss_pos
        bx1 = bx * ts
        by1 = by * ts
        bx2 = (bx + self.boss_ancho) * ts
        by2 = (by + self.boss_alto) * ts
        bcx = (bx1 + bx2) / 2.0
        bcy = (by1 + by2) / 2.0

        # Blindaje exterior colosal
        self.canvas.create_rectangle(bx1 + 2, by1 + 2, bx2 - 2, by2 - 2, fill='#7F1D1D', outline='#DC2626', width=3)
        # Placas de blindaje secundario
        self.canvas.create_rectangle(bx1 + 8, by1 + 8, bx2 - 8, by2 - 8, fill=self.boss_color, outline='#F87171', width=2)

        # 3 Canones pesados frontales dirigidos al jugador
        self.canvas.create_rectangle(bx1 + 12, by2 - 8, bx1 + 18, by2 + 10, fill='#0F172A', outline='#EF4444', width=2)
        self.canvas.create_rectangle(bcx - 5, by2 - 8, bcx + 5, by2 + 15, fill='#0F172A', outline='#EF4444', width=2)
        self.canvas.create_rectangle(bx2 - 18, by2 - 8, bx2 - 12, by2 + 10, fill='#0F172A', outline='#EF4444', width=2)

        # Reactor de energia central amenazante
        self.canvas.create_oval(bcx - 12, bcy - 12, bcx + 12, bcy + 12, fill='#EF4444', outline='#FFFFFF', width=2)
        self.canvas.create_text(bcx, bcy, text="BOSS", fill='#FFFFFF', font=('Consolas', 9, 'bold'))

        # Barra de Vida Flotante sobre el Boss
        bar_w = 80
        bar_h = 7
        self.canvas.create_text(bcx, by1 - 18, text="FINAL BOSS: " + self.boss_name, fill='#F87171', font=('Consolas', 10, 'bold'))
        self.canvas.create_rectangle(bcx - bar_w/2, by1 - 10, bcx + bar_w/2, by1 - 3, fill='#374151', outline='#000000')
        pct = max(0.0, min(1.0, self.boss_hp / float(self.boss_max_hp)))
        self.canvas.create_rectangle(bcx - bar_w/2, by1 - 10, bcx - bar_w/2 + bar_w * pct, by1 - 3, fill='#EF4444', outline='')

    def dibujar_bala(self, bala):
        """Renderiza los proyectiles balisticos en movimiento por la cuadricula."""
        ts = self.taman_celda
        bx = bala['x'] * ts + ts / 2.0
        by = bala['y'] * ts + ts / 2.0
        r = 3.5 if bala['owner'] != 'BOSS' else 5.5
        color = bala['color']
        outline_c = '#FFFFFF' if bala['owner'] == 'PLAYER' else '#000000'
        self.canvas.create_oval(bx - r, by - r, bx + r, by + r, fill=color, outline=outline_c, width=1.5)

    def dibujar_pantalla_victoria(self):
        """Renderiza la pantalla y cartel de Victoria Final tras derrotar al Final Boss."""
        self.canvas.create_rectangle(0, 0, self.ancho_canvas, self.alto_canvas, fill='#0F172A', stipple='gray50')
        cx, cy = self.ancho_canvas / 2.0, self.alto_canvas / 2.0
        box_w, box_h = 380, 200
        x1, y1 = cx - box_w/2, cy - box_h/2
        x2, y2 = cx + box_w/2, cy + box_h/2

        self.canvas.create_rectangle(x1, y1, x2, y2, fill='#1E293B', outline='#FACC15', width=4)
        self.canvas.create_text(cx, y1 + 35, text="★ ¡VICTORIA TOTAL! ★", fill='#FACC15', font=('Consolas', 18, 'bold'))
        self.canvas.create_text(cx, y1 + 75, text="FINAL BOSS DERROTADO", fill='#4ADE80', font=('Consolas', 14, 'bold'))
        self.canvas.create_text(cx, y1 + 115, text="PUNTUACION FINAL: " + str(self.puntuacion), fill='#FFFFFF', font=('Consolas', 13, 'bold'))
        self.canvas.create_text(cx, y1 + 155, text="Presiona 'Q' para Salir del Juego", fill='#94A3B8', font=('Consolas', 10))

    def dibujar_pantalla_gameover(self):
        """Renderiza el cartel de derrota cuando el tanque del jugador es destruido."""
        self.canvas.create_rectangle(0, 0, self.ancho_canvas, self.alto_canvas, fill='#0F172A', stipple='gray50')
        cx, cy = self.ancho_canvas / 2.0, self.alto_canvas / 2.0
        box_w, box_h = 380, 180
        x1, y1 = cx - box_w/2, cy - box_h/2
        x2, y2 = cx + box_w/2, cy + box_h/2

        self.canvas.create_rectangle(x1, y1, x2, y2, fill='#1E293B', outline='#EF4444', width=4)
        self.canvas.create_text(cx, y1 + 35, text="¡MISIÓN FALLIDA!", fill='#EF4444', font=('Consolas', 18, 'bold'))
        self.canvas.create_text(cx, y1 + 75, text="TANQUE JUGADOR DESTRUIDO", fill='#F87171', font=('Consolas', 13, 'bold'))
        self.canvas.create_text(cx, y1 + 115, text="Puntuacion: " + str(self.puntuacion), fill='#FFFFFF', font=('Consolas', 12, 'bold'))
        self.canvas.create_text(cx, y1 + 145, text="Presiona 'Q' para Salir", fill='#94A3B8', font=('Consolas', 10))

    # --- Metodo Principal de Dibujo ---

    def dibujar(self):
        self.canvas.delete("all")
        
        # 1. Actualizacion de Barra Lateral de Estado
        self.label_score.config(text="PUNTUACION\n" + str(self.puntuacion))
        
        if self.tipo_juego == 'SNAKE':
            colores_nivel = {'BABY': '#10B981', 'ENTUSIASTA': '#F59E0B', 'NYAN_CAT': '#EC4899'}
            color_lbl = colores_nivel.get(self.nivel_actual, '#10B981')
            self.label_nivel.config(text="NIVEL:\n" + self.nivel_actual.replace('_', ' '), fg=color_lbl)
            
            if self.powerup_activo:
                self.label_powerup.config(
                    text="★ NO MORIR ★\n[{:.1f}s]".format(self.powerup_tiempo_restante),
                    fg='#FBBF24'
                )
            else:
                self.label_powerup.config(text="ESTADO: NORMAL", fg='#6B7280')

            self.label_forma.config(text="FORMA: " + self.forma_cuerpo)

        elif self.tipo_juego == 'TANKS':
            hp_pct = max(0, min(100, int((self.player_hp / float(self.player_max_hp)) * 100)))
            bloques = hp_pct // 10
            barra = "█" * bloques + "░" * (10 - bloques)
            color_hp = '#10B981' if hp_pct > 50 else ('#F59E0B' if hp_pct > 25 else '#EF4444')
            self.label_nivel.config(text="VIDA JUGADOR\n[{}]\n{}/{} HP".format(barra, self.player_hp, self.player_max_hp), fg=color_hp)

            if self.victoria:
                self.label_powerup.config(text="★ VICTORIA ★\nBOSS ELIMINADO", fg='#10B981')
            elif self.boss_activo:
                boss_pct = max(0, min(100, int((self.boss_hp / float(self.boss_max_hp)) * 100)))
                b_bloques = boss_pct // 10
                b_barra = "█" * b_bloques + "░" * (10 - b_bloques)
                self.label_powerup.config(text="¡BOSS ACTIVO!\n[{}]\n{}/{} HP".format(b_barra, self.boss_hp, self.boss_max_hp), fg='#EF4444')
            else:
                self.label_powerup.config(text="OBJETIVO BOSS\n{}/{} PTS".format(self.puntuacion, self.target_score), fg='#60A5FA')

            if self.martillo:
                self.label_forma.config(text="MARTILLO:\n¡EN EL MAPA!", fg='#FACC15')
            else:
                self.label_forma.config(text="MARTILLO:\nEN ESPERA", fg='#6B7280')

        # 2. Renderizado de Elementos de Cuadricula
        COLOR_GRID_FIJA = '#374151'
        for y in range(self.alto):
            for x in range(self.ancho):
                if self.grid[y][x] == 1:
                    self.dibujar_celda(x, y, COLOR_GRID_FIJA, forma='RECTANGULAR')

        # Piezas de Tetris
        if self.tipo_juego == 'TETRIS' and self.pieza_actual:
            matriz_pieza = self.pieza_actual[self.pieza_rotacion]
            for y_offset, fila in enumerate(matriz_pieza):
                for x_offset, celda in enumerate(fila):
                    if celda == 1:
                        self.dibujar_celda(self.pieza_x + x_offset, self.pieza_y + y_offset, getattr(self, 'color_pieza_actual', '#00FFFF'))
        
        # Elementos de Snake
        elif self.tipo_juego == 'SNAKE':
            for nube_pos in self.nubes:
                self.dibujar_nube(nube_pos[0], nube_pos[1])

            if self.posicion_comida:
                x, y = self.posicion_comida
                self.dibujar_celda(x, y, self.color_comida, forma='CIRCULAR')

            if self.posicion_veneno:
                x, y = self.posicion_veneno
                self.dibujar_fruta_venenosa(x, y)

            if self.posicion_powerup:
                x, y = self.posicion_powerup
                self.dibujar_powerup(x, y)

            for i, segmento in enumerate(self.serpiente_cuerpo):
                x, y = segmento
                if i == 0:
                    if self.nivel_actual == 'NYAN_CAT':
                        self.dibujar_cabeza_nyan_cat(x, y)
                    else:
                        color_cabeza = '#FBBF24' if self.powerup_activo else self.color_cabeza
                        self.dibujar_celda(x, y, color_cabeza, forma=self.forma_cuerpo)
                else:
                    if self.nivel_actual == 'NYAN_CAT':
                        idx_color = (i - 1 + self.rainbow_offset) % len(self.colores_rainbow)
                        color_seg = self.colores_rainbow[idx_color]
                    else:
                        color_seg = '#FDE68A' if self.powerup_activo else self.color_cuerpo
                    self.dibujar_celda(x, y, color_seg, forma=self.forma_cuerpo)

        # Elementos de Tanks (Actividad 5)
        elif self.tipo_juego == 'TANKS':
            # Muros
            for (wx, wy), wall_info in self.paredes.items():
                self.dibujar_pared(wx, wy, wall_info['type'])

            # Martillito de recuperacion
            if self.martillo:
                self.dibujar_martillo(self.martillo[0], self.martillo[1])

            # Tanques Enemigos
            for enemigo in self.enemigos:
                self.dibujar_tanque(enemigo['x'], enemigo['y'], enemigo['dir'], enemigo['color'], es_jugador=False, hp=enemigo['hp'], max_hp=enemigo['max_hp'])

            # Final Boss
            if self.boss_activo and not self.boss_derrotado:
                self.dibujar_boss()

            # Tanque del Jugador
            if self.player_hp > 0:
                self.dibujar_tanque(self.player_x, self.player_y, self.player_dir, self.player_color, es_jugador=True)

            # Proyectiles (Balas)
            for bala in self.balas:
                self.dibujar_bala(bala)

            # Pantalla de Victoria
            if self.victoria:
                self.dibujar_pantalla_victoria()
            elif self.juego_terminado:
                self.dibujar_pantalla_gameover()

    def ejecutar_evento(self, nombre_evento):
        if nombre_evento in self.datos_juego.get('events', {}):
            for accion in self.datos_juego['events'][nombre_evento]:
                verbo, objeto = accion.get('accion'), accion.get('objeto')
                
                if verbo == 'INCREASE_SCORE': self.puntuacion += int(objeto)
                if verbo == 'GAME_OVER': self.juego_terminado = True
                if verbo == 'VICTORY': self.victoria = True

                if self.tipo_juego == 'TETRIS':
                    if verbo == 'SPAWN': self.tetris_spawn_pieza()
                    if verbo == 'MOVE': self.tetris_mover_pieza(accion['params'][0])
                    if verbo == 'ROTATE': self.tetris_rotar_pieza()
                
                elif self.tipo_juego == 'SNAKE':
                    if verbo == 'SPAWN' and objeto == 'PLAYER': self.snake_spawn_jugador(accion)
                    if verbo == 'SPAWN' and objeto == 'FOOD': self.snake_spawn_comida()
                    if verbo == 'MOVE' and objeto == 'PLAYER': self.snake_mover_jugador()
                    if verbo == 'GROW': self.snake_crecer()

                elif self.tipo_juego == 'TANKS':
                    if verbo == 'SPAWN' and objeto == 'PLAYER': self.tanks_spawn_jugador(accion)
                    elif verbo == 'SPAWN' and objeto == 'ENEMY': self.tanks_spawn_enemigo(accion)
                    elif verbo == 'SPAWN' and objeto == 'WALLS': self.tanks_spawn_paredes()
                    elif verbo == 'SPAWN' and objeto == 'BOSS': self.tanks_spawn_boss(accion)
                    elif verbo == 'SPAWN' and objeto == 'HAMMER': self.tanks_spawn_martillo()
                    elif verbo == 'MOVE' and objeto == 'BULLET': pass # Controlado por timer_balas
                    elif verbo == 'MOVE' and objeto == 'ENEMY': pass  # Controlado por timer_mov_enemigos
                    elif verbo == 'FIRE' and objeto == 'BULLET': self.tanks_disparar_jugador()
                    elif verbo == 'SET_DIRECTION': pass # Se gestiona dinamicamente en input

    # =========================================================================
    # METODOS DE LOGICA DE TETRIS (PRESERVADOS INTACTOS)
    # =========================================================================

    def tetris_spawn_pieza(self):
        shapes = list(self.datos_juego['shapes'].keys())
        shape_props = self.datos_juego.get('shape_properties', {})
        weights = []
        for shape in shapes:
            props = shape_props.get(shape, {})
            chance = int(props.get('CHANCE', 10))
            weights.append(chance)
            
        total = sum(weights)
        r = random.uniform(0, total)
        upto = 0
        nombre_pieza = shapes[0]
        
        if getattr(self, 'spawn_powerup', False) and 'POWERUP_PIECE' in shapes:
            nombre_pieza = 'POWERUP_PIECE'
            self.spawn_powerup = False
        else:
            for i, w in enumerate(weights):
                if upto + w >= r:
                    nombre_pieza = shapes[i]
                    break
                upto += w
            
        self.pieza_actual = self.datos_juego['shapes'][nombre_pieza]
        props = shape_props.get(nombre_pieza, {})
        self.color_pieza_actual = props.get('COLOR', '#00FFFF')
        
        self.pieza_x, self.pieza_y, self.pieza_rotacion = self.ancho // 2 - 2, 0, 0
        if self.tetris_verificar_colision(self.pieza_x, self.pieza_y, self.pieza_rotacion):
            self.juego_terminado = True

    def tetris_mover_pieza(self, direccion):
        if not self.pieza_actual: return
        dx, dy = 0, 0
        if direccion == 'LEFT': dx = -1
        elif direccion == 'RIGHT': dx = 1
        elif direccion == 'DOWN': dy = 1
        if not self.tetris_verificar_colision(self.pieza_x + dx, self.pieza_y + dy, self.pieza_rotacion):
            self.pieza_x += dx
            self.pieza_y += dy
        elif dy > 0:
            self.tetris_fijar_pieza()

    def tetris_rotar_pieza(self):
        if not self.pieza_actual: return
        nueva_rotacion = (self.pieza_rotacion + 1) % len(self.pieza_actual)
        if not self.tetris_verificar_colision(self.pieza_x, self.pieza_y, nueva_rotacion):
            self.pieza_rotacion = nueva_rotacion

    def tetris_fijar_pieza(self):
        matriz_pieza = self.pieza_actual[self.pieza_rotacion]
        for y_offset, fila in enumerate(matriz_pieza):
            for x_offset, celda in enumerate(fila):
                if celda == 1:
                    if 0 <= self.pieza_y + y_offset < self.alto and 0 <= self.pieza_x + x_offset < self.ancho:
                        self.grid[self.pieza_y + y_offset][self.pieza_x + x_offset] = 1
        self.pieza_actual = None
        self.tetris_limpiar_lineas()
        self.ejecutar_evento('ON_START')

    def tetris_verificar_colision(self, x, y, rotacion):
        if not self.pieza_actual: return False
        matriz_pieza = self.pieza_actual[rotacion]
        for y_offset, fila in enumerate(matriz_pieza):
            for x_offset, celda in enumerate(fila):
                if celda == 1:
                    nuevo_x, nuevo_y = x + x_offset, y + y_offset
                    if not (0 <= nuevo_x < self.ancho and 0 <= nuevo_y < self.alto and self.grid[nuevo_y][nuevo_x] == 0):
                        return True
        return False

    def tetris_limpiar_lineas(self):
        nuevo_grid = [fila for fila in self.grid if not all(fila)]
        lineas_limpias = self.alto - len(nuevo_grid)
        if lineas_limpias > 0:
            self.grid = [[0] * self.ancho for _ in range(lineas_limpias)] + nuevo_grid
            for _ in range(lineas_limpias): self.ejecutar_evento('ON_LINE_CLEAR')
            self.lineas_limpias_total += lineas_limpias
            if self.lineas_limpias_total >= 2:
                self.spawn_powerup = True
                self.lineas_limpias_total = 0

    # =========================================================================
    # METODOS DE LOGICA DE SNAKE EVOLVED (PRESERVADOS INTACTOS)
    # =========================================================================

    def snake_spawn_jugador(self, accion):
        coords = accion['params'][0] if accion.get('params') else [self.ancho // 2, self.alto // 2]
        self.serpiente_cuerpo = [(coords[0], coords[1])]
        self.serpiente_direccion = (0, 0)

    def snake_posiciones_ocupadas(self):
        ocupadas = set(self.serpiente_cuerpo)
        if self.posicion_comida: ocupadas.add(self.posicion_comida)
        if self.posicion_veneno: ocupadas.add(self.posicion_veneno)
        if self.posicion_powerup: ocupadas.add(self.posicion_powerup)
        for n in self.nubes: ocupadas.add(n)
        return ocupadas

    def snake_spawn_comida(self):
        ocupadas = self.snake_posiciones_ocupadas()
        libres = [(x, y) for x in range(self.ancho) for y in range(self.alto) if (x, y) not in ocupadas]
        if libres:
            self.posicion_comida = random.choice(libres)

    def snake_spawn_veneno(self):
        if self.nivel_actual in ['ENTUSIASTA', 'NYAN_CAT']:
            ocupadas = self.snake_posiciones_ocupadas()
            libres = [(x, y) for x in range(self.ancho) for y in range(self.alto) if (x, y) not in ocupadas]
            if libres:
                self.posicion_veneno = random.choice(libres)
        else:
            self.posicion_veneno = None

    def snake_spawn_powerup(self):
        if self.nivel_actual in ['ENTUSIASTA', 'NYAN_CAT'] and not self.posicion_powerup and not self.powerup_activo:
            ocupadas = self.snake_posiciones_ocupadas()
            libres = [(x, y) for x in range(self.ancho) for y in range(self.alto) if (x, y) not in ocupadas]
            if libres:
                self.posicion_powerup = random.choice(libres)

    def inicializar_nubes(self):
        self.nubes = []
        if self.nivel_actual == 'NYAN_CAT':
            cant_nubes = int(self.obtener_prop_nivel('OBSTACLES', 3))
            posibles = [
                (4, 4), (self.ancho - 5, 4),
                (self.ancho // 2, self.alto // 2),
                (4, self.alto - 5), (self.ancho - 5, self.alto - 5)
            ]
            cabeza = self.serpiente_cuerpo[0] if self.serpiente_cuerpo else (self.ancho // 2, self.alto // 2)
            candidatas = [p for p in posibles if p != cabeza and 0 <= p[0] < self.ancho and 0 <= p[1] < self.alto]
            random.shuffle(candidatas)
            self.nubes = candidatas[:cant_nubes]

    def activar_powerup(self, duracion=None):
        if duracion is None:
            duracion = float(self.obtener_prop_nivel('POWERUP_DURATION', self.powerup_duracion_config))
        self.powerup_activo = True
        self.powerup_tiempo_restante = float(duracion)
        print(">>> POWER-UP 'NO MORIR' ACTIVADO! Duracion: {:.1f} segundos <<<".format(duracion))

    def cambiar_nivel(self, nuevo_nivel):
        self.nivel_actual = nuevo_nivel
        self.velocidad_gravedad = float(self.obtener_prop_nivel('TICK_SPEED', 0.15))
        
        print("\n=======================================================")
        print(">>> CAMBIO DE NIVEL ACTIVADO: {} <<<".format(nuevo_nivel))
        print("Velocidad de Tick: {}s".format(self.velocidad_gravedad))
        
        if nuevo_nivel == 'BABY':
            self.posicion_veneno = None
            self.posicion_powerup = None
            self.nubes = []
        elif nuevo_nivel == 'ENTUSIASTA':
            self.nubes = []
            self.snake_spawn_veneno()
            self.snake_spawn_powerup()
        elif nuevo_nivel == 'NYAN_CAT':
            self.snake_spawn_veneno()
            self.snake_spawn_powerup()
            self.inicializar_nubes()
        print("=======================================================\n")

    def verificar_transicion_nivel(self):
        if not self.niveles_config:
            return

        nyan_cfg = self.niveles_config.get('NYAN_CAT')
        if nyan_cfg:
            umbral_nyan = int(nyan_cfg.get('SCORE_THRESHOLD', 80))
            if self.puntuacion >= umbral_nyan and self.nivel_actual != 'NYAN_CAT':
                self.cambiar_nivel('NYAN_CAT')
                return

        ent_cfg = self.niveles_config.get('ENTUSIASTA')
        if ent_cfg:
            umbral_ent = int(ent_cfg.get('SCORE_THRESHOLD', 30))
            if self.puntuacion >= umbral_ent and self.nivel_actual == 'BABY':
                self.cambiar_nivel('ENTUSIASTA')
                return

    def snake_mover_jugador(self):
        if not self.serpiente_cuerpo: return
        cabeza_x, cabeza_y = self.serpiente_cuerpo[0]
        dir_x, dir_y = self.serpiente_direccion
        if dir_x == 0 and dir_y == 0:
            return
            
        nueva_cabeza = (cabeza_x + dir_x, cabeza_y + dir_y)

        if not (0 <= nueva_cabeza[0] < self.ancho and 0 <= nueva_cabeza[1] < self.alto):
            if self.powerup_activo:
                nueva_cabeza = (nueva_cabeza[0] % self.ancho, nueva_cabeza[1] % self.alto)
            else:
                self.ejecutar_evento('ON_COLLISION_WALL')
                return
            
        if nueva_cabeza in self.serpiente_cuerpo[:-1]:
            if not self.powerup_activo:
                self.ejecutar_evento('ON_COLLISION_SELF')
                return

        if nueva_cabeza in self.nubes:
            if self.powerup_activo:
                print(">>> Invulnerable a la colision con nube obstaculo gracias a 'No Morir' <<<")
            else:
                if self.puntuacion > 0:
                    print(">>> COLISION CON NUBE OBSTACULO! Perdida total de puntos ({}) pero sigue vivo <<<".format(self.puntuacion))
                    self.puntuacion = 0
                else:
                    print(">>> COLISION CON NUBE OBSTACULO SIN PUNTOS! GAME OVER INMEDIATO <<<")
                    self.juego_terminado = True
                    return

        self.serpiente_cuerpo.insert(0, nueva_cabeza)
        crecio = False

        if nueva_cabeza == self.posicion_comida:
            crecio = True
            self.ejecutar_evento('ON_EAT_FOOD')
            self.verificar_transicion_nivel()
            if self.nivel_actual in ['ENTUSIASTA', 'NYAN_CAT'] and not self.posicion_powerup and not self.powerup_activo:
                if random.random() < 0.4:
                    self.snake_spawn_powerup()

        elif self.posicion_veneno and nueva_cabeza == self.posicion_veneno:
            if self.powerup_activo:
                print(">>> Fruta venenosa consumida SIN efecto (Power-Up 'No Morir' activo) <<<")
            else:
                penalizacion = int(self.obtener_prop_nivel('POISON_PENALTY', 10))
                print(">>> FRUTA VENENOSA CONSUMIDA! Penalizacion: -{} puntos <<<".format(penalizacion))
                if self.nivel_actual == 'NYAN_CAT' and self.puntuacion <= 0:
                    self.juego_terminado = True
                    return
                self.puntuacion = max(0, self.puntuacion - penalizacion)
            self.snake_spawn_veneno()

        elif self.posicion_powerup and nueva_cabeza == self.posicion_powerup:
            dur = float(self.obtener_prop_nivel('POWERUP_DURATION', self.powerup_duracion_config))
            self.activar_powerup(dur)
            self.posicion_powerup = None

        if not crecio:
            self.serpiente_cuerpo.pop()

    def snake_cambiar_direccion(self, direccion):
        if direccion == 'UP' and self.serpiente_direccion[1] != 1:
            self.serpiente_direccion = (0, -1)
        elif direccion == 'DOWN' and self.serpiente_direccion[1] != -1:
            self.serpiente_direccion = (0, 1)
        elif direccion == 'LEFT' and self.serpiente_direccion[0] != 1:
            self.serpiente_direccion = (-1, 0)
        elif direccion == 'RIGHT' and self.serpiente_direccion[0] != -1:
            self.serpiente_direccion = (1, 0)

    def snake_crecer(self):
        pass

    # =========================================================================
    # METODOS DE LOGICA DE BRICK TANKS (ACTIVIDAD 5)
    # =========================================================================

    def tanks_spawn_jugador(self, accion):
        """Inicializa la posicion y orientacion del tanque jugador."""
        coords = accion['params'][0] if accion.get('params') else [self.ancho // 2, self.alto - 3]
        self.player_x = coords[0]
        self.player_y = coords[1]
        self.player_dir = (0, -1)
        self.player_hp = self.player_max_hp
        print(">>> Tanque Jugador desplegado en ({}, {}) con {} HP <<<".format(self.player_x, self.player_y, self.player_hp))

    def tanks_spawn_paredes(self):
        """Genera el escenario tactico de muros destructibles (ladrillo) y de acero."""
        self.paredes = {}
        
        # Muro de proteccion alrededor del jugador (abierto al frente para disparo y avance)
        bunker_jugador = [(8, 17), (10, 17), (8, 16), (10, 16), (7, 18), (11, 18)]
        for pos in bunker_jugador:
            self.paredes[pos] = {'type': 'BRICK', 'hp': 1}

        # Bunkers centrales izquierdos y derechos
        for y in range(8, 12):
            for x in range(3, 6):
                if (x, y) == (4, 9):
                    self.paredes[(x, y)] = {'type': 'STEEL', 'hp': 999}
                else:
                    self.paredes[(x, y)] = {'type': 'BRICK', 'hp': 1}

        for y in range(8, 12):
            for x in range(14, 17):
                if (x, y) == (15, 9):
                    self.paredes[(x, y)] = {'type': 'STEEL', 'hp': 999}
                else:
                    self.paredes[(x, y)] = {'type': 'BRICK', 'hp': 1}

        # Pilares centrales
        for x in range(8, 12):
            self.paredes[(x, 7)] = {'type': 'BRICK', 'hp': 1}
            self.paredes[(x, 8)] = {'type': 'BRICK', 'hp': 1}
        self.paredes[(7, 10)] = {'type': 'STEEL', 'hp': 999}
        self.paredes[(12, 10)] = {'type': 'STEEL', 'hp': 999}

        # Coberturas superiores
        for x in range(4, 7):
            self.paredes[(x, 4)] = {'type': 'BRICK', 'hp': 1}
        for x in range(13, 16):
            self.paredes[(x, 4)] = {'type': 'BRICK', 'hp': 1}
        self.paredes[(2, 6)] = {'type': 'STEEL', 'hp': 999}
        self.paredes[(17, 6)] = {'type': 'STEEL', 'hp': 999}

    def tanks_spawn_enemigo(self, accion):
        """Genera un tanque enemigo segun las plantillas definidas en la gramatica."""
        coords = accion['params'][0] if accion.get('params') else [random.randint(1, self.ancho - 2), 2]
        
        # Seleccionar plantilla de enemigo
        nombres_plantillas = list(self.enemy_templates.keys())
        nombre_tipo = random.choice(nombres_plantillas)
        plantilla = self.enemy_templates[nombre_tipo]

        enemigo = {
            'id': self.proximo_enemigo_id,
            'type': nombre_tipo,
            'x': coords[0],
            'y': coords[1],
            'dir': (0, 1), # Inicia avanzando hacia abajo
            'hp': plantilla['hp'],
            'max_hp': plantilla['max_hp'],
            'color': plantilla['color'],
            'points': plantilla['points'],
            'damage': plantilla['damage'],
            'speed': plantilla['speed']
        }
        self.proximo_enemigo_id += 1
        self.enemigos.append(enemigo)
        print(">>> Tanque Enemigo {} spawneado en ({}, {}) [HP: {}, Color: {}] <<<".format(
            nombre_tipo, coords[0], coords[1], enemigo['hp'], enemigo['color']
        ))

    def tanks_spawn_enemigo_aleatorio(self):
        """Genera un nuevo enemigo en las zonas superiores despejadas."""
        spawns_posibles = [(2, 2), (9, 2), (16, 2), (5, 2), (13, 2)]
        random.shuffle(spawns_posibles)
        for sx, sy in spawns_posibles:
            ocupado = False
            if (sx, sy) == (self.player_x, self.player_y): ocupado = True
            for e in self.enemigos:
                if e['x'] == sx and e['y'] == sy: ocupado = True
            if (sx, sy) in self.paredes: ocupado = True
            if not ocupado:
                accion = {'params': [[sx, sy]]}
                self.tanks_spawn_enemigo(accion)
                break

    def tanks_spawn_boss(self, accion):
        """Dispara la transicion al Final Boss (entidad de gran tamano, alta resistencia y danio superior)."""
        coords = accion['params'][0] if accion.get('params') else [self.ancho // 2 - self.boss_ancho // 2, 2]
        self.boss_pos = [coords[0], coords[1]]
        self.boss_activo = True
        self.boss_hp = self.boss_max_hp
        self.boss_dir_x = 1

        # Limpiar el area de 3x3 celdas ocupada por el Boss
        bx, by = self.boss_pos
        for x in range(bx, bx + self.boss_ancho):
            for y in range(by, by + self.boss_alto):
                if (x, y) in self.paredes:
                    del self.paredes[(x, y)]
                # Eliminar enemigos que coincidan con la entrada del Boss
                self.enemigos = [e for e in self.enemigos if not (e['x'] == x and e['y'] == y)]

        print("\n" + "="*65)
        print(">>> ¡ALERTA MAXIMA! HA APARECIDO EL FINAL BOSS: {} <<<".format(self.boss_name))
        print(">>> Tamano: Matriz {}x{} | Puntos de Resistencia: {} HP | Danio: {} <<<".format(
            self.boss_ancho, self.boss_alto, self.boss_hp, self.boss_damage
        ))
        print("=====================================================\n")

    def tanks_forzar_spawn_boss(self):
        """Atajo para forzar la transicion al Final Boss (util para demos y evaluacion)."""
        if not self.boss_activo and not self.boss_derrotado:
            self.score_alcanzado_boss = True
            self.ejecutar_evento('ON_TARGET_SCORE')

    def tanks_demo_golpear_boss(self):
        """Aplica un impacto critico al Final Boss para agilizar la grabacion y validacion."""
        if self.boss_activo and not self.boss_derrotado:
            self.boss_hp = max(0, self.boss_hp - 3)
            print(">>> [DEMO] Impacto critico al Final Boss! HP restante: {}/{} <<<".format(self.boss_hp, self.boss_max_hp))
            if self.boss_hp <= 0:
                self.boss_derrotado = True
                self.boss_activo = False
                self.victoria = True
                self.puntuacion += 500
                print(">>> [DEMO] Final Boss destruido! Mensaje de Victoria activado <<<")
                self.ejecutar_evento('ON_VICTORY')

    def tanks_spawn_martillo(self):
        """Spawnea aleatoriamente un martillito de reparacion en una celda libre."""
        libres = []
        for x in range(2, self.ancho - 2):
            for y in range(4, self.alto - 2):
                if (x, y) not in self.paredes and (x, y) != (self.player_x, self.player_y):
                    libre_e = True
                    for e in self.enemigos:
                        if e['x'] == x and e['y'] == y: libre_e = False; break
                    if self.boss_activo:
                        bx, by = self.boss_pos
                        if bx <= x < bx + self.boss_ancho and by <= y < by + self.boss_alto:
                            libre_e = False
                    if libre_e:
                        libres.append((x, y))
        if libres:
            self.martillo = random.choice(libres)
            print(">>> ¡Ha aparecido un martillito de reparacion en ({}, {})! <<<".format(self.martillo[0], self.martillo[1]))

    def tanks_cambiar_direccion(self, dx, dy):
        """Actualiza la direccion a la que apunta el canon del jugador."""
        self.player_dir = (dx, dy)

    def tanks_mover_jugador(self, dx, dy):
        """Mueve el tanque del jugador gestionando colisiones con muros, enemigos y Boss."""
        nx = self.player_x + dx
        ny = self.player_y + dy

        # Limites del grid
        if not (0 <= nx < self.ancho and 0 <= ny < self.alto):
            return

        # Colision con muros
        if (nx, ny) in self.paredes:
            return

        # Colision con enemigos
        for e in self.enemigos:
            if e['x'] == nx and e['y'] == ny:
                return

        # Colision con el Final Boss
        if self.boss_activo and not self.boss_derrotado:
            bx, by = self.boss_pos
            if bx <= nx < bx + self.boss_ancho and by <= ny < by + self.boss_alto:
                return

        # Aplicar movimiento
        self.player_x = nx
        self.player_y = ny

        # Recoger Martillito de Reparacion
        if self.martillo and (self.player_x, self.player_y) == self.martillo:
            recuperado = min(self.player_max_hp - self.player_hp, self.hammer_heal)
            self.player_hp = min(self.player_max_hp, self.player_hp + self.hammer_heal)
            self.puntuacion += 25
            self.martillo = None
            print(">>> ¡MARTILLITO RECOGIDO! Resistencia recuperada (+{} HP). Estado actual: {}/{} HP <<<".format(
                recuperado, self.player_hp, self.player_max_hp
            ))

    def tanks_disparar_jugador(self):
        """Dispara un proyectil del jugador en la direccion del canon."""
        if self.cooldown_disparo_jugador > 0:
            return
        
        dx, dy = self.player_dir
        bx = float(self.player_x)
        by = float(self.player_y)
        
        self.balas.append({
            'x': bx,
            'y': by,
            'dx': dx,
            'dy': dy,
            'owner': 'PLAYER',
            'damage': self.bullet_damage,
            'color': self.bullet_color
        })
        self.cooldown_disparo_jugador = 0.20
        print(">>> PUM! Jugador dispara proyectil hacia direccion ({}, {}) <<<".format(dx, dy))

    def tanks_actualizar_enemigos(self):
        """Inteligencia Artificial de movimiento para los tanques enemigos."""
        direcciones = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for enemigo in self.enemigos:
            # 60% probabilidad de intentar avanzar hacia el jugador
            dx_jug = self.player_x - enemigo['x']
            dy_jug = self.player_y - enemigo['y']

            if random.random() < 0.6:
                if abs(dx_jug) > abs(dy_jug):
                    dir_deseada = (1, 0) if dx_jug > 0 else (-1, 0)
                else:
                    dir_deseada = (0, 1) if dy_jug > 0 else (0, -1)
            else:
                dir_deseada = random.choice(direcciones)

            enemigo['dir'] = dir_deseada
            nx = enemigo['x'] + dir_deseada[0]
            ny = enemigo['y'] + dir_deseada[1]

            # Verificar si la celda de destino es valida
            if 0 <= nx < self.ancho and 0 <= ny < self.alto and (nx, ny) not in self.paredes:
                # No colisionar con otros enemigos
                otro_e = any(e['id'] != enemigo['id'] and e['x'] == nx and e['y'] == ny for e in self.enemigos)
                # No colisionar con jugador
                con_jug = (nx == self.player_x and ny == self.player_y)
                # No colisionar con Boss
                con_boss = False
                if self.boss_activo and not self.boss_derrotado:
                    bx, by = self.boss_pos
                    con_boss = (bx <= nx < bx + self.boss_ancho and by <= ny < by + self.boss_alto)

                if not otro_e and not con_jug and not con_boss:
                    enemigo['x'] = nx
                    enemigo['y'] = ny

    def tanks_disparo_enemigos(self):
        """Logica de disparo autonomo de los tanques enemigos."""
        for enemigo in self.enemigos:
            # Si el enemigo esta alineado con el jugador o 30% al azar
            mismo_x = (enemigo['x'] == self.player_x)
            mismo_y = (enemigo['y'] == self.player_y)

            if mismo_x or mismo_y or random.random() < 0.35:
                # Determinar direccion de disparo hacia el jugador
                if mismo_x:
                    dir_disp = (0, 1) if self.player_y > enemigo['y'] else (0, -1)
                elif mismo_y:
                    dir_disp = (1, 0) if self.player_x > enemigo['x'] else (-1, 0)
                else:
                    dir_disp = enemigo['dir']

                enemigo['dir'] = dir_disp
                bx = float(enemigo['x'])
                by = float(enemigo['y'])

                self.balas.append({
                    'x': bx,
                    'y': by,
                    'dx': dir_disp[0],
                    'dy': dir_disp[1],
                    'owner': 'ENEMY',
                    'damage': enemigo['damage'],
                    'color': '#F87171'
                })

    def tanks_actualizar_boss(self):
        """Control del Final Boss: patrulla horizontal y rafagas pesadas hacia el jugador."""
        self.timer_boss_mov += 0.05
        if self.timer_boss_mov >= self.intervalo_boss_mov:
            self.timer_boss_mov = 0.0
            bx, by = self.boss_pos
            nuevo_bx = bx + self.boss_dir_x
            if nuevo_bx <= 1 or nuevo_bx + self.boss_ancho >= self.ancho - 1:
                self.boss_dir_x *= -1
            else:
                self.boss_pos[0] = nuevo_bx

        # Disparo pesado del Boss reducido 6 veces (cada 5.0 segundos)
        self.timer_boss_disparo += 0.05
        if self.timer_boss_disparo >= self.intervalo_boss_disparo:
            self.timer_boss_disparo = 0.0
            bx, by = self.boss_pos
            bcx = bx + self.boss_ancho // 2
            b_salida_y = by + self.boss_alto

            # Disparo frontal directo con alto danio (25 HP)
            self.balas.append({
                'x': float(bcx),
                'y': float(b_salida_y),
                'dx': 0,
                'dy': 1,
                'owner': 'BOSS',
                'damage': self.boss_damage,
                'color': '#FF0055'
            })
            print(">>> ¡EL FINAL BOSS DISPARA RAFAGA DE ALTO IMPACTO ({} DANIO)! <<<".format(self.boss_damage))

    def tanks_ajustar_velocidad(self, delta):
        """Ajusta dinamicamente la velocidad en vivo con teclas + y -."""
        self.intervalo_balas = max(0.08, min(0.60, self.intervalo_balas + delta))
        self.intervalo_enemigos_mov = max(0.40, min(3.0, self.intervalo_enemigos_mov + delta * 4))
        self.intervalo_enemigos_disparo = max(1.5, min(8.0, self.intervalo_enemigos_disparo + delta * 10))
        print(">>> VELOCIDAD AJUSTADA: Balas {:.2f}s | Enemigos {:.2f}s | Disparo {:.2f}s <<<".format(
            self.intervalo_balas, self.intervalo_enemigos_mov, self.intervalo_enemigos_disparo
        ))

    def tanks_set_modo_velocidad(self, modo):
        """Permite alternar entre presets de velocidad con teclas 1, 2 y 3."""
        if modo == 'LENTO': # 6x mas lento (Modo por defecto recomendado)
            self.intervalo_balas = 0.25
            self.intervalo_enemigos_mov = 1.30
            self.intervalo_enemigos_disparo = 4.50
            self.intervalo_boss_mov = 1.80
            self.intervalo_boss_disparo = 5.0
            print(">>> MODO VELOCIDAD: LENTO (6x reducido - Maximo control tactico y comodo) <<<")
        elif modo == 'MEDIO':
            self.intervalo_balas = 0.16
            self.intervalo_enemigos_mov = 0.70
            self.intervalo_enemigos_disparo = 3.0
            self.intervalo_boss_mov = 1.00
            self.intervalo_boss_disparo = 3.5
            print(">>> MODO VELOCIDAD: MEDIO (Equilibrado) <<<")
        elif modo == 'RAPIDO':
            self.intervalo_balas = 0.10
            self.intervalo_enemigos_mov = 0.40
            self.intervalo_enemigos_disparo = 2.0
            self.intervalo_boss_mov = 0.60
            self.intervalo_boss_disparo = 2.0
            print(">>> MODO VELOCIDAD: RAPIDO (Arcade desafiante) <<<")

    def tanks_mover_balas(self):
        """Mueve todos los proyectiles y gestiona colisiones completas."""
        balas_a_conservar = []
        
        for bala in self.balas:
            # Avanzar 1 celda en direccion de la bala
            bala['x'] += bala['dx']
            bala['y'] += bala['dy']
            cx = int(round(bala['x']))
            cy = int(round(bala['y']))

            # 1. Colision con bordes del mapa
            if not (0 <= cx < self.ancho and 0 <= cy < self.alto):
                continue

            # 2. Colision con muros
            if (cx, cy) in self.paredes:
                muro = self.paredes[(cx, cy)]
                if muro['type'] == 'BRICK':
                    del self.paredes[(cx, cy)]
                    print(">>> Proyectil destruyo bloque de muro en ({}, {}) <<<".format(cx, cy))
                # La bala impacta contra el muro y se extingue
                continue

            # 3. Colision Bala Jugador vs Tanques Enemigos
            if bala['owner'] == 'PLAYER':
                impacto_enemigo = False
                for enemigo in list(self.enemigos):
                    if enemigo['x'] == cx and enemigo['y'] == cy:
                        enemigo['hp'] -= bala['damage']
                        impacto_enemigo = True
                        if enemigo['hp'] <= 0:
                            print(">>> ¡ENEMIGO {} DESTRUIDO! (+{} Puntos) <<<".format(enemigo['type'], enemigo['points']))
                            self.puntuacion += enemigo['points']
                            self.enemigos.remove(enemigo)
                            
                            # Probabilidad del 35% de generar martillito de recuperacion
                            if random.random() < 0.35 and not self.martillo:
                                self.tanks_spawn_martillo()
                        else:
                            print(">>> Enemigo impactado! HP restante: {}/{} <<<".format(enemigo['hp'], enemigo['max_hp']))
                        break
                if impacto_enemigo:
                    continue

                # 4. Colision Bala Jugador vs Final Boss
                if self.boss_activo and not self.boss_derrotado:
                    bx, by = self.boss_pos
                    if bx <= cx < bx + self.boss_ancho and by <= cy < by + self.boss_alto:
                        self.boss_hp -= 1
                        print(">>> ¡IMPACTO EXITOSO AL FINAL BOSS! Resistencia restante: {}/{} HP <<<".format(
                            self.boss_hp, self.boss_max_hp
                        ))
                        if self.boss_hp <= 0:
                            self.boss_derrotado = True
                            self.boss_activo = False
                            self.victoria = True
                            self.puntuacion += 500
                            print("\n" + "="*65)
                            print(">>> ¡VICTORIA TOTAL! EL FINAL BOSS HA SIDO DERROTADO <<<")
                            print(">>> PUNTUACION FINAL: {} PUNTOS <<<".format(self.puntuacion))
                            print("=====================================================\n")
                            self.ejecutar_evento('ON_VICTORY')
                        continue

            # 5. Colision Bala Enemiga o de Boss vs Tanque Jugador
            elif bala['owner'] in ['ENEMY', 'BOSS']:
                if cx == self.player_x and cy == self.player_y:
                    danio = bala['damage']
                    self.player_hp = max(0, self.player_hp - danio)
                    origen = "FINAL BOSS" if bala['owner'] == 'BOSS' else "ENEMIGO"
                    print(">>> ¡JUGADOR IMPACTADO POR {}! -{} HP. Resistencia restante: {}/{} <<<".format(
                        origen, danio, self.player_hp, self.player_max_hp
                    ))
                    if self.player_hp <= 0:
                        self.juego_terminado = True
                        print("\n>>> TU TANQUE HA SIDO DESTRUIDO - GAME OVER <<<")
                        self.ejecutar_evento('ON_GAME_OVER')
                    continue

            balas_a_conservar.append(bala)

        # 6. Colision de balas entre si (bala jugador vs bala enemiga se anulan)
        balas_finales = []
        for i, b1 in enumerate(balas_a_conservar):
            chocada = False
            for j, b2 in enumerate(balas_a_conservar):
                if i != j and b1['owner'] != b2['owner']:
                    if int(round(b1['x'])) == int(round(b2['x'])) and int(round(b1['y'])) == int(round(b2['y'])):
                        chocada = True
                        break
            if not chocada:
                balas_finales.append(b1)

        self.balas = balas_finales

    # =========================================================================
    # METODOS DE SALIDA (ADAPTADOS A GUI)
    # =========================================================================

    def mostrar_game_over(self):
        print("GAME OVER! Puntuacion Final:", self.puntuacion)
        try:
            self.root.destroy()
        except Exception:
            pass
        sys.exit(0)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python3 runtime.py <archivo_juego.json>")
        sys.exit(1)
    archivo_juego = sys.argv[1]
    try:
        with open(archivo_juego, 'r') as f:
            datos_juego = json.load(f)
    except IOError:
        print("Error: No se pudo encontrar el archivo " + archivo_juego)
        sys.exit(1)
    juego = Juego(datos_juego)
    juego.run()
