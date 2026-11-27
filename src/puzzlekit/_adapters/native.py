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
             'tapa', 'coral', 'cts', 'yajikazu'):
    _ANSWERS[_pid] = ('cell', {'block': ('qans', 1), 'dot': ('qsub', 1)})
for _pid in ('hitori', 'kurodoko', 'nurimisaki', 'kurotto', 'cityspace',
             'creek', 'guidearrow', 'paintarea', 'tilecity', 'nurimaze'):
    _ANSWERS[_pid] = ('cell', {'fill': ('qans', 1), 'dot': ('qsub', 1)})
for _pid in ('simpleloop', 'ringring', 'nagenawa', 'country', 'doubleback',
             'moonsun', 'yajisoko', 'herugolf', 'bdwalk', 'castle',
             'geradeweg', 'nanameguri', 'coffeemilk', 'mintonette'):
    _ANSWERS[_pid] = ('border', {'line': ('line', 1), 'cross': ('qsub', 2)})
_ANSWERS['sendai'] = ('border', {'boldWall': ('qans', 1), 'cross': ('qsub', 2)})
_ANSWERS['cave'] = ('cell', {'block': ('qans', 1), 'dot': ('qsub', 1)})
_ANSWERS['mines'] = ('cell', {'filledCircle': ('qans', 1), 'dot': ('qsub', 1)})

_NUMBER_PUZZLES = frozenset({'bosanowa', 'hebi', 'numcity', 'sudoku', 'kropki',
                             'putteria', 'ripple', 'japanesesums', 'simplegako'})

# These clues are necessarily unshaded but cspuz does not emit a dot for them.
MARK_CLUES = frozenset({'kurodoko', 'cave', 'nurimisaki', 'kurotto', 'mines',
                        'canal', 'dominion', 'norinuri', 'cityspace'})


def answer_patches(puzzle, board):
    if puzzle.puzzle_type in _NUMBER_PUZZLES:
        patches = []
        for item in board['data']:
            if item['color'] != 'green':
                continue
            kind = item['item']
            if isinstance(kind, dict):
                if kind['kind'] == 'sudokuCandidateSet':
                    continue
                field, value = 'anum', int(kind['data'])
            else:
                field, value = {'dot': ('qsub', 1), 'block': ('qans', 1)}[kind]
            patches.append(('cell', item['x'], item['y'], field, value))
        return patches
    group, marks = _ANSWERS[puzzle.puzzle_type]
    return [(group, item['x'], item['y'], *marks[item['item']])
            for item in board['data'] if item['color'] == 'green']
