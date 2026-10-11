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

---

## 4. 全项目复查（2026-10-11）发现的文档不完整项（仅登记，不改 README）

第二轮复查（工具名/参数/路径/引用/密钥/回归/MCP E2E）结论：**实现与代码侧无缺陷**，仅发现下列**文档不完整**，首轮按「只登记」记录，用户在 2026-10-11 指示「修掉」，两条均已修复（见下表）。

| # | 位置 | 现象 | 影响 | 处理 |
|---|---|---|---|---|
| G1 | `scripts/README.md`（Command-line Options） | 未列出批处理参数 `--input-files` / `--output-dir` | `README.md:424-426`（Example 4）与代码（`scripts/*_search.py`）都已使用这两个参数，唯有该选项表缺记，**选项参考不完整** | ✅ **已修** `28cec3a`（补 batch-mode 小节） |
| G2 | `README.md`（Performance Notes → Memory Usage） | 写"Environment: ~1.2GB total" | 实测 `du -sh env` = **441M**（含后装的 flex/bison）；数字偏大 | ✅ **已修** `eaa65ff`（改为 ~450MB） |

补充说明：G1 是本次修复（BUG-E 批处理、BUG-M 文档）引入的**文档滞后**，非代码缺陷——代码行为正确（`--input-files a,b --output-dir DIR` 实测可用）。

### 复查其余项结论（全部通过）
- git 状态：`main` 干净；`origin/main` 未写入（`871b1df`）；13 个分支全部已并入 main。
- 跟踪卫生：142 个跟踪文件；`env/ repo/ results/ jobs/` 均未跟踪；无 `.pyc`；无未跟踪文件。
- `.gitignore`：`/data/`、`/jobs/` 已锚定；`tests/`、`examples/data/` 正常跟踪；`src/jobs/` 未被误吞。
- 引用完整性：`src.server` + 6 脚本 + 5 use_case + 3 lib 全部 import OK；代码内路径字面量 **0 处缺失**。
- 工具一致性：README 记录的 15 个工具 == server 实际 15 个。
- 凭据扫描：明文凭据 0、高熵密钥/私钥 0、commit 信息 0。
- 回归：**8/8 通过**。
- MCP E2E：`fastmcp inspect` 15 tools；sync `search_trna_motifs` success/422；submit→poll→result `completed`+artifacts。
- 退出码（R17）：坏输入 rc=1；聚合器全失败 rc=2。

---

## 5. README 逐项复查（2026-10-11 第三轮）

对 README 文档集**逐条重跑**（`README.md` 全部可执行项 + `scripts/README.md` + `examples/README.md` + `configs/README.md`）。

### 5.1 本轮新发现并修复的缺陷

**BUG-S（文档缺陷，高影响）**：两个"重建环境"配方缺少 flex/bison。
- 现象：按 README「Troubleshooting → Recreate environment」执行 `mamba create -p ./env python=3.10 -y` + `pip install …`，随后「Rebuild C tools」`cd repo/rnamotif && make clean && make` → **rc=2，binaries 0/4**，报 `flex: No such file or directory`。
- 根因：`mamba create -p ./env` 会**重置已存在的环境**（实测 `env/conda-meta` 中 flex/bison 记录消失、env mtime 更新），而该配方未重装 flex/bison —— 与 BUG-N（quick_setup 缺 flex）同类。
- 修复：`README.md` 两处配方各补 `mamba install -p ./env -c conda-forge flex bison -y`
  （:79-88 Manual Installation、:534-538 Troubleshooting）；commit `34a53f8`（tag `v0.0.7`）。
  `quick_setup.sh` 早已处理；`reports/*` 为历史记录，不改。
- 验证：修后完整配方逐步执行 → 全部 rc=0、**binaries 4/4**、rnamotif 实跑 rc=0、trna 搜索 422 命中。

### 5.2 观察项（未改，待定）

**O1（措辞存疑）**：`scripts/README.md` 写 "**Recommended**: Use `trna.general.descr` for better match rates"，`README.md:121` 注释 "for better matches"。
实测在 `examples/data/ecoli_test.fastn` 上：`trna.descr` → **1730** 命中、`trna.general.descr` → **422** 命中，即 general 的**命中数更少**（general 是 E. coli 精选描述符，可能更准但更少）。"better match rates" 若指数量则与实测相反。

> **决定（用户 2026-10-11 明确）**：**只记录，不改措辞**。`scripts/README.md` 与 `README.md:121` 的相关措辞**保持原样**；本项作为已知措辞存疑长期登记，不修改任何文档。

### 5.3 逐项结果（全部 rc=0，除注明）

- `README.md`：安装(quick_setup/manual/make)、脚本用法(trna×2/ire/rmfmt/rmprune/rm2ct)、MCP 安装(fastmcp install/claude mcp add/list)、Claude 交互、Examples 1-4、Troubleshooting(recreate/import/**make clean&&make**/claude mcp/server load/ls jobs)、Development(help×6/dev inspector×2/claude mcp add -dev/claude) —— **33 项 rc=0**；`gemini` 段按跳过范围未执行。
- `scripts/README.md`：:47/:50/:53/:56/:59/:65 + workflow(:110-136) + testing(:139-143) + :265 —— **全部 rc=0**。
- `examples/README.md`：:34/:45/:56 + Pipeline(:67-76) + Quick(:85-87) + :135/:165 —— **全部 rc=0**（genome tRNA=1730、IRE=10、ecoli_subset=140）；:157 `head -10000 >` 仍未执行（会覆写跟踪文件，见 §1）。
- `configs/README.md`：占位符用真实文件等代 —— 全部 rc=0（见 §2）。

