"""URL transport and result export behavior."""
import base64
import zlib

import pytest

import puzzlekit


@pytest.mark.parametrize('url', [
    'https://puzz.link/p?nurikabe/2/2/1i',
    'https://puzz.link/?p=nurikabe/2/2/1i',
    'https://pzplus.tck.mn/p.html?nurikabe/2/2/1i',
    'https://pzpr-trace.net/p?state=ignored&nurikabe/2/2/1i',
    'https://pzpr-trace.net/p?nurikabe/2/2/1i&state=ignored',
    'https://puzz.link/p?nurikabe/2/2/%31i',
    '?p=nurikabe/2/2/1i', '?nurikabe/2/2/1i', 'nurikabe/2/2/1i',
])
def test_url_forms(url):
    result = puzzlekit.solve(url)
    assert result.normalized_url == 'https://puzz.link/p?nurikabe/2/2/1i'
    assert result.status == 'unique'


def test_yajilin_display_flag_is_preserved():
    result = puzzlekit.solve('yajirin/b/3/3/c40e')
    assert '?yajilin/b/3/3/' in result.normalized_url
    assert result.status == 'unique'


def test_trace_url_carries_fileio_and_normalized_path():
    result = puzzlekit.solve('bag/5/5/j39k3g4k25j')
    state = result.to_state()
    compressed = base64.urlsafe_b64decode(state + '=' * (-len(state) % 4))
    assert zlib.decompress(compressed, -15).decode() == result.to_pzpr()
    assert result.to_trace_url() == f'https://pzpr-trace.net/p?state={state}&cave/5/5/j39k3g4k25j'


def test_minesweeper_impossible_clue_has_no_solution():
    result = puzzlekit.solve('mines/2/2/4i')
    assert result.status == 'no_solution'
    with pytest.raises(ValueError):
        result.to_state()


def test_geradeweg_full_loop_without_clues():
    result = puzzlekit.solve('geradeweg/f/2/2/j')
    assert result.status == 'unique'
    assert result.normalized_url.endswith('geradeweg/f/2/2/j')
    assert '\nf\n' in result.to_pzpr()
