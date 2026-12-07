# compiler.py
# Compilador Unico y Polimorfico para BrickScript (Actividad 6 - Proyecto Unificado)
# Soporta retrocompatibilidad total: Tetris Original/Reborn, Snake Original/Evolved y Brick Tanks
# Uso: python3 compiler.py <archivo_entrada.brick>

import sys
import re
import json


def lexer(codigo_fuente):
    """Tokeniza un programa fuente .brick preservando colores hexadecimales y decimales."""
    colores = re.findall(r'#[0-9A-Fa-f]{6}', codigo_fuente)
    for i, c in enumerate(colores):
        codigo_fuente = codigo_fuente.replace(c, "__COLOR{}__".format(i))

    codigo_fuente = re.sub(r'#.*', '', codigo_fuente)

    for i, c in enumerate(colores):
        codigo_fuente = codigo_fuente.replace("__COLOR{}__".format(i), c)

    token_regex = r'#[0-9A-Fa-f]{6}|\b[A-Z_]+\b|-?\d+\.\d+|-?\d+|[\[\](),:]'
    tokens = re.findall(token_regex, codigo_fuente)
    return tokens


class Parser:
    """Analizador sintactico unificado y tolerante a etiquetas opcionales por tipo de juego."""

    PROPIEDADES_POR_JUEGO = {
        'TETRIS': {'COLOR', 'CHANCE', 'TYPE'},
        'SNAKE': {'TYPE', 'COLOR', 'DURATION', 'CHANCE'},
        'TANKS': {'TYPE', 'COLOR', 'HP', 'DAMAGE', 'SPEED', 'POINTS', 'HEAL', 'DESTRUCTIBLE'}
    }

    def __init__(self, tokens):
        self.tokens = tokens
        self.posicion = 0
        self.ast = {
            "tipo_juego": None,
            "config": {},
            "shapes": {},
            "events": {},
            "shape_properties": {},
            "levels": {},
            "boss": {}
        }

    def parse(self):
        """Recorre los tokens de primer nivel, construye el AST y aplica valores por defecto."""
        while self.posicion < len(self.tokens):
            token_actual = self.tokens[self.posicion]
            if token_actual == 'GAME_TYPE':
                self.parsear_tipo_juego()
            elif token_actual == 'GAME_GRID':
                self.parsear_grid()
            elif token_actual == 'TARGET_SCORE':
                self.parsear_target_score()
            elif token_actual == 'LEVELS':
                self.parsear_levels()
            elif token_actual == 'DEFINE':
                self.parsear_shape()
            elif token_actual == 'BOSS':
                self.parsear_boss()
            elif token_actual == 'ON':
                self.parsear_evento()
            else:
                self.posicion += 1

        self._normalizar_defaults()
        return self.ast

    def _normalizar_defaults(self):
        """Aplica valores por defecto retrocompatibles y filtra/normaliza configuracion."""
        if not self.ast['tipo_juego']:
            self.ast['tipo_juego'] = 'TETRIS'

        tipo = self.ast['tipo_juego']
        if 'grid_size' not in self.ast['config']:
            self.ast['config']['grid_size'] = [18, 18] if tipo == 'SNAKE' else ([20, 20] if tipo == 'TANKS' else [10, 20])

        # Asignacion de valores por defecto segun tipo de juego sin romper AST retrocompatibles
        if tipo == 'SNAKE' and not self.ast['levels']:
            self.ast['config']['default_level'] = 'BABY'
            self.ast['config']['default_tick_speed'] = 0.15
        elif tipo == 'TANKS':
            self.ast['config'].setdefault('target_score', 300)
        elif tipo == 'TETRIS':
            self.ast['config'].setdefault('default_color', '#00FFFF')
            self.ast['config'].setdefault('default_chance', 10)

        # Ignorar/filtrar etiquetas irrelevantes si un archivo mezcla atributos de otro juego
        permitidas = self.PROPIEDADES_POR_JUEGO.get(tipo)
        if permitidas is not None:
            for nombre_shape, props in list(self.ast['shape_properties'].items()):
                if nombre_shape == self.ast.get('boss', {}).get('name'):
                    continue
                self.ast['shape_properties'][nombre_shape] = {
                    k: v for k, v in props.items() if k in permitidas
                }

    def consumir(self, token_esperado=None):
        """Consume el token actual validando opcionalmente su valor esperado."""
        if self.posicion < len(self.tokens):
            token = self.tokens[self.posicion]
            if token_esperado and token != token_esperado:
                raise Exception("Error de sintaxis: Se esperaba '" + token_esperado + "' pero se encontro '" + token + "'")
            self.posicion += 1
            return token
        if token_esperado:
            raise Exception("Error de sintaxis: Se esperaba '" + token_esperado + "' pero se llego al final del archivo.")
        return None

    def parsear_tipo_juego(self):
        self.consumir('GAME_TYPE')
        self.ast['tipo_juego'] = self.consumir()

    def parsear_grid(self):
        self.consumir('GAME_GRID')
        self.consumir('(')
        ancho = int(self.consumir())
        self.consumir(',')
        alto = int(self.consumir())
        self.consumir(')')
        self.ast['config']['grid_size'] = [ancho, alto]

    def parsear_target_score(self):
        self.consumir('TARGET_SCORE')
        if self.posicion < len(self.tokens) and self.tokens[self.posicion] == ':':
            self.consumir(':')
        self.ast['config']['target_score'] = int(self.consumir())

    def parsear_levels(self):
        self.consumir('LEVELS')
        self.consumir(':')
        while self.posicion < len(self.tokens) and self.tokens[self.posicion] != 'END':
            self.consumir('LEVEL')
            nombre_nivel = self.consumir()
            self.consumir(':')
            props = {}
            while self.posicion < len(self.tokens) and self.tokens[self.posicion] != 'END':
                prop = self.consumir()
                self.consumir(':')
                val = self.consumir()
                props[prop] = val
            self.consumir('END')
            self.ast['levels'][nombre_nivel] = props
        self.consumir('END')

    def _parsear_propiedades_y_estados(self):
        """Helper compartido para extraer pares PROP: VAL y matrices STATE N: de SHAPE o BOSS."""
        props = {}
        while self.posicion < len(self.tokens) and self.tokens[self.posicion] not in ['STATE', 'END']:
            if self.posicion + 1 < len(self.tokens) and self.tokens[self.posicion + 1] == ':':
                prop = self.consumir()
                self.consumir(':')
                val = self.consumir()
                props[prop] = val
            else:
                break

        estados = []
        while self.posicion < len(self.tokens) and self.tokens[self.posicion] == 'STATE':
            self.consumir('STATE')
            self.consumir()
            self.consumir(':')
            matriz = []
            while self.posicion < len(self.tokens) and self.tokens[self.posicion] == '[':
                fila = []
                self.consumir('[')
                while self.tokens[self.posicion] != ']':
                    fila.append(int(self.consumir()))
                    if self.tokens[self.posicion] == ',':
                        self.consumir(',')
                self.consumir(']')
                matriz.append(fila)
            estados.append(matriz)
        self.consumir('END')
        return props, estados

    def parsear_shape(self):
        self.consumir('DEFINE')
        self.consumir('SHAPE')
        nombre_shape = self.consumir()
        self.consumir(':')
        props, estados = self._parsear_propiedades_y_estados()
        self.ast['shape_properties'][nombre_shape] = props
        self.ast['shapes'][nombre_shape] = estados

    def parsear_boss(self):
        self.consumir('BOSS')
        nombre_boss = self.consumir()
        self.consumir(':')
        props, estados = self._parsear_propiedades_y_estados()
        self.ast['boss'] = {
            'name': nombre_boss,
            'properties': props,
            'shape': estados
        }
        self.ast['shapes'][nombre_boss] = estados
        self.ast['shape_properties'][nombre_boss] = props

    def parsear_evento(self):
        self.consumir('ON')
        nombre_evento = 'ON_' + self.consumir()
        self.consumir(':')
        acciones = []
        palabras_clave = {
            'END', 'ON', 'DEFINE', 'BOSS', 'SPAWN', 'MOVE', 'ROTATE', 'FIRE',
            'INCREASE_SCORE', 'SET_DIRECTION', 'GROW', 'GAME_OVER', 'VICTORY',
            'LEVELS', 'TARGET_SCORE'
        }
        while self.posicion < len(self.tokens) and self.tokens[self.posicion] != 'END':
            verbo = self.consumir()

            if verbo in ['GAME_OVER', 'VICTORY']:
                acciones.append({'accion': verbo, 'objeto': None, 'params': []})
                continue

            objeto = self.consumir()
            params = []
            if self.posicion < len(self.tokens) and self.tokens[self.posicion] == 'AT':
                self.consumir('AT')
                if self.tokens[self.posicion] == 'RANDOM':
                    params.append(self.consumir())
                else:
                    self.consumir('(')
                    x = int(self.consumir())
                    self.consumir(',')
                    y = int(self.consumir())
                    self.consumir(')')
                    params.append([x, y])
            else:
                while self.posicion < len(self.tokens) and self.tokens[self.posicion] not in palabras_clave:
                    params.append(self.consumir())
            acciones.append({'accion': verbo, 'objeto': objeto, 'params': params})
        self.consumir('END')
        self.ast['events'][nombre_evento] = acciones


def generar_codigo(ast, archivo_salida):
    """Serializa el AST compilado a formato JSON."""
    with open(archivo_salida, 'w') as f:
        json.dump(ast, f, indent=2)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python3 compiler.py <archivo_entrada.brick>")
        sys.exit(1)
    archivo_entrada = sys.argv[1]
    archivo_salida = archivo_entrada.replace('.brick', '.json')
    print("Compilando " + archivo_entrada + "...")
    try:
        with open(archivo_entrada, 'r') as f:
            codigo = f.read()
        tokens = lexer(codigo)
        parser = Parser(tokens)
        ast = parser.parse()
        generar_codigo(ast, archivo_salida)
        print("Compilacion exitosa! Archivo de juego creado en " + archivo_salida)
    except Exception as e:
        print("\n!!! ERROR DE COMPILACION !!!")
        print(str(e))
        sys.exit(1)
