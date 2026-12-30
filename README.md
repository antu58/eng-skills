# eng-skills

给 AI 编程助手的三套工程技能。项目用一页 [AGENTS.md](skills/eng-evolve/templates/AGENTS.md) 写清从哪里开始、哪些操作需要批准、改完怎么验收。即使助手没安装这些技能，也能直接照做。安装后，助手可按任务选用下列技能，项目里无需写入技能名称。

| 什么时候用 | Skill | 做什么 |
| --- | --- | --- |
| 新项目起步、接手老项目、同类问题反复出现 | [eng-evolve](skills/eng-evolve/SKILL.md) | 搭好最小目录，把纠错变成可重复执行的检查。 |
| 需求有歧义、准备做优化 | [eng-shape](skills/eng-shape/SKILL.md) | 用具体例子确定范围和验收结果，先验证预期收益。 |
| 关键改动提测 | [eng-verify](skills/eng-verify/SKILL.md) | 让没参与实现的助手开新会话，独立设计用例，从用户入口实测。 |

## 安装

在 macOS 或 Linux 上运行，安装脚本只用系统自带的 shell 工具。

```sh
git clone https://github.com/antu58/eng-skills.git
cd eng-skills
./scripts/install.sh --target codex
```

把 `codex` 换成 `antigravity`、`pi`、`claude`、`agents` 或 `all`。脚本会创建指向本仓库的软链，请保留仓库目录。可重复安装，遇到其他来源的同名文件或链接会停止。卸载时只移除指向本仓库的链接。

```sh
./scripts/install.sh --target codex --uninstall
```

## 新项目，直接从需求开始

> 用 eng-evolve 在旁边的 orders 目录建一个订单工具。第一步先做筛选和导出。

助手可以直接建好骨架，等遇到具体分歧再问。比如筛出 80 笔订单、勾选 3 笔后，点击导出要得到 3 笔还是 80 笔？把选定的结果写进测试，跨功能通用的取舍才记到 `PREFERENCES.md`。

也可以在本仓库根目录手动运行，需要 Python 3 和 Make。

```sh
python3 skills/eng-evolve/scripts/init_project.py --dir ../orders
make -C ../orders check
```

第一次绿灯表示项目结构合格。把业务测试接入 `make check` 后，再用它验收功能。

## 老项目，保留原有测试和命令

> 用 eng-evolve 先读现有文档、测试入口和最近 25 次提交。列出缺项和冲突，等我确认再合并。

例如项目已有 `make test`。先记录原测试数量和结果，确认后运行上面的初始化命令，把 `../orders` 换成项目目录。脚本默认保留已有文件、补齐缺项，并确保 `.local/` 被忽略。手动合并现有 `AGENTS.md` 中缺少的规则，在 Makefile 中加上以下目标。已有 `check` 时将检查命令并入原目标。

```make
.PHONY: check
check: test
	python3 scripts/check/check_eng_structure.py --dir .
```

运行 `make check`，对比迁移前后的测试数量和失败项。

## 仓库目录

```text
skills/
  eng-shape/     需求定界
  eng-verify/    独立验收
  eng-evolve/    初始化脚本和 7 个模板
scripts/install.sh
tests/test_eng_pipeline.py
```

运行仓库自测用 `python3 -m unittest discover -s tests -v`。

[MIT License](LICENSE)
