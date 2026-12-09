"""Translate confirmed cspuz facts; pzprst owns question data and FileIO."""

# (pzpr object group, cspuz item -> (pzpr answer property, value))
_ANSWERS = {
    'slither': ('border', {'wall': ('line', 1), 'cross': ('qsub', 2)}),
    'mashu': ('border', {'line': ('line', 1), 'cross': ('qsub', 2)}),
    'hashikake': ('border', {'line': ('line', 1), 'doubleLine': ('line', 2),
                            'cross': ('qsub', 2)}),
    'lightup': ('cell', {'circle': ('qans', 1), 'dot': ('qsub', 1)}),
    'nurikabe': ('cell', {'block': ('qans', 1), 'dot': ('qsub', 1)}),
}

# Cell shading uses the same pzpr player properties across these genres.
for _pid in ('heyawake', 'ayeheya', 'aqre', 'lits', 'norinori', 'chocona',
             'shimaguni', 'stostone', 'akichi', 'invlitso', 'cocktail',
             'nuritwin', 'bramble', 'tetroctb', 'disco', 'aquapelago',
             'chainedb', 'cbanana', 'context', 'smullyan', 'tasquare',
             'canal', 'dominion', 'norinuri', 'archipelago', 'nonogram',
             'tapa', 'coral', 'cts', 'yajikazu', 'nothree', 'tetrochain',
             'isowatari', 'statuepark', 'circlesquare'):
    _ANSWERS[_pid] = ('cell', {'block': ('qans', 1), 'dot': ('qsub', 1)})
for _pid in ('hitori', 'kurodoko', 'nurimisaki', 'kurotto', 'cityspace',
             'creek', 'guidearrow', 'paintarea', 'tilecity', 'nurimaze', 'sansaroad', 'tetrochaink'):
    _ANSWERS[_pid] = ('cell', {'fill': ('qans', 1), 'dot': ('qsub', 1)})
for _pid in ('simpleloop', 'ringring', 'nagenawa', 'country', 'doubleback',
             'moonsun', 'yajisoko', 'herugolf', 'bdwalk', 'castle',
             'geradeweg', 'nanameguri', 'coffeemilk', 'mintonette',
             'nothing', 'detour', 'barns', 'loopsp', 'waterwalk', 'icewalk',
             'morningwalk', 'energywalk', 'forestwalk', 'nuriloop', 'reflect'):
    _ANSWERS[_pid] = ('border', {'line': ('line', 1), 'cross': ('qsub', 2)})
for _pid in ('shikaku', 'araf', 'squarejam', 'fourcells', 'fivecells',
             'heteromino', 'fillmat', 'nikoji', 'narrow', 'dbchoco', 'sashigane',
             'compass', 'lohkous', 'pentominous', 'tetrominous'):
    _ANSWERS[_pid] = ('border', {'boldWall': ('qans', 1), 'cross': ('qsub', 1)})
for _pid in ('gokigen', 'slashpack'):
    _ANSWERS[_pid] = ('cell', {'backslash': ('qans', 31), 'slash': ('qans', 32), 'dot': ('qsub', 1)})
_ANSWERS['shakashaka'] = ('cell', {'aboloUpperLeft': ('qans', 5), 'aboloUpperRight': ('qans', 4),
                                  'aboloLowerLeft': ('qans', 2), 'aboloLowerRight': ('qans', 3),
                                  'dot': ('qsub', 1)})
_ANSWERS['yinyang'] = ('cell', {'circle': ('anum', 1), 'filledCircle': ('anum', 2)})
_ANSWERS['lither'] = ('border', {'wall': ('line', 1), 'cross': ('qsub', 2)})
_ANSWERS['lightshadow'] = ('cell', {'block': ('qans', 1), 'dot': ('qans', 2)})
_ANSWERS['tontonbeya'] = ('cell', {'circle': ('anum', 1), 'triangle': ('anum', 2), 'square': ('anum', 3)})
_ANSWERS['roma'] = ('cell', {'arrowUp': ('anum', 1), 'arrowDown': ('anum', 2),
                            'arrowLeft': ('anum', 3), 'arrowRight': ('anum', 4)})
_ANSWERS['longest'] = ('border', {'wall': ('qans', 1), 'cross': ('qsub', 1)})
_ANSWERS['sendai'] = ('border', {'boldWall': ('qans', 1), 'cross': ('qsub', 2)})
_ANSWERS['starbattle'] = ('cell', {'filledCircle': ('qans', 1), 'dot': ('qsub', 1)})
_ANSWERS['cave'] = ('cell', {'block': ('qans', 1), 'dot': ('qsub', 1)})
_ANSWERS['mines'] = ('cell', {'filledCircle': ('qans', 1), 'dot': ('qsub', 1)})
_ANSWERS['firefly'] = ('border', {'boldWall': ('line', 1), 'cross': ('qsub', 2)})
_ANSWERS['balloon'] = ('border', {'boldWall': ('qans', 1), 'line': ('line', 1), 'cross': ('balloon_cross', 1)})
_ANSWERS['snake'] = ('cell', {'block': ('qans', 1), 'dot': ('qsub', 1)})
_ANSWERS['aquarium'] = ('cell', {'fill': ('qans', 1), 'dot': ('qsub', 1)})

# Some cspuz boards include exterior clues, or place vertices at cell centers.
_COORDINATE_OFFSETS = {'firefly': 1, 'snake': -2, 'aquarium': -2}

_NUMBER_PUZZLES = frozenset({'bosanowa', 'hebi', 'numcity', 'sudoku', 'kropki',
                             'putteria', 'ripple', 'japanesesums', 'simplegako', 'sukoro', 'soulmates', 'nanro'})


