# Tetris

Tetris clásico hecho en Python con pygame.

## Requisitos

- Python 3.8+
- pygame

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecutar

```bash
python tetris.py
```

## Controles

- `←` / `→` mover pieza
- `↑` rotar
- `↓` soft drop
- `Espacio` hard drop
- `P` pausa
- `Enter` reiniciar tras Game Over
- `Esc` salir

## Puntuación

- 1 línea: 100 × nivel
- 2 líneas: 300 × nivel
- 3 líneas: 500 × nivel
- 4 líneas (Tetris): 800 × nivel
- Soft drop: +1 por celda
- Hard drop: +2 por celda

El nivel sube cada 10 líneas y la velocidad de caída aumenta.