### 5.4 回归
env 重建后全量回归 **8/8 通过**；`fastmcp inspect` 15 tools。

---

## 6. README 逐项复查（2026-10-11 第四轮，全文重跑）

应要求把 README 文档集**再逐项重跑一遍**（当前环境：`./env` 刚按修后的配方重建）。

### 6.1 本轮新发现

| # | 现象 | 定性 | 处理 |
|---|---|---|---|
| I1 | `fastmcp dev inspector src/server.py`（README:613/620）首次返回 **rc=1**，日志 `MCP Inspector PORT IS IN USE at http://127.0.0.1:6274` | **我方操作遗留**（上一轮 `timeout` 杀掉包装进程但 inspector 子进程残留占用 6274），**非项目缺陷** | 残留进程自行退出后重跑 → **rc=124（存活）✓**。已记录（R8） |

除 I1 外**无新缺陷**。

### 6.2 逐项结果（全部 rc=0 / 通过）

- **README.md**
  - Installation：`quick_setup.sh` rc=0（4/4 bins）；`mamba create` rc=0；`pip install` rc=0；**修后的 flex/bison 行 rc=0（2/2 generators）**；`make` rc=0（4/4）。
  - Local Usage：trna(`trna.descr`)=**1730**；trna(`trna.general.descr`)=**422**；ire=**10**；rmfmt/rmprune(245)/rm2ct —— 全 rc=0，产物齐（216785 / 53660 / 29214 / 458890 B）。
  - MCP 安装/Claude：`fastmcp install --with loguru` → **✔ Connected**；`claude mcp add/list/remove` → Connected；`claude -p` → **15 工具**；dev 注册 `rnamotif-dev` → Connected；收尾还原 `No MCP servers configured`。
  - Examples 1–4：422 / 10(3>0.5) / 5 文件 / 2 文件批处理 —— 全 rc=0。
  - Troubleshooting：import、**`make clean && make` rc=0（4/4）**、server load、`ls jobs/` —— 全 rc=0。
  - Development：`--help`×6、`trna --verbose`=1730、`fastmcp dev inspector`×2 → **rc=124 存活**。
  - `gemini` 段：跳过范围（未找到 gemini）。
- **scripts/README.md**：:47/:50/:53/:56/:59/:65 + workflow(:110-136) + testing(:139-143) + :265 —— **全 rc=0**。
- **examples/README.md**：:34/:45/:56 + Pipeline(:67-76) + Quick(:85-87) + :135/:165 —— **全 rc=0**（1730 / 10 / 140）；`:157 head -10000 >` 仍未执行（覆写跟踪文件，见 §1）。
- **configs/README.md**：占位符等代 —— 全 rc=0（见 §2）。

### 6.3 收尾验证
- 全量回归 **8/8**；`fastmcp inspect` 15 tools；MCP E2E sync=success/422、bad=error、job=completed+artifacts。
- 卫生：工作树干净、0 未跟踪、0 运行期目录被跟踪、binaries 4/4、`origin/main=871b1df` 未写入、凭据 0/0。

### 6.4 事故记录（R8）
- I1：本轮首跑 `fastmcp dev inspector` 因**上一轮遗留的 inspector 进程占用 6274** 端口而 rc=1；确认残留进程退出后重跑正常（rc=124）。仅影响本地一次检查，**未触及任何跟踪文件**。

---

## 7. 全项目 + README 逐项复查（2026-10-11 第五轮）

应「再检查一遍」执行；本轮**未发现任何新问题/缺陷**。新增了几个此前未覆盖的检查角度：

| 角度 | 结果 |
|---|---|
| 全部跟踪 `.py` 语法编译（`py_compile`） | **0 失败** |
| `TODO/FIXME/XXX/HACK` 扫描（排除历史 `reports/`） | **0** |
| 悬空提交（所有分支/标签可达性，25 个本地提交） | **0 悬空** |
| 被忽略目录内容（env 441M / repo 16M / results 2.6M / jobs 756K） | 均在 `.gitignore` 内 |
| 残留 rnamotif 进程 | **无** |
| 上游 clone `repo/rnamotif`（`697ee7f`） | **已跟踪文件改动 0**（只读成立；33 项均为 `??` 构建产物） |
| 本项目 origin | `871b1df` 未写入；HEAD 领先 origin 21 个提交（本地交付） |
| import / 路径字面量 / 工具名 | import 全 OK；路径缺失 **0**；工具 **15/15 一致** |
| 卫生 / 凭据 | 工作树干净、0 未跟踪、0 运行期目录被跟踪、凭据 **0/0/0** |

### README 逐项（本轮再次全量重跑）
- `README.md`：安装(quick_setup/make)、脚本用法、Examples 1-4、**`make clean && make`=4/4**、`--help`×6、dev inspector 存活 —— **全 rc=0**。
- `scripts/README.md`、`examples/README.md`、`configs/README.md` —— **全部 rc=0**。
- 未执行：`gemini` 段（跳过范围）；`examples/README.md:157 head -10000 >`（覆写跟踪文件，见 §1）。

### 收尾
回归 **8/8**；MCP E2E 15 tools / sync=success(422) / bad=error / job=completed+artifacts；工作树干净。