def answer_patches(puzzle, board):
    pid = puzzle.puzzle_type
    answers = [item for item in board['data'] if item['color'] == 'green']
    if pid in ('kakuro', 'skyscrapers', 'doppelblock', 'easyasabc'):
        patches = []
        for i in answers:
            kind = i['item']
            if isinstance(kind, dict):
                value = ord(kind['data']) - ord('A') + 1 if pid == 'easyasabc' else int(kind['data'])
                mark = ('anum', value)
            else:
                mark = {'block': ('qans', 1), 'dot': ('qsub', 2), 'circle': ('qsub', 1)}[kind]
            patches.append(('cell', i['x'] - 2, i['y'] - 2, *mark))
        return patches
    if pid in ('keywest', 'tents'):
        patches = []
        for i in answers:
            kind = i['item']
            if pid == 'keywest':
                mark = ('cell', 'anum', int(kind['data'])) if isinstance(kind, dict) else {'line': ('border', 'line', 1), 'cross': ('border', 'qsub', 2)}[kind]
                x, y = i['x'], i['y']
            else:
                if kind == 'cross':
                    continue
                mark = {'line': ('border', 'qsub', 1), 'triangle': ('cell', 'anum', 2), 'dot': ('cell', 'qsub', 1)}[kind]
                x, y = i['x'] - 2, i['y'] - 2
            patches.append((mark[0], x, y, *mark[1:]))
        return patches
    if pid == 'firewalk':
        marks = {'line': ('border', 'line', 1), 'cross': ('border', 'qsub', 2),
                 'firewalkCellUl': ('cell', 'qans', 1), 'firewalkCellDr': ('cell', 'qans', 1),
                 'firewalkCellUlDr': ('cell', 'qans', 1), 'firewalkCellUr': ('cell', 'qans', 2),
                 'firewalkCellDl': ('cell', 'qans', 2), 'firewalkCellUrDl': ('cell', 'qans', 2)}
        return [(marks[i['item']][0], i['x'], i['y'], *marks[i['item']][1:])
                for i in answers]
    if pid == 'pencils':
        directions = {'pencilDown': (1, 0, 1), 'pencilUp': (2, 0, -1),
                      'pencilRight': (3, 1, 0), 'pencilLeft': (4, -1, 0)}
        patches = []
        for i in answers:
            kind = i['item']
            x, y = i['x'], i['y']
            if kind in directions:
                value, dx, dy = directions[kind]
                patches.extend([('cell', x, y, 'qans', value), ('border', x + dx, y + dy, 'qans', 1)])
            else:
                field, value = {'boldWall': ('qans', 1), 'line': ('line', 1), 'cross': ('qsub', 2)}[kind]
                patches.append(('border', x, y, field, value))
        return patches
    if pid == 'shugaku':
        cells, pillows, pairs = {}, set(), []
        for i in answers:
            x, y, kind = i['x'], i['y'], i['item']
            if x % 2 and y % 2:
                if kind == 'block':
                    cells[(x, y)] = 1
                elif kind == 'square':
                    pillows.add((x, y))
                    cells[(x, y)] = 41
            elif kind == 'cross':
                if x % 2 == 0:
                    pairs.append(((x - 1, y), (x + 1, y), 45, 44, 50, 49))
                else:
                    pairs.append(((x, y - 1), (x, y + 1), 43, 42, 48, 47))
        for a, b, pillow_a, pillow_b, other_a, other_b in pairs:
            if a in pillows:
                cells[a], cells[b] = pillow_a, other_b
            elif b in pillows:
                cells[a], cells[b] = other_a, pillow_b
        return [('cell', x, y, 'qans', value) for (x, y), value in cells.items()]
    if pid in ('yajilin', 'yajilin-regions', 'koburin'):
        marks = {'block': ('cell', 'qans', 1), 'dot': ('cell', 'qsub', 1),
                 'line': ('border', 'line', 1), 'cross': ('border', 'qsub', 2)}
        return [(marks[i['item']][0], i['x'], i['y'], *marks[i['item']][1:])
                for i in answers]
    if pid == 'lapaz':
        marks = {'block': ('cell', 'qans', 1), 'dot': ('cell', 'qsub', 1),
                 'boldWall': ('border', 'qans', 1), 'cross': ('border', 'qsub', 1)}
        return [(marks[i['item']][0], i['x'], i['y'], *marks[i['item']][1:])
                for i in answers]
    if pid == 'kurarin':
        marks = {'fill': ('cell', 'qans', 1), 'dot': ('cell', 'qsub', 1),
                 'line': ('border', 'line', 1), 'cross': ('border', 'qsub', 2)}
        return [(marks[i['item']][0], i['x'], i['y'], *marks[i['item']][1:])
                for i in answers]
    if pid == 'fillomino':
        patches = []
        for item in answers:
            kind = item['item']
            if isinstance(kind, dict):
                patch = ('cell', 'anum', int(kind['data']))
            else:
                patch = ('border', *{'boldWall': ('qans', 1), 'cross': ('qsub', 1)}[kind])
            patches.append((patch[0], item['x'], item['y'], *patch[1:]))
        return patches
    if pid in _NUMBER_PUZZLES:
        patches = []
        for item in answers:
            kind = item['item']
            if isinstance(kind, dict):
                if kind['kind'] == 'sudokuCandidateSet':
                    continue
                field, value = 'anum', int(kind['data'])
            else:
                field, value = {'dot': ('qsub', 2 if pid in ('nanro', 'sukoro', 'soulmates') else 1),
                                'block': ('qans', 1)}[kind]
            patches.append(('cell', item['x'], item['y'], field, value))
        return patches
    group, marks = _ANSWERS[pid]
    offset = _COORDINATE_OFFSETS.get(pid, 0)
    return [(group, item['x'] + offset, item['y'] + offset, *marks[item['item']])
            for item in answers]
