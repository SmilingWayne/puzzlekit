mod polyomino;

use cspuz_solver_backend::{decode_and_solve, list_puzzles_for_solve, Uniqueness};
use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;

/// Solve a supported URL and return the upstream board plus answer status.
#[pyfunction]
fn solve_url(py: Python<'_>, url: String) -> PyResult<(String, &'static str)> {
    let result = py
        .detach(|| std::panic::catch_unwind(|| decode_and_solve(url.as_bytes())))
        .map_err(|_| PyRuntimeError::new_err("cspuz failed while processing the puzzle"))?
        .map_err(PyValueError::new_err)?;
    let status = match result.uniqueness {
        Uniqueness::Unique => "unique",
        Uniqueness::NonUnique => "multiple",
        Uniqueness::NoAnswer => "no_solution",
        Uniqueness::NotApplicable => "unknown",
    };
    Ok((result.to_json(), status))
}

#[pyfunction]
fn supported_puzzles() -> Vec<(String, String)> {
    list_puzzles_for_solve()
}

/// Opaque question board. Python translates solver answers, never puzzle codecs.
#[pyclass(frozen)]
struct PzprBoard {
    board: pzprst::Board,
}

#[pymethods]
impl PzprBoard {
    #[staticmethod]
    fn from_url(url: &str) -> PyResult<Self> {
        // PuzzleKit also accepts the common ?p= wrapper. The pinned pzprst
        // parser expects the puzzle id immediately after the question mark.
        let url = url.replacen("?p=", "?", 1);
        let board = pzprst::Board::from_url(&url, &pzprst::Options::default())
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        Ok(Self { board })
    }

    #[getter]
    fn puzzle_type(&self) -> &'static str {
        self.board.pid()
    }

    fn to_url(&self) -> PyResult<String> {
        self.board
            .to_url()
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    fn fileio_with_segments(&self, segments: Vec<(i32, i32, i32, i32)>) -> PyResult<String> {
        let mut board = self.board.clone();
        board.segments = segments
            .into_iter()
            .map(|(x1, y1, x2, y2)| pzprst::Segment {
                start: (x1, y1),
                end: (x2, y2),
                origin: None,
            })
            .collect();
        board
            .to_fileio()
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Patches are (group, bx, by, answer_property, value), in pzpr coordinates.
    /// Apply to a clone so repeated exports cannot accumulate answer marks.
    fn fileio_with_answers(
        &self,
        patches: Vec<(String, i32, i32, String, i32)>,
    ) -> PyResult<String> {
        let mut board = self.board.clone();
        // These clues are necessarily unshaded but cspuz omits their dots.
        let mark_clues = matches!(
            board.pid(),
            "kurodoko"
                | "cave"
                | "nurimisaki"
                | "kurotto"
                | "mines"
                | "canal"
                | "dominion"
                | "norinuri"
                | "cityspace"
        );
        let color_clues = matches!(board.pid(), "isowatari" | "statuepark" | "circlesquare");
        if mark_clues || color_clues {
            for y in 0..board.rows() {
                for x in 0..board.cols() {
                    let cell = board
                        .obj_mut(pzprst::Group::Cell, 2 * x as i32 + 1, 2 * y as i32 + 1)
                        .unwrap();
                    if color_clues {
                        match cell.qnum {
                            1 => cell.qsub = 1,
                            2 => cell.qans = 1,
                            _ => {}
                        }
                    } else if cell.qnum != -1 {
                        cell.qsub = 1;
                    }
                }
            }
        }
        for (group, bx, by, field, value) in patches {
            if board.pid() == "yinyang"
                && group == "cell"
                && board
                    .obj(pzprst::Group::Cell, bx, by)
                    .is_some_and(|cell| cell.qnum != -1)
            {
                continue;
            }
            let group = match group.as_str() {
                "cell" => pzprst::Group::Cell,
                "border" => pzprst::Group::Border,
                "cross" => pzprst::Group::Cross,
                "excell" => pzprst::Group::ExCell,
                _ => return Err(PyValueError::new_err("invalid answer object group")),
            };
            let balloon_cross = if field == "balloon_cross" {
                let (dx, dy) = if bx % 2 == 0 { (1, 0) } else { (0, 1) };
                [(-dx, -dy), (dx, dy)].iter().all(|(x, y)| {
                    board
                        .obj(pzprst::Group::Cell, bx + x, by + y)
                        .is_some_and(|c| c.ques == 6)
                })
            } else {
                false
            };
            let obj = board
                .obj_mut(group, bx, by)
                .ok_or_else(|| PyValueError::new_err("answer coordinate outside board geometry"))?;
            match field.as_str() {
                "balloon_cross" => obj.qsub = if balloon_cross { 1 } else { 2 },
                "line" => obj.line = value,
                "qans" => obj.qans = value,
                "qsub" => obj.qsub = value,
                "anum" => obj.anum = value,
                _ => {
                    return Err(PyValueError::new_err(
                        "only answer properties may be patched",
                    ))
                }
            }
        }
        if matches!(board.pid(), "yajilin" | "yajilin-regions" | "koburin") {
            let clues_block = board.pid() != "yajilin-regions";
            let blocked = |b: &pzprst::Board, x: i32, y: i32| {
                let c = b.obj(pzprst::Group::Cell, x, y).unwrap();
                c.qans == 1 || (clues_block && c.qnum != -1)
            };
            for y in 0..board.rows() {
                for x in 0..board.cols() {
                    let bx = 2 * x as i32 + 1;
                    let by = 2 * y as i32 + 1;
                    for (dx, dy) in [(2, 0), (0, 2)] {
                        if board.obj(pzprst::Group::Cell, bx + dx, by + dy).is_some()
                            && (blocked(&board, bx, by) || blocked(&board, bx + dx, by + dy))
                        {
                            board
                                .obj_mut(pzprst::Group::Border, bx + dx / 2, by + dy / 2)
                                .unwrap()
                                .qsub = 2;
                        }
                    }
                }
            }
        }
        if matches!(board.pid(), "tetrominous" | "pentominous") {
            polyomino::fill(&mut board);
        }
        board
            .to_fileio()
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }
}

#[pymodule]
fn _cspuz(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(solve_url, m)?)?;
    m.add_function(wrap_pyfunction!(supported_puzzles, m)?)?;
    m.add_class::<PzprBoard>()?;
    Ok(())
}
