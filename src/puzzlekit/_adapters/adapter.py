"""Connect a puzzle's registered identity to its shared adapter."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Adapter:
    name: str
    aliases: tuple[str, ...]

    def fileio(self, puzzle, board):
        from .native import answer_patches

        if puzzle.puzzle_type == 'kouchoku':
            return puzzle.fileio_with_segments([
                (i['x'] - 1, i['y'] - 1, i['item']['destX'] - 1, i['item']['destY'] - 1)
                for i in board['data'] if i['color'] == 'green'
            ])

        return puzzle.fileio_with_answers(answer_patches(puzzle, board))
