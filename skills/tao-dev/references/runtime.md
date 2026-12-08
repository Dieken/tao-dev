# 运行环境与项目安装

阅读或复制技能包，不需要 Python、文档解析库或出版工具。tao 只提供文档管理命令，不负责技能安装、更新或卸载。

完整技能包包括 `SKILL.md`、`references`、`assets` 和 `scripts`。辅助命令支持 Python 3.11–3.14；运行方法见 [工具入口](tools.md)。有些文档命令需要安装解析库，构建 HTML 还需要出版依赖。先获得明确授权再安装依赖，阅读或复制技能不会触发安装。

源码和发布包里的技能目录都叫 `skills/tao-dev`。把完整技能包复制到客户端在项目内查找技能的目录，不改个人配置或其他项目。也可以自行选技能管理工具；tao 运行时不依赖它们。

## 显式准备辅助工具

要用文档命令时，默认在目标项目根目录建专用环境 `tmp/venv-tao`，不用业务项目的 `.venv`。把 `tmp/venv-tao/` 加入项目忽略规则；删了这个目录，下次运行前要手动重建并安装依赖。以下是 POSIX shell 的例子，把 `SKILL` 改成实际的技能目录：

```sh
SKILL=.agents/skills/tao-dev
python3 -m venv tmp/venv-tao
PY=tmp/venv-tao/bin/python
"$PY" -m pip install --require-hashes -r "$SKILL/scripts/requirements.txt"
"$PY" "$SKILL/scripts/tao.py" --project . doctor --format json
```

HTML 构建另用同一解释器执行 `-m pip install --require-hashes -r "$SKILL/scripts/requirements-publication.txt"`。Windows 使用 `python -m venv tmp/venv-tao` 创建环境，随后通过 `tmp/venv-tao/Scripts/python.exe` 安装依赖和调用脚本。

命令只用你指定的 Python，不会自动创建、查找或切换环境，也不会把环境装到 `~/.local`、`~/Library/Application Support` 等个人目录。复制技能文件不会运行 pip。

## 项目发现目录

Claude Code 从 `.claude/skills/tao-dev/` 查找技能，Codex 和 Cursor 可共用 `.agents/skills/tao-dev/`，Kiro 使用 `.kiro/skills/tao-dev/`。不要给同一客户端放多份同名技能。目录按客户端约定填写，是否加载成功要看实际版本。

复制前，确认项目内的目标目录还不存在，且路径没有通过符号链接指到项目外。手动更新时，先保存本地改动，再完整替换旧副本，不要叠加覆盖，以免留下旧文件。来源和版本由项目 Git 或所选工具记录。移除时只删技能目录，不删项目文档和配置。手动复制不会保护本地改动，也不会在失败后自动恢复。第三方工具的行为以其说明和实测为准。
