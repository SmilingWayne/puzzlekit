"""Standard room-shading puzzle adapters."""
from puzzlekit._adapters.model import Puzzle
from puzzlekit._adapters.codecs import BorderCodec
from puzzlekit._adapters.grid import border_to_region_grid
from puzzlekit._adapters.shading import decode_shading, encode_shading, puzzle_path

TYPES = frozenset({'heyawake', 'ayeheya', 'aqre', 'lits', 'norinori', 'chocona', 'shimaguni', 'stostone', 'akichi', 'invlitso', 'cocktail', 'nuritwin', 'bramble', 'tetroctb', 'disco'})
NUMBERED = frozenset({'heyawake', 'ayeheya', 'aqre', 'chocona', 'shimaguni', 'stostone', 'akichi', 'cocktail', 'nuritwin', 'bramble', 'tetroctb'})


def _parts(source):
    parts = puzzle_path(source).split('/')
    if len(parts) == 5 and parts[-1] == '' and parts[-2].endswith('.'):
        parts.pop()
    flag = len(parts) == 5 and parts[0] == 'akichi' and parts[1] == 'x'
    if flag:
        parts.pop(1)
    if len(parts) != 4 or parts[0] not in TYPES:
        raise ValueError('unsupported room puzzle path or variant')
    if not parts[1].isdigit() or not parts[2].isdigit():
        raise ValueError('invalid dimensions')
    w, h = int(parts[1]), int(parts[2])
    # cspuz room backends index horizontal[0], so single-row boards panic.
    if w < 2 or h < 2:
        raise ValueError('cspuz room puzzles require at least two rows and columns')
    return parts[0], w, h, parts[3], flag


def _anchors(grid):
    result = {}
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            rid = int(value)
            if rid not in result or (c, r) < (result[rid][1], result[rid][0]):
                result[rid] = (r, c)
    return result


def decode_regions(source):
    pid, w, h, body, flag = _parts(source)
    count = (h * (w - 1) + 4) // 5 + ((h - 1) * w + 4) // 5
    if len(body) < count or any(ch not in '0123456789abcdefghijklmnopqrstuv' for ch in body[:count]):
        raise ValueError('invalid room borders')
    border, consumed = BorderCodec().decode(body, h, w)
    grid, max_id = border_to_region_grid(border, h, w)
    anchors = _anchors(grid)
    clues = {}
    rest = body[consumed:]
    if pid in NUMBERED:
        tmp = decode_shading(f'nurikabe/{max_id + 1}/1/{rest}')
        for (_, i), cell in tmp.cells.items():
            clues[anchors[i]] = cell
    elif rest:
        raise ValueError('unexpected room puzzle data')
    return Puzzle(puzzle_type=pid, rows=h, cols=w, cells=clues, borders=border, rule_flag='x' if flag else '')


def room_data(p):
    if p.puzzle_type not in TYPES or p.rows < 2 or p.cols < 2:
        raise ValueError('invalid room puzzle')
    border = p.borders
    grid, max_id = border_to_region_grid(border, p.rows, p.cols)
    anchors = _anchors(grid)
    if p.puzzle_type not in NUMBERED and p.cells:
        raise ValueError('this puzzle has no room clues')
    if any(pos not in anchors.values() for pos in p.cells):
        raise ValueError('room clue must be at its first cell')
    values = []
    for i in range(max_id + 1):
        cell = p.cells.get(anchors[i])
        if cell is None:
            values.append(None)
        else:
            v = cell
            if v in ('?', ' '):
                v = '?'
            else:
                try: v = int(v)
                except (ValueError, TypeError) as exc: raise ValueError('invalid room clue') from exc
                if not 0 <= v <= 1126351:
                    raise ValueError('room clue is outside the pzpr URL range')
            values.append(v)
    return border, grid, values


def encode_regions(p):
    border, grid, values = room_data(p)
    body = BorderCodec().encode(border, p.rows, p.cols)
    if p.puzzle_type in NUMBERED:
        cells = {(0, i): v for i, v in enumerate(values) if v is not None}
        tmp = Puzzle(puzzle_type='nurikabe', rows=1, cols=len(values), cells=cells)
        body += encode_shading(tmp).split('?', 1)[1].split('/', 3)[3]
    end = '/' if body.endswith('.') else ''
    flag = 'x/' if p.puzzle_type == 'akichi' and p.rule_flag == 'x' else ''
    return f'https://puzz.link/p?{p.puzzle_type}/{flag}{p.cols}/{p.rows}/{body}{end}'


def answer(p, board, status):
    result = [[None] * p.cols for _ in range(p.rows)]
    if status == 'no_solution':
        return result
    for item in board['data']:
        if item['color'] != 'green':
            continue
        kind, y, x = item['item'], item['y'], item['x']
        if kind not in ('block', 'dot') or y % 2 != 1 or x % 2 != 1 or not (0 <= y // 2 < p.rows and 0 <= x // 2 < p.cols):
            raise RuntimeError('unexpected room shading answer')
        result[y // 2][x // 2] = 'black' if kind == 'block' else 'white'
    return result
