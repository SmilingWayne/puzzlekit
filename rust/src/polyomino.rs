use pzprst::{Board, Group};
use std::collections::BTreeSet;

fn canonical(points: &[(i32, i32)]) -> Vec<(i32, i32)> {
    let mut variants = Vec::new();
    for swap in [false, true] {
        for sy in [-1, 1] {
            for sx in [-1, 1] {
                let mut v: Vec<_> = points
                    .iter()
                    .map(|&(y, x)| {
                        if swap {
                            (sy * x, sx * y)
                        } else {
                            (sy * y, sx * x)
                        }
                    })
                    .collect();
                let my = v.iter().map(|p| p.0).min().unwrap();
                let mx = v.iter().map(|p| p.1).min().unwrap();
                for p in &mut v {
                    p.0 -= my;
                    p.1 -= mx;
                }
                v.sort();
                variants.push(v);
            }
        }
    }
    variants.into_iter().min().unwrap()
}

pub fn fill(board: &mut Board) {
    let patterns: &[&str] = if board.pid() == "tetrominous" {
        &["1:1111", "2:010111", "2:1111", "2:011110", "2:011101"]
    } else {
        &[
            "3:001111010",
            "1:11111",
            "2:01010111",
            "2:01011110",
            "2:011111",
            "3:001111001",
            "2:110111",
            "3:001001111",
            "3:001011110",
            "3:010111010",
            "2:01011101",
            "3:001111100",
        ]
    };
    let shapes: Vec<_> = patterns
        .iter()
        .map(|s| {
            let (w, bits) = s.split_once(':').unwrap();
            let w: i32 = w.parse().unwrap();
            canonical(
                &bits
                    .bytes()
                    .enumerate()
                    .filter_map(|(i, b)| (b == b'1').then_some((i as i32 / w, i as i32 % w)))
                    .collect::<Vec<_>>(),
            )
        })
        .collect();
    let mut unseen = BTreeSet::new();
    for y in 0..board.rows() as i32 {
        for x in 0..board.cols() as i32 {
            if board.obj(Group::Cell, 2 * x + 1, 2 * y + 1).unwrap().ques != 7 {
                unseen.insert((y, x));
            }
        }
    }
    let size = if board.pid() == "tetrominous" { 4 } else { 5 };
    while let Some(&start) = unseen.iter().next() {
        unseen.remove(&start);
        let mut stack = vec![start];
        let mut group = vec![start];
        while let Some((y, x)) = stack.pop() {
            for (dy, dx) in [(-1, 0), (1, 0), (0, -1), (0, 1)] {
                let next = (y + dy, x + dx);
                if unseen.contains(&next) {
                    let edge = board
                        .obj(Group::Border, 2 * x + 1 + dx, 2 * y + 1 + dy)
                        .unwrap();
                    if edge.ques != 1 && edge.qsub == 1 {
                        unseen.remove(&next);
                        group.push(next);
                        stack.push(next);
                    }
                }
            }
        }
        if group.len() == size {
            if let Some(index) = shapes.iter().position(|s| *s == canonical(&group)) {
                for (y, x) in group {
                    let cell = board.obj_mut(Group::Cell, 2 * x + 1, 2 * y + 1).unwrap();
                    if cell.qnum == -1 {
                        cell.anum = index as i32;
                    }
                }
            }
        }
    }
}
