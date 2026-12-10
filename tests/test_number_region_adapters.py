"""Backend semantics are passed through without Python clue repair."""
import puzzlekit


def test_kakuro_zero_sum_is_not_rewritten_for_the_solver():
    assert puzzlekit.solve('kakuro/2/2/n0000').status == 'no_solution'
    assert puzzlekit.solve('kakuro/2/2/n----').status == 'multiple'
