# -*- coding: utf-8 -*-
# test_actividad6.py
# Suite de Validacion Integral - Actividad 6: Integracion Total y Proyecto Unificado
# Verifica los Escenarios A, B, C, D, Compilador Flexible y Runtime Polimorfico.

import sys
import os
import json
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import compiler
import runtime


class TestActividad6IntegracionTotal(unittest.TestCase):

    def _compilar_y_cargar(self, ruta_brick):
        with open(ruta_brick, 'r') as f:
            codigo = f.read()
        tokens = compiler.lexer(codigo)
        parser = compiler.Parser(tokens)
        ast = parser.parse()
        ruta_json = ruta_brick.replace('.brick', '.json')
        compiler.generar_codigo(ast, ruta_json)
        with open(ruta_json, 'r') as f:
            return json.load(f)

    def test_01_escenario_a_originales(self):
        """Escenario A: tetris_viejo.brick y snake.brick mantienen simplicidad inicial."""
        datos_tetris = self._compilar_y_cargar("games/tetris_viejo.brick")
        datos_snake = self._compilar_y_cargar("games/snake.brick")

        self.assertEqual(datos_tetris['tipo_juego'], 'TETRIS')
        self.assertEqual(datos_tetris['config']['default_chance'], 10)
        self.assertEqual(datos_snake['tipo_juego'], 'SNAKE')
        self.assertEqual(datos_snake['levels'], {})
        self.assertEqual(datos_snake['config']['default_level'], 'BABY')

        j_t = runtime.Juego(datos_tetris)
        j_t.root.withdraw()
        try:
            self.assertIsInstance(j_t.modulo, runtime.ModuloTetris)
            self.assertIsNotNone(j_t.pieza_actual)
            j_t.tetris_rotar_pieza()
            j_t.tetris_mover_pieza('DOWN')
        finally:
            j_t.root.destroy()

        j_s = runtime.Juego(datos_snake)
        j_s.root.withdraw()
        try:
            self.assertIsInstance(j_s.modulo, runtime.ModuloSnake)
            self.assertEqual(j_s.nivel_actual, 'BABY')
            self.assertEqual(j_s.velocidad_gravedad, 0.15)
            self.assertIsNone(j_s.posicion_veneno)
            self.assertEqual(j_s.nubes, [])
        finally:
            j_s.root.destroy()
        print("  [OK] Escenario A: tetris_viejo.brick y snake.brick originales verificados")

    def test_02_escenario_b_tetris_reborn(self):
        """Escenario B: tetris.brick con rotaciones, colores, CHANCE y Power-Up."""
        datos = self._compilar_y_cargar("games/tetris.brick")
        self.assertEqual(datos['shape_properties']['I_PIECE']['COLOR'], '#00FFFF')
        self.assertEqual(datos['shape_properties']['POWERUP_PIECE']['CHANCE'], '0')

        j = runtime.Juego(datos)
        j.root.withdraw()
        try:
            self.assertIsInstance(j.modulo, runtime.ModuloTetris)
            # Simular limpieza de 2 lineas para activar spawn de Power-Up
            j.grid[-1] = [1] * j.ancho
            j.grid[-2] = [1] * j.ancho
            j.tetris_limpiar_lineas()
            self.assertTrue(j.spawn_powerup)
            j.tetris_spawn_pieza()
            self.assertFalse(j.spawn_powerup)
            self.assertEqual(j.color_pieza_actual, '#FFFFFF')
        finally:
            j.root.destroy()
        print("  [OK] Escenario B: tetris.brick extendido (CHANCE, colores, Power-Up) verificado")

    def test_03_escenario_c_snake_evolved(self):
        """Escenario C: snake_evolved.brick con 3 niveles, veneno, nubes y Nyan Cat."""
        datos = self._compilar_y_cargar("games/snake_evolved.brick")
        j = runtime.Juego(datos)
        j.root.withdraw()
        try:
            self.assertIsInstance(j.modulo, runtime.ModuloSnake)
            self.assertEqual(j.forma_cuerpo, 'CIRCULAR')
            j.cambiar_nivel('ENTUSIASTA')
            self.assertEqual(j.velocidad_gravedad, 0.10)
            self.assertIsNotNone(j.posicion_veneno)
            j.cambiar_nivel('NYAN_CAT')
            self.assertEqual(j.velocidad_gravedad, 0.05)
            self.assertEqual(len(j.nubes), 3)
            j.activar_powerup(6.0)
            self.assertTrue(j.powerup_activo)
        finally:
            j.root.destroy()
        print("  [OK] Escenario C: snake_evolved.brick multinivel y Power-Up verificado")

    def test_04_escenario_d_brick_tanks(self):
        """Escenario D: tanks.brick con combate, proyectiles, martillo y Final Boss."""
        datos = self._compilar_y_cargar("games/tanks.brick")
        j = runtime.Juego(datos)
        j.root.withdraw()
        try:
            self.assertIsInstance(j.modulo, runtime.ModuloTanks)
            self.assertEqual(j.player_hp, 100)
            j.tanks_disparar_jugador()
            self.assertEqual(len(j.balas), 1)
            j.tanks_forzar_spawn_boss()
            self.assertTrue(j.boss_activo)
            self.assertEqual(j.boss_hp, 10)
            j.boss_hp = 1
            bx, by = j.boss_pos
            j.balas.append({'x': bx + 1, 'y': by + 3, 'dx': 0, 'dy': -1, 'owner': 'PLAYER', 'damage': 1, 'color': '#FDE047'})
            j.tanks_mover_balas()
            self.assertTrue(j.victoria)
        finally:
            j.root.destroy()
        print("  [OK] Escenario D: tanks.brick (combate y Final Boss) verificado")

    def test_05_compilador_ignora_etiquetas_cruzadas(self):
        """Verifica que el compilador ignore etiquetas no usadas en un tipo de juego."""
        codigo_mixto = """
        GAME_TYPE TANKS
        DEFINE SHAPE PLAYER_TANK:
          TYPE: PLAYER
          COLOR: #00E5FF
          CHANCE: 99
          DURATION: 5
          HP: 100
          STATE 1:
            [1]
        END
        ON START:
          SPAWN PLAYER AT (5, 5)
        END
        """
        tokens = compiler.lexer(codigo_mixto)
        ast = compiler.Parser(tokens).parse()
        props = ast['shape_properties']['PLAYER_TANK']
        self.assertIn('TYPE', props)
        self.assertIn('HP', props)
        self.assertNotIn('CHANCE', props)
        self.assertNotIn('DURATION', props)
        self.assertEqual(ast['config']['grid_size'], [20, 20])
        self.assertEqual(ast['config']['target_score'], 300)
        print("  [OK] Compilador tolerante: ignora etiquetas ajenas y asigna defaults")


if __name__ == '__main__':
    print("\n=======================================================")
    print("  SUITE DE INTEGRACION TOTAL - ACTIVIDAD 6 (A, B, C, D)")
    print("=======================================================")
    unittest.main()
