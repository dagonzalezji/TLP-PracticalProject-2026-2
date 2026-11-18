# -*- coding: utf-8 -*-
# test_actividad5.py
# Suite de pruebas automatizadas para la Actividad 5: Brick Tanks y Retrocompatibilidad

import sys
import os
import json
import unittest

# Asegurar ruta al directorio raiz
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Importar compiler y runtime
import compiler
import runtime

class TestActividad5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        print("\n=======================================================")
        print("  INICIANDO SUITE DE PRUEBAS AUTOMATIZADAS - ACTIVIDAD 5")
        print("=======================================================")

    def test_01_compilacion_tanks(self):
        """Verifica la compilacion de games/tanks.brick a games/tanks.json."""
        with open("games/tanks.brick", "r") as f:
            codigo = f.read()
        tokens = compiler.lexer(codigo)
        parser = compiler.Parser(tokens)
        ast = parser.parse()
        compiler.generar_codigo(ast, "games/tanks.json")
        
        self.assertEqual(ast['tipo_juego'], 'TANKS')
        self.assertEqual(ast['config']['grid_size'], [20, 20])
        self.assertEqual(ast['config']['target_score'], 300)
        print("  [OK] Compilacion de games/tanks.brick -> games/tanks.json")

    def test_02_verificacion_ast_shapes_y_boss(self):
        """Verifica la definicion formal de tipos, propiedades y bloque BOSS en el AST."""
        with open("games/tanks.json", "r") as f:
            datos = json.load(f)

        # 1. Tanque Jugador
        props_player = datos['shape_properties'].get('PLAYER_TANK')
        self.assertIsNotNone(props_player)
        self.assertEqual(props_player['TYPE'], 'PLAYER')
        self.assertEqual(props_player['COLOR'], '#00E5FF')
        self.assertEqual(int(props_player['HP']), 100)

        # 2. Tanques Enemigos Multiples
        for enemy_type in ['ENEMY_SCOUT', 'ENEMY_HEAVY', 'ENEMY_SNIPER']:
            props_e = datos['shape_properties'].get(enemy_type)
            self.assertIsNotNone(props_e)
            self.assertEqual(props_e['TYPE'], 'ENEMY')
            self.assertTrue('COLOR' in props_e)
            self.assertTrue('HP' in props_e)
            self.assertTrue('DAMAGE' in props_e)

        # 3. Final Boss
        boss_data = datos.get('boss')
        self.assertIsNotNone(boss_data)
        self.assertEqual(boss_data['name'], 'MEGA_FORTRESS')
        self.assertEqual(int(boss_data['properties']['HP']), 10)
        self.assertEqual(boss_data['properties']['COLOR'], '#DC2626')
        self.assertEqual(int(boss_data['properties']['DAMAGE']), 25)
        # Matriz 3x3 de gran tamano
        shape_matrix = boss_data['shape'][0]
        self.assertEqual(len(shape_matrix), 3)
        self.assertEqual(len(shape_matrix[0]), 3)

        # 4. Proyectil y Martillito
        self.assertEqual(datos['shape_properties']['BULLET']['TYPE'], 'BULLET')
        self.assertEqual(datos['shape_properties']['HAMMER']['TYPE'], 'ITEM')
        self.assertEqual(int(datos['shape_properties']['HAMMER']['HEAL']), 25)

        # 5. Evento ON TARGET_SCORE
        self.assertIn('ON_TARGET_SCORE', datos['events'])
        print("  [OK] Verificacion de AST: PLAYER, ENEMY (multiples), bloque BOSS (3x3), BULLET, HAMMER y TARGET_SCORE")

    def test_03_retrocompatibilidad_compilacion_juegos_anteriores(self):
        """Garantiza retrocompatibilidad total compilando Tetris y Snake."""
        archivos = [
            ("games/tetris.brick", "games/tetris.json", "TETRIS"),
            ("games/tetris_viejo.brick", "games/tetris_viejo.json", "TETRIS"),
            ("games/snake.brick", "games/snake.json", "SNAKE"),
            ("games/snake_evolved.brick", "games/snake_evolved.json", "SNAKE")
        ]
        for brick_file, json_file, tipo_esperado in archivos:
            if os.path.exists(brick_file):
                with open(brick_file, "r") as f:
                    codigo = f.read()
                tokens = compiler.lexer(codigo)
                parser = compiler.Parser(tokens)
                ast = parser.parse()
                compiler.generar_codigo(ast, json_file)
                self.assertEqual(ast['tipo_juego'], tipo_esperado)
                print("  [OK] Retrocompatibilidad compilacion: {}".format(brick_file))

    def test_04_mecanicas_combate_tanks(self):
        """Simula mecanicas de combate: disparo, colision con muros y enemigos, martillo y boss."""
        with open("games/tanks.json", "r") as f:
            datos = json.load(f)

        juego = runtime.Juego(datos)
        
        # Ocultar ventana para modo headless durante la prueba
        juego.root.withdraw()

        try:
            # 1. Estado inicial del jugador
            self.assertEqual(juego.player_hp, 100)
            self.assertEqual(juego.player_dir, (0, -1))
            self.assertTrue(len(juego.paredes) > 0)
            self.assertTrue(len(juego.enemigos) > 0)

            # 2. Disparo de proyectil del jugador
            num_balas_antes = len(juego.balas)
            juego.cooldown_disparo_jugador = 0
            juego.tanks_disparar_jugador()
            self.assertEqual(len(juego.balas), num_balas_antes + 1)
            bala = juego.balas[-1]
            self.assertEqual(bala['owner'], 'PLAYER')
            self.assertEqual(bala['dx'], 0)
            self.assertEqual(bala['dy'], -1)

            # 3. Colision de bala con muro de ladrillo
            # Colocar un muro justo arriba de la bala
            cx, cy = int(round(bala['x'])), int(round(bala['y'])) - 1
            juego.paredes[(cx, cy)] = {'type': 'BRICK', 'hp': 1}
            juego.tanks_mover_balas()
            self.assertNotIn((cx, cy), juego.paredes) # Muro destruido!

            # 4. Colision con enemigo
            puntos_antes = juego.puntuacion
            enemigo_test = {
                'id': 999, 'type': 'ENEMY_SCOUT', 'x': 5, 'y': 5,
                'dir': (0, 1), 'hp': 1, 'max_hp': 1, 'color': '#EF4444',
                'points': 50, 'damage': 10, 'speed': 2
            }
            juego.enemigos.append(enemigo_test)
            # Crear bala que impacte en (5, 5)
            juego.balas.append({
                'x': 5, 'y': 6, 'dx': 0, 'dy': -1, 'owner': 'PLAYER', 'damage': 1, 'color': '#FDE047'
            })
            juego.tanks_mover_balas()
            self.assertNotIn(enemigo_test, juego.enemigos) # Enemigo eliminado!
            self.assertEqual(juego.puntuacion, puntos_antes + 50)

            # 5. Martillito de recuperacion
            juego.player_hp = 60 # Simular danio recibido
            juego.martillo = (juego.player_x, juego.player_y - 1)
            juego.tanks_mover_jugador(0, -1) # Moverse sobre el martillo
            self.assertEqual(juego.player_hp, 85) # 60 + 25 = 85
            self.assertIsNone(juego.martillo) # Martillo consumido

            # 6. Transicion y combate con Final Boss
            self.assertFalse(juego.boss_activo)
            juego.tanks_forzar_spawn_boss()
            self.assertTrue(juego.boss_activo)
            self.assertEqual(juego.boss_hp, 10)
            self.assertEqual(juego.boss_ancho, 3)
            self.assertEqual(juego.boss_alto, 3)

            # Danio al Final Boss con proyectil
            bx, by = juego.boss_pos
            # Boss ocupa y: by..(by+2) -> 2..4. Una bala en y=5 con dy=-1 llega a y=4 (impacto)
            juego.balas.append({
                'x': bx + 1, 'y': by + 3, 'dx': 0, 'dy': -1, 'owner': 'PLAYER', 'damage': 1, 'color': '#FDE047'
            })
            juego.tanks_mover_balas()
            self.assertEqual(juego.boss_hp, 9) # HP reducida de 10 a 9!

            # Derrota del Final Boss y Victoria
            juego.boss_hp = 1
            juego.balas.append({
                'x': bx + 1, 'y': by + 3, 'dx': 0, 'dy': -1, 'owner': 'PLAYER', 'damage': 1, 'color': '#FDE047'
            })
            juego.tanks_mover_balas()
            self.assertEqual(juego.boss_hp, 0)
            self.assertTrue(juego.boss_derrotado)
            self.assertTrue(juego.victoria)

            # 7. Danio al Jugador y Game Over
            juego.victoria = False
            juego.player_hp = 20
            juego.balas.append({
                'x': juego.player_x, 'y': juego.player_y - 1, 'dx': 0, 'dy': 1, 'owner': 'BOSS', 'damage': 25, 'color': '#FF0055'
            })
            juego.tanks_mover_balas()
            self.assertEqual(juego.player_hp, 0)
            self.assertTrue(juego.juego_terminado)

            print("  [OK] Mecanicas de combate: disparo, destruccion de muros, muerte de enemigos, martillo de recuperacion, Final Boss HP y estado de Victoria")
        finally:
            juego.root.destroy()

if __name__ == '__main__':
    unittest.main()
