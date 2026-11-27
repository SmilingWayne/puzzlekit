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


@pytest.mark.parametrize('path', ['slither/2/2/j', 'mashu/3/3/000', 'hashi/2/2/0g1g',
                                  'nurikabe/2/2/0i'])
def test_backend_receives_inputs_without_extra_clue_restrictions(path):
    assert puzzlekit.solve(path).status in ('unique', 'multiple', 'no_solution', 'unknown')


@pytest.mark.parametrize('source', ['?p=slither/3/2/h17d',
                                    'https://puzz.link/?p=slither/3/2/h17d',
                                    'https://pzpr-trace.net/p?state=ignored&slither/3/2/h17d'])
def test_url_forms(source):
    assert puzzlekit.solve(source).normalized_url == 'https://puzz.link/p?slither/3/2/h17d'


@pytest.mark.parametrize('path', ['slither/f/3/3/gdk', 'mashu/f/4/4/0003i0'])
def test_full_loop_flag_in_fileio(path):
    result = puzzlekit.solve(path)
    assert '/f/' in result.normalized_url
    assert result.to_pzpr().splitlines()[4] == 'f'


@pytest.mark.parametrize('source', [
    'slitherlink/3/2/h12g3', 'pearl/3/3/313',
    'bridges/3/3/4g4i4g4', 'lightup/2/3/bhb', 'nurikabe/3/2/i2g2',
    'canal/2/2/1i', 'cityspace/6/5/i2p3u', 'heyawake/3/3/pgmg1g111',
    'tapa/4/4/hajo3h1', 'country/e/5/5/vvuebrvb1q1j', 'sendai/5/5/dj7ej83g14i2g',
    'geradeweg/f/4/4/p2g3i', 'coffeemilk/6/6/f.2a2c.d1a.2c11.a',
    'sudoku/4/4/p', 'hebi/4/4/c22f2.a12c', 'numcity/2/2/j00',
])
def test_native_pipeline_never_calls_python_codecs(source, monkeypatch):
    from puzzlekit._adapters import extended, regions, shading
    from puzzlekit._adapters.adapter import Adapter

    def forbidden(*args, **kwargs):
        raise AssertionError('migrated input reached a Python puzzle codec')

    monkeypatch.setattr(Adapter, 'parse', forbidden)
    for module, names in [(extended, ('decode_extended', 'encode_extended', 'fileio')),
                          (shading, ('decode_shading', 'encode_shading', 'fileio')),
                          (regions, ('decode_regions', 'encode_regions'))]:
        for name in names:
            monkeypatch.setattr(module, name, forbidden)
    result = puzzlekit.solve(source)
    assert isinstance(result._puzzle, PzprBoard)
    assert result.to_pzpr() == result.to_pzpr()


def test_import_and_solve_do_not_require_a_registered_exporter(monkeypatch):
    from puzzlekit.registry import BY_TOKEN

    monkeypatch.delitem(BY_TOKEN, 'nurikabe')
    result = puzzlekit.solve('nurikabe/2/2/1i')
    assert result.status == 'unique'
    assert isinstance(result._puzzle, PzprBoard)
