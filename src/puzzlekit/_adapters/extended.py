"""Legacy shared number4/loop helpers for adapters not yet migrated to pzprst."""
from puzzlekit._adapters.model import Puzzle
from puzzlekit._adapters.shading import puzzle_path

ALIASES = {'slither': 'slither', 'shikaku': 'shikaku'}
TYPES = frozenset(ALIASES.values())


def _header(source):
    parts = puzzle_path(source).split('/')
    if len(parts) == 5 and parts[-1] == '' and parts[-2].endswith('.'):
        parts.pop()
    if len(parts) != 4 or parts[0] not in ALIASES:
        raise ValueError('unsupported puzzle path or rule variant')
    pid = ALIASES[parts[0]]
    if not parts[1].isdigit() or not parts[2].isdigit():
        raise ValueError('invalid puzzle dimensions')
    w, h = int(parts[1]), int(parts[2])
    if w < 1 or h < 1:
        raise ValueError('puzzle dimensions must be positive')
    return pid, w, h, parts[3]


def decode_extended(source):
    pid, w, h, body = _header(source)
    if pid == 'shikaku':
        from puzzlekit._adapters.shading import decode_shading
        return decode_shading(source)
    cells = {}
    pos = 0
    for index, ch in enumerate(body):
        if ch == '.':
            value, advance = '?', 1
        elif ch in '01234':
            value, advance = int(ch), 1
        elif ch in '56789':
            value, advance = int(ch) - 5, 2
        elif ch in 'abcde':
            value, advance = ord(ch) - ord('a'), 3
        elif 'g' <= ch <= 'z':
            value, advance = None, ord(ch) - ord('g') + 1
        else:
            raise ValueError('invalid number4 clue data')
        if value is not None:
            if pos >= w * h:
                raise ValueError('puzzle data exceeds grid')
            cells[divmod(pos, w)] = value
        pos += advance
        if pos > w * h and index != len(body) - 1:
            raise ValueError('puzzle data exceeds grid')
    return Puzzle(puzzle_type=pid, rows=h, cols=w, cells=cells)


def clue_value(p, r, c):
    return p.cells.get((r, c))


def encode_extended(p):
    if p.puzzle_type == 'shikaku':
        from puzzlekit._adapters.shading import encode_shading
        return encode_shading(p)
    if p.puzzle_type != 'slither' or p.rows < 1 or p.cols < 1:
        raise ValueError('invalid puzzle')
    if any(not (0 <= r < p.rows and 0 <= c < p.cols) for r, c in p.cells):
        raise ValueError('clue outside grid')
    values = [clue_value(p, r, c) for r in range(p.rows) for c in range(p.cols)]
    out, skip = [], 0
    for v in values:
        if v is None:
            skip += 1
            if skip == 20:
                out.append('z')
                skip = 0
        else:
            if skip:
                out.append(chr(ord('g') + skip - 1))
                skip = 0
            out.append('.' if v == '?' else str(v))
    if skip:
        out.append(chr(ord('g') + skip - 1))
    body = ''.join(out)
    end = '/' if body.endswith('.') else ''
    return f'https://puzz.link/p?{p.puzzle_type}/{p.cols}/{p.rows}/{body}{end}'


def clues(p):
    if p.puzzle_type == 'shikaku':
        return [[p.cells.get((r, c))
                 for c in range(p.cols)] for r in range(p.rows)]
    return [[clue_value(p, r, c) for c in range(p.cols)] for r in range(p.rows)]


def answer(p, board, status):
    h, w = p.rows, p.cols
    # Retained for unmigrated callers (Lither and the internal-loop families).
    outer = p.puzzle_type == 'slither'
    vertical = [[None for _ in range(w + 1 if outer else w - 1)] for _ in range(h)]
    horizontal = [[None for _ in range(w)] for _ in range(h + 1 if outer else h - 1)]
    if status != 'no_solution':
        positive = {'slither': 'wall', 'mashu': 'line', 'shikaku': 'boldWall'}[p.puzzle_type]
        for item in board['data']:
            if item['color'] != 'green':
                continue
            kind, y, x = item['item'], item['y'], item['x']
            if kind not in (positive, 'cross'):
                raise RuntimeError('unexpected border answer item')
            if y % 2 == 1 and x % 2 == 0:
                r, c = y // 2, x // 2 if outer else x // 2 - 1
                target = vertical
            elif y % 2 == 0 and x % 2 == 1:
                r, c = y // 2 if outer else y // 2 - 1, x // 2
                target = horizontal
            else:
                raise RuntimeError('invalid border answer coordinate')
            if r < 0 or c < 0 or r >= len(target) or c >= len(target[r]):
                raise RuntimeError('border answer outside puzzle')
            target[r][c] = kind == positive
    return {'vertical': vertical, 'horizontal': horizontal}


def fileio(p, a):
    def row(values):
        return ' '.join(str(x) for x in values) + ' \n'
    h, w = p.rows, p.cols
    vals = clues(p)
    # Lither still reuses the Slitherlink layout; native adapters bypass this.
    header = f'pzprv3{".1" if p.puzzle_type == "slither" else ""}\n{p.puzzle_type}\n{h}\n{w}\n'
    if p.puzzle_type in ('slither', 'mashu') and p.rule_flag == 'f':
        header += 'f\n'
    clue_lines = [row(['.' if v is None else '-' if v == '?' else v for v in line])
                  for line in vals]
    if p.puzzle_type == 'slither':
        clue_lines.extend(row(['0'] * w) for _ in range(h))
    for rows in (a['vertical'], a['horizontal']):
        for line in rows:
            clue_lines.append(row(['1' if v is True else '-1' if v is False else '0' for v in line]))
    return header + ''.join(clue_lines)
