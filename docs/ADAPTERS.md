# Adapter compatibility

These standard puzz.link puzzles support native pzpr FileIO and pzpr-trace
state export.

All pzpr inputs use the pinned pzprst board. 137 registered puzzle adapters also
use that board for FileIO export, covering all registered exporters. See the [architecture contract](V041_PZPRST_MIGRATION.md).
Python translates solver facts into player marks; Rust preserves the question.
All puzzle URLs and clues follow pzprst; cspuz determines the solve result without
PuzzleKit's former clue and empty-loop prechecks.

| Puzzle | Accepted path tokens | Answer marks |
| --- | --- | --- |
| Akari | `lightup`, `akari` | Bulbs and empty cells |
| Akichiwake | `akichi` | Cell shading |
| All or Nothing | `nothing` | Cell loop |
| Aqre | `aqre` | Cell shading |
| Aquapelago | `aquapelago` | Cell shading |
| Aquarium | `aquarium` | Cell shading |
| Araf | `araf` | Region boundaries |
| Archipelago | `archipelago` | Cell shading |
| Ayeheya | `ayeheya` | Cell shading |
| Balloon Box | `balloon` | Region boundaries and paths |
| Barns | `barns` | Cell loop |
| Bosanowa | `bosanowa` | Cell numbers |
| Bramble | `bramble` | Cell shading |
| Building Walk | `bdwalk` | Path |
| Canal View | `canal` | Cell shading |
| Castle Wall | `castle` | Cell loop |
| Cave | `cave`, `bag` | Cell shading |
| Chained Block | `chainedb` | Cell shading |
| Choco Banana | `cbanana` | Cell shading |
| Chocona | `chocona` | Cell shading |
| Circles and Squares | `circlesquare` | Cell shading |
| City Space | `cityspace` | Cell shading |
| Cocktail Lamp | `cocktail` | Cell shading |
| Coffee Milk | `coffeemilk` | Connecting lines |
| Compass | `compass` | Region boundaries |
| Context | `context` | Cell shading |
| Coral | `coral` | Cell shading |
| Country Road | `country` | Cell loop |
| Creek | `creek` | Cell shading |
| Cross the Streams | `cts` | Cell shading |
| Detour | `detour` | Cell loop |
| Disconnection | `disco` | Cell shading |
| Dominion | `dominion` | Cell shading |
| Doppelblock | `doppelblock` | Cell numbers and blocks |
| Double Back | `doubleback` | Cell loop |
| Double Choco | `dbchoco` | Region boundaries |
| Easy as ABC | `easyasabc` | Letters and empty marks |
| Energy Walk | `energywalk` | Cell loop |
| Fillmat | `fillmat` | Region boundaries |
| Fillomino | `fillomino` | Cell numbers and region boundaries |
| FiveCells | `fivecells` | Region boundaries |
| Fire Walk | `firewalk` | Cell loop and fire-cell arcs |
| Forest Walk | `forestwalk` | Cell loop |
| FourCells | `fourcells` | Region boundaries |
| Geradeweg | `geradeweg` | Cell loop |
| Guide Arrow | `guidearrow` | Cell shading |
| Hashiwokakero | `hashikake`, `hashi`, `bridges` | Single and double bridges |
| Hebi-Ichigo | `hebi` | Snake numbers and empty marks |
| Herugolf | `herugolf` | Ball paths |
| Heteromino | `heteromino` | Region boundaries |
| Heyawake | `heyawake` | Cell shading |
| Hitori | `hitori` | Cell shading |
| Hotaru Beam | `firefly` | Cell paths |
| Ice Walk | `icewalk` | Cell loop |
| Inverse LITSO | `invlitso` | Cell shading |
| Isowatari | `isowatari` | Cell shading |
| Japanese Sums | `japanesesums` | Cell numbers and blocks |
| Kakuro | `kakuro` | Cell numbers |
| Key West | `keywest` | Cell numbers and connecting lines |
| Koburin | `koburin` | Cell shading and cell loop |
| Kouchoku | `kouchoku` | Free line segments |
| Kropki | `kropki` | Cell numbers |
| Kuromasu | `kurodoko` | Cell shading |
| Kurotto | `kurotto` | Cell shading |
| Kurarin | `kurarin` | Cell shading and cell loop |
| La Paz | `lapaz` | Cell shading and region boundaries |
| Light and Shadow | `lightshadow` | Black and white shading |
| Litherslink | `lither` | Vertex lines |
| LITS | `lits` | Cell shading |
| Lohkous | `lohkous` | Region boundaries |
| Loop Special | `loopsp` | Cell loops |
| Masyu | `mashu`, `masyu`, `pearl` | Cell loop |
| Minesweeper | `mines` | Mines and empty cells |
| Mintonette | `mintonette` | Connecting lines |
| Moon or Sun | `moonsun` | Cell loop |
| Morning Walk | `morningwalk` | Cell loop |
| Nagenawa | `nagenawa` | Rectangular loops |
| Nanameguri | `nanameguri` | Cell loop |
| Nanro | `nanro` | Cell numbers and empty marks |
| Narrowfence | `narrow` | Region boundaries |
| NIKOJI | `nikoji` | Region boundaries |
| No Three | `nothree` | Cell shading |
| Number City | `numcity` | Cell numbers |
| Nonogram | `nonogram` | Cell shading |
| Norinori | `norinori` | Cell shading |
| Norinuri | `norinuri` | Cell shading |
| Nuri-Maze | `nurimaze` | Cell shading |
| Nurikabe | `nurikabe` | Cell shading |
| Nurikabe Loop | `nuriloop` | Cell loop |
| Nurimisaki | `nurimisaki` | Cell shading |
| Nuritwin | `nuritwin` | Cell shading |
| Paintarea | `paintarea` | Cell shading |
| Pencils | `pencils` | Pencil tips, boundaries and lines |
| Pentominous | `pentominous` | Region boundaries and piece letters |
| Putteria | `putteria` | Cell numbers and empty marks |
| Reflect Link | `reflect` | Cell loop |
| Regional Yajilin | `yajilin-regions`, `yajirin-regions` | Cell shading and cell loop |
| Ring-ring | `ringring` | Rectangular loops |
| Ripple Effect | `ripple` | Cell numbers |
| Roma | `roma` | Cell arrows |
| Sansa Road | `sansaroad` | Cell shading |
| Sashigane | `sashigane` | Region boundaries |
| School Trip | `shugaku` | Futons and cell shading |
| Sendai-Miyagi | `sendai` | Region boundaries |
| Shakashaka | `shakashaka` | Triangles and empty cells |
| Shikaku | `shikaku` | Region boundaries |
| Shimaguni | `shimaguni` | Cell shading |
| Simple Gako | `simplegako` | Cell numbers |
| Simple Loop | `simpleloop` | Cell loop |
| Skyscrapers | `skyscrapers` | Cell numbers |
| Slant | `gokigen` | Slashes |
| Slash Pack | `slashpack` | Diagonals and empty marks |
| Slitherlink | `slither`, `slitherlink` | Vertex loop |
| Smullyanic Dynasty | `smullyan` | Cell shading |
| Snake | `snake` | Cell shading |
| Soul Mates | `soulmates` | Cell numbers and empty marks |
| Square Jam | `squarejam` | Region boundaries |
| Star Battle | `starbattle` | Stars and empty marks |
| Statue Park | `statuepark` | Cell shading and piece bank |
| Stostone | `stostone` | Cell shading |
| Sudoku | `sudoku` | Cell numbers |
| Sukoro | `sukoro` | Cell numbers and empty marks |
| Tapa | `tapa` | Cell shading |
| Tasquare | `tasquare` | Cell shading |
| Tents | `tents` | Tents, empty marks and confirmed pairings |
| Tetro Chain-CTB | `tetroctb` | Cell shading |
| Tetro Chain-K | `tetrochaink` | Cell shading |
| Tetro Chain-Y | `tetrochain` | Cell shading |
| Tetrominous | `tetrominous` | Region boundaries and piece letters |
| The Longest | `longest` | Region boundaries |
| Tile City | `tilecity` | Cell shading |
| Tontonbeya | `tontonbeya` | Cell symbols |
| Water Walk | `waterwalk` | Cell loop |
| Yajilin | `yajilin`, `yajirin` | Cell shading and cell loop |
| Yajisan-Kazusan | `yajikazu` | Cell shading |
| Yajisan-Sokoban | `yajisoko` | Box movement lines |
| Yin-Yang | `yinyang` | Black and white circles |

## Full-loop state limitation

Slitherlink and Masyu `f` rule flags are retained in URLs and native FileIO.
The current custom pzprjs state importer rejects these variants; compressed
FileIO can be produced, but importing that state into pzpr-trace is not verified.
