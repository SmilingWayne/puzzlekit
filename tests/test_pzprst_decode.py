"""Rust owns pzpr input independently of the answer exporters."""

import pytest

import puzzlekit
from puzzlekit._cspuz import PzprBoard


@pytest.mark.parametrize(('source', 'pid', 'path'), [
    ('slitherlink/3/2/h12g3', 'slither', 'slither/3/2/h17d'),
    ('masyu/3/3/313', 'mashu', 'mashu/3/3/313'),
    ('hashikake/3/3/4g4i4g4', 'hashikake', 'hashi/3/3/4g4i4g4'),
    ('lightup/2/3/bhb', 'lightup', 'akari/2/3/bhb'),
    ('nurikabe/3/2/i2g2', 'nurikabe', 'nurikabe/3/2/i2g2'),
])
def test_decode_and_solve(source, pid, path):
    board = PzprBoard.from_url(source)
    assert board.puzzle_type == pid
    assert board.to_url() == path
    result = puzzlekit.solve(source)
    assert result.normalized_url == 'https://puzz.link/p?' + path
    assert result.status == 'unique'
    assert result.to_pzpr().startswith('pzprv3')


@pytest.mark.parametrize('path', ['slither/f/3/3/gdk', 'mashu/f/4/4/0003i0'])
def test_full_loop_flag_in_fileio(path):
    result = puzzlekit.solve(path)
    assert '/f/' in result.normalized_url
    assert result.to_pzpr().splitlines()[4] == 'f'


def test_import_and_solve_do_not_require_a_registered_exporter(monkeypatch):
    from puzzlekit.registry import BY_TOKEN

    monkeypatch.delitem(BY_TOKEN, 'nurikabe')
    result = puzzlekit.solve('nurikabe/2/2/1i')
    assert result.status == 'unique'
    assert isinstance(result._puzzle, PzprBoard)
