# v0.4.1：Rust 题面所有权

## 职责边界

```text
pzpr URL → pzprst::Board → canonical URL → cspuz
                ↓                         ↓
         保留原始题面              Python 翻译确定的答案事实
                └───────────┬─────────────┘
                       克隆盘面并写玩家标记
                            ↓
                    pzprst FileIO → state / trace URL
```

- pzprst 负责题面解析、规范 URL 和 FileIO 序列化。全部 137 个注册答案导出器
  使用不可变的 Rust `PzprBoard`；Python 不再维护题面 codec、重建题面或手写 FileIO。
- cspuz 负责求解。新题型的解析和求解能力分别在 pzprst 与 cspuz 上游实现，
  PuzzleKit 更新依赖 pin，不在本地复制求解器。
- PuzzleKit 负责 URL 传输包装、调用编排、答案事实映射和结果输出。
  Python 将确定的 green 项转换为 `(group, bx, by, property, value)`，
  使用 pzpr 的 x、y 双倍坐标。Rust 在题面的克隆上应用这些标记。
- 依赖固定在 `rust/Cargo.toml` 与 `rust/Cargo.lock` 中，随 Python 扩展打包。
  公开 API 保持 URL → `PuzzleResult`。

## 输入与求解

所有 pzpr URL 都先交给 Rust，不按导出器注册情况或求解能力设输入白名单。
Python 仅提取传输层路径；不检查具体谜题是否需要正线索、是否可能空环，
也不为求解器修复线索。非 pzpr 的输入仍交给 cspuz 原入口处理。

首先向 cspuz 传 pzprst 的规范 URL。如果后端返回 `ValueError`，且原始 body
与规范 body 不同，再尝试一次保留规范题型 token 的原始 body。这个兼容分支
仍有实际用途：Numcity 的 `j00` 能被当前 cspuz 接受，而规范 `j` 会被拒绝。
求解失败最终传播 `ValueError`；后端 panic 转为 `RuntimeError`。

Kakuro 的 0 和未指定总和保持不同的输入语义；当前后端分别返回
`no_solution` 和 `multiple`。

## 答案导出

Python 的 `src/puzzlekit/_adapters/native.py` 按 cspuz 的渲染惯例映射答案，
只写玩家属性。依赖原题面的必然标记在 Rust 中处理，例如线索格的白格标记、
Yajilin 的不可通行边和多格骨牌形状。Kouchoku 使用线段导出。
每次导出都从原盘面克隆，不积累上一次导出的玩家标记。

答案映射与真实样例的覆盖范围见 [兼容性说明](ADAPTERS.md)。验收包括：

- fixture 的精确 FileIO 与求解状态；每个样例应覆盖不同的实际行为。
- 自定义 pzprjs 中原始 URL 与规范 URL 的题面一致性。
- 压缩 state 导入、FileIO 往返，以及唯一解的 pzprjs 规则检查。

Slitherlink/Masyu 的 `f` 标志保留在 URL 与 FileIO 中，但当前自定义 pzprjs
state importer 拒绝这些变体，不能宣称其 state 导入已通过。

## 打包

v0.4.1 移除 Intel Mac wheel，保留 Linux x86_64/ARM64、Windows x86_64、
Apple silicon macOS。每个平台提供一个 Python 3.10+ 的 abi3 wheel；其他平台
可从源码构建。发布流程见 [RELEASING.md](RELEASING.md)。
