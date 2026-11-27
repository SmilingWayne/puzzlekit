"""Connect a puzzle's registered identity to its shared adapter."""
from dataclasses import dataclass

from . import balloon, compass, aquarium, circlesquare, cluepartitions, dbchoco, diagonal, extended, isowatari, keywest, narrow, ncells, packed, paintarea, partition, roomnumbers, sashigane, shading, shugaku, slashpack, soulmates, statuepark, sukoro, tents, yajilin
from . import kouchoku, longest, pencils

_DIRECT_FAMILIES = {
    'longest': longest,
    'kouchoku': kouchoku,
    'pencils': pencils,
    'slashpack': slashpack,
    'soulmates': soulmates,
    'narrow': narrow,
    'isowatari': isowatari,
    'statuepark': statuepark,
    'keywest': keywest,
    'compass': compass,
    'tents': tents,
    'shugaku': shugaku,
    'balloon': balloon,
    'aquarium': aquarium,
    'circlesquare': circlesquare,
    'cluepartitions': cluepartitions,
    'dbchoco': dbchoco,
    'sashigane': sashigane,
    'sukoro': sukoro,
    'diagonal': diagonal,
    'ncells': ncells,
    'paintarea': paintarea,
    'roomnumbers': roomnumbers,
    'packed': packed,
    'partition': partition,
}


@dataclass(frozen=True)
class Adapter:
    name: str
    aliases: tuple[str, ...]
    family: str

    def parse(self, source):
        """Read question data for a legacy exporter, after the Rust solve."""
        if self.family == 'extended':
            puzzle = extended.decode_extended(source)
            if puzzle.puzzle_type == 'shikaku':
                shading.check_backend_clues(puzzle)
            url = extended.encode_extended(puzzle)
        elif self.family in _DIRECT_FAMILIES:
            module = _DIRECT_FAMILIES[self.family]
            puzzle = module.decode(source)
            url = module.encode(puzzle)
        else:
            puzzle = yajilin.decode(source)
            yajilin.check_backend_rules(puzzle)
            url = yajilin.encode(puzzle)
        return puzzle, url, url

    def fileio(self, puzzle, board, status):
        if self.family == 'pzprst':
            from .native import MARK_CLUES, answer_patches

            return puzzle.fileio_with_answers(answer_patches(puzzle, board),
                                              puzzle.puzzle_type in MARK_CLUES)
        module = {
            'extended': extended,
            'yajilin': yajilin, **_DIRECT_FAMILIES,
        }[self.family]
        return module.fileio(puzzle, module.answer(puzzle, board, status))
