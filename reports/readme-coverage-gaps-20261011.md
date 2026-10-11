# README 覆盖缺口报告（未执行项与占位符路径）

- 日期：2026-10-11
- 基准 commit：`ceca869`（`v0.0.3`）
- 范围：执行 README 文档集（`README.md` / `scripts/README.md` / `examples/README.md` / `configs/README.md`）时的**未执行项**与**不存在路径**的如实记录。
- 说明：**本报告不修改任何 README**；只登记"哪些没有逐字执行、为什么、代跑结果如何"。跳过范围仍为 Gemini CLI 整节。

## 0. 结论摘要

| 类别 | 条数 | 处理 |
|---|---|---|
| 有理由未执行（破坏性：会覆写被跟踪文件） | 1 | 记录，未执行 |
| 占位符路径（引用仓库中不存在的文件） | 6 条命令 / 5 个文件名 | 逐条标为"偏差"，用真实文件**等代执行**验证通过 |
| 其余 README 命令 | — | 已逐字执行（见 `rnamotif-mcp-command-coverage.md`） |

---

## 1. 未执行项：`head -10000 … > examples/data/ecoli_subset.fastn`

**来源**：`examples/README.md:157`（Troubleshooting → Issue 4: Slow performance）

```bash
# Create smaller test file
head -10000 examples/data/ecoli_genome.fastn > examples/data/ecoli_subset.fastn
python examples/use_case_1_trna_search.py examples/data/ecoli_subset.fastn -v
```

**为什么未逐字执行**：`>` 为截断重定向，会**重写一个 git 跟踪文件**：

```
100644 514fb06e35972a959680000bcce8edfdbce44744 0   examples/data/ecoli_subset.fastn
```

**实测（写入 /tmp，未动仓库）**：

| | 行数 | 字节 | md5 |
|---|---|---|---|
| `head -10000 examples/data/ecoli_genome.fastn`（新生成） | 10000 | 610425 | `d86ca28e3d1e6f5cad2ec222889a3f33` |
| 现有 `examples/data/ecoli_subset.fastn` | 10000 | 610425 | `d86ca28e3d1e6f5cad2ec222889a3f33` |

结论：**当前内容与结果字节相同**（该跟踪文件本就是这条命令生成的），因此此刻照抄执行不会产生 diff，只改 mtime。属于"形式破坏性、当前内容无害"。

- 未执行理由：命令的正确性依赖"`ecoli_genome.fastn` 仍是当初那份"；一旦上游数据变化，它会**静默改写**跟踪文件（R13/R5）。
- 下游命令（真正的验证目标）已单独执行：`python examples/use_case_1_trna_search.py examples/data/ecoli_subset.fastn -v` → rc=0。

**是否需要改 README**（结论）：**不改**。该片段作为"如何造子集"的示例本身有效；产物落在 `examples/data/`（跟踪目录）只是风格问题，非缺陷。

> **决定（用户 2026-10-11 明确）**：`examples/README.md:157` **保持原样，不做任何修改**；仅在报告中登记现状。（若将来确需收紧，可把产物改写到 `results/` 或用 `-o`，但不在本轮范围。）

---

## 2. 占位符路径：`configs/README.md`

`configs/README.md` 的命令引用下列文件名，**仓库中均不存在**（示意性占位符）：

| 文档字面量 | 出现行号 | 存在？ |
|---|---|---|
| `data.fastn` | :29 / :35 / :44 | ❌ MISSING |
| `small_test.fastn` | :219 | ❌ MISSING |
| `test.fastn` | :323 | ❌ MISSING |
| `my_config.json` | :306 / :323 | ❌ MISSING |
| `custom_config.json` | :219 | ❌ MISSING |

### 2.1 逐字执行（原样）——全部失败

| 命令 | 退出码 | 关键输出 |
|---|---|---|
| `python scripts/trna_search.py --input data.fastn` | 1 | `❌ Error: Input file not found: data.fastn` |
| `python scripts/trna_search.py --input data.fastn --config configs/trna_search_config.json` | 1 | `❌ Error: Input file not found: data.fastn` |
| `python scripts/ire_search.py --input data.fastn --config configs/ire_search_config.json --min-score 0.8` | 1 | `❌ Error: Input file not found: data.fastn` |
| `python scripts/trna_search.py --input small_test.fastn --config custom_config.json --verbose` | 1 | `FileNotFoundError: 'custom_config.json'` |
| `python scripts/trna_search.py --input test.fastn --config my_config.json --verbose` | 1 | `FileNotFoundError: 'my_config.json'` |
| `python -m json.tool configs/my_config.json` | 2 | `can't open 'configs/my_config.json'` |

> 退出码正确（非零），说明这是**文档引用了不存在的文件**，而非脚本缺陷。

### 2.2 等代执行（换成仓库中真实文件，走同一代码路径）——全部通过

| 文档原命令（占位符） | 等代命令（真实文件） | 退出码 | 结果 |
|---|---|---|---|
| `--input data.fastn` | `--input examples/data/ecoli_test.fastn` | 0 | ✅ Found **1730** tRNA motifs |
| `--config configs/ire_search_config.json --min-score 0.8` | 原样（该配置真实存在） | 0 | 📊 **2** scored matches (>0.8) |
| `--config configs/pseudoknot_search_config.json` | 原样 | 0 | ✅ 0 pk1 motifs（小数据） |
| `--config configs/hairpin_search_config.json` | 原样 | 0 | ✅ 0 bulge motifs（小数据） |
| `--config configs/format_results_config.json` | 原样 | 0 | ✅ rmfmt 视图格式化成功 |
| `python -m json.tool configs/my_config.json` | `python -m json.tool configs/<6 个真实配置>` | 0×6 | 全部为合法 JSON |

其他被引用的真实配置（`configs/default_config.json`、`trna_search_config.json` 等）均存在且被 `--config` 实际加载生效。

### 2.3 定性

- 属**文档示意性占位符**（等价于 man page 里的 `FILE`），非实现缺陷；因此按 R10 记为"偏差：起点路径不存在"，**不判为文档命令通过**。
- 本报告**不改** `configs/README.md`（按指示）。若后续希望它们可逐字跑通，可把占位名替换为仓库中真实路径。

---

## 3. 附：本次证据的采集命令

```bash
# 2.1 字面失败
mamba run -p ./env python scripts/trna_search.py --input data.fastn
mamba run -p ./env python -m json.tool configs/my_config.json
# 2.2 等代通过
mamba run -p ./env python scripts/trna_search.py --input examples/data/ecoli_test.fastn --config configs/trna_search_config.json
mamba run -p ./env python scripts/ire_search.py --input examples/data/ecoli_test.fastn --config configs/ire_search_config.json --min-score 0.8
# 1 未执行项的影响评估（不改仓库）
head -10000 examples/data/ecoli_genome.fastn > /tmp/probe_subset.fastn
md5sum /tmp/probe_subset.fastn examples/data/ecoli_subset.fastn
```
