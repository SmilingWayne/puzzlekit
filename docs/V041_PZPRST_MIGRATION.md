# v0.4.1：先打通统一 Rust 链路

## 架构与当前进度

```text
pzpr URL → pzprst::Board → canonical URL → cspuz → Python 答案解释 → FileIO/state
```

**输入链路不按题型迁移，也不按求解能力设门槛。** 所有 pzpr URL 都先交给 Rust
`PzprBoard.from_url`；Python 不再调用各适配器的 parser 来导入、修复或筛选题目。
注册表只选择答案导出器，不是输入白名单。非 pzpr 的上游输入仍走 cspuz 原入口。

- pzprst 正常导入后直接调用 cspuz，不检查它是否支持、是否需要正线索、是否可能空环。
- cspuz 能求解就返回实际结果；失败就传播 ValueError/RuntimeError，不靠逐题前置规则兜底。
- 首先传 pzprst 的规范 URL。如果 cspuz 拒绝该 URL，才尝试一次原始 body（保留 Rust
  规范题型 token）。这是实际错误后的通用兼容，不增加题型特判。例如 Numcity 的
  原始 `j00` 可被 cspuz 接受，而 pzprst 的规范 `j` 会被它拒绝。
- 不再把 Kakuro 的 0 和未指定总和当成同一个求解输入：后端当前分别返回 no_solution
  和 multiple。Python 不在求解前替它改题。

cspuz 固定在 `d6424dc3da9f8128682c9b02669e77cdedb13c72`；pzprst 固定在
`5e9b526875e11462d863968692eab22457e087a2`。两者读取盘面都在 Rust 内完成。
公开 API 仍是 URL → `PuzzleResult`；本轮不添加通用 encode/decode 或 FileIO 输入 API。

## 答案导出样板

Rust 保存完整、不可变的 `PzprBoard`。Python 只把 cspuz 已确定的 green 项翻译成
`(group, bx, by, property, value)`，使用 pzpr 的 **x、y** 双倍坐标。
Rust 在原盘面的克隆上写玩家标记，由 pzprst 序列化，题面不再重建。

| 题型 | pzpr pid | 答案映射 |
| --- | --- | --- |
| Slitherlink | slither | wall → line=1；cross → qsub=2 |
| Masyu | mashu | line → line=1；cross → qsub=2 |
| Hashi | hashikake | line/doubleLine → line=1/2；cross → qsub=2 |
| Akari | lightup | circle → qans=1；dot → qsub=1 |
| Nurikabe | nurikabe | block → qans=1；dot → qsub=1 |

目前共有 137 个题型入口使用 `family='pzprst'`，Python 不读题目 body，也不手写 FileIO。
除上表外，本轮迁移的题型按答案映射分组如下：

- 格子涂色：hitori、kurodoko、cave、nurimisaki、kurotto、mines、aquapelago、
  chainedb、cbanana、context、smullyan、tasquare、canal、dominion、norinuri、
  archipelago、cityspace、nonogram、tapa、coral、cts、yajikazu、creek、
  guidearrow、paintarea、tilecity、nurimaze。
- 房间涂色：heyawake、ayeheya、aqre、lits、norinori、chocona、shimaguni、
  stostone、akichi、invlitso、cocktail、nuritwin、bramble、tetroctb、disco。
- 格间线：simpleloop、ringring、nagenawa、country、doubleback、moonsun、
  yajisoko、herugolf、bdwalk、castle、geradeweg、nanameguri、coffeemilk、
  mintonette；sendai 使用边界标记。
- 数字答案：bosanowa、hebi、numcity、sudoku、kropki、putteria、ripple、
  japanesesums、simplegako、nanro；starbattle 使用星与空格标记。
- 区域边界：shikaku、araf、squarejam、fourcells、fivecells、heteromino、
  fillmat、nikoji、narrow、fillomino。
- 其他：nothing、detour、barns、loopsp、waterwalk、icewalk、morningwalk、
  energywalk、forestwalk、nothree。
- 本轮新增：dbchoco、sashigane、gokigen、shakashaka、slashpack、sukoro、
  soulmates、aquarium、nuriloop、tetrochain、sansaroad、kurarin、tetrochaink、
  yinyang、lapaz、snake。

部分格子涂色题中，线索格按规则必为白格，cspuz 不返回对应 dot。Rust 在原盘面的
克隆上读取线索并补充白格标记，再应用 cspuz 事实；未知的非线索格保持空白。
所有注册 exporter 已切换到 Rust `PzprBoard`，旧 Python 题面 parser 和手写 FileIO
已删除。Python 仅翻译 cspuz 确定的答案；Rust 处理题面相关的必然标记、
Kouchoku 线段和多格骨牌形状，再由 pzprst 输出 FileIO。

## 已知边界与打包

Slitherlink/Masyu 的 `f` 标志在 URL 与原生 FileIO 中保留，但当前自定义 pzprjs state
importer 拒绝这些变体。不能宣称它们的 pzpr-trace 状态导入已经通过。

移除 **Intel Mac** wheel，保留 Linux x86_64/ARM64、Windows x86_64、Apple silicon macOS。
平台从 5 个降至 4 个，wheel 安装测试从 15 个降至 12 个；源码包保留。
实际耗时收益看远程 CI，本轮没有触发发布。

## 历史集成验证

合入后的主工作区：重建当前 Rust 扩展，Node 24+ 与自定义 pzprjs 下全量 pytest
**389 passed、0 skipped**；Python 3.10 的 abi3 扩展通过五个原生 exporter 的求解/导出。
测试量减少主要来自删除旧的求解前拒绝断言，精确 FileIO 与真实题面状态验收保留。
临时 Skill 的结构校验、生成题型表检查、cargo fmt 和 git diff --check 均通过。
没有创建 commit、tag、发布，也没有运行远程 wheel CI。

## 全题型迁移验证

137 个注册 exporter 均使用 Rust 盘面；全量 pytest 在 Node 24 与自定义 pzprjs
下通过 408 项、无跳过，包括精确 FileIO 和状态导入样例。
