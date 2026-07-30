# 📊 Minecraft 服务器玩家统计报告生成器

**独立读取服务器存档统计数据，一键生成可视化 HTML 报告。**

[演示网站](https://yuxincraft.mitufun.top/stats.html)

## 🎯 项目简介

这是一个轻量级的 Python 工具，能够**直接读取 Minecraft Java 版服务器存档中的 `stats/` 目录和 `usernamecache.json` 文件**，解析所有玩家的统计数据，并生成一个功能丰富的 HTML 报告页面。**无需安装任何额外插件、Mod 或第三方 API**，完全离线运行，仅依赖 Python 标准库。

无论你是服务器管理员，还是想分析自己存档的玩家行为，这个工具都能帮你快速了解：
- 每个玩家的物品使用、合成、挖掘、击杀、死亡等详细数据
- 全服范围内的任意统计项排行（如游戏时间、行走距离、击杀数等）
- 所有数据均已汉化和格式化，直观易懂



## ✨ 主要功能

- 🔍 **玩家快速搜索**：通过玩家名或 UUID 实时过滤下拉列表，无需手动翻找。
- 📋 **详情分类展示**：按 `used`、`dropped`、`crafted`、`mined`、`picked_up`、`broken`、`killed`、`killed_by`、`custom` 九大类展示，每个分类可**折叠/展开**，方便浏览。
- 🏆 **全服排行榜**：任选统计分类和具体项目（或“总和”），点击按钮即可生成所有玩家在该项上的降序排名，支持分页和搜索。
- 🌐 **键名自动汉化**：常见统计项（如 `play_time` → `游戏时间`）自动翻译，其他键名自动转换为可读格式（下划线转空格、首字母大写）。
- ⏱️ **智能数值格式化**：
  - 时间类（`play_time`、`total_world_time` 等）显示为 `X天X时X分X秒`
  - 距离类（`walk_one_cm` 等）显示为 `X千米` / `X米` / `X厘米`
  - 潜行时间（`sneak_time`）显示为 `X秒`
  - 其他数字自动添加千位分隔符
- 🕒 **更新时间戳**：报告标题旁自动显示生成时间，便于判断数据新旧。
- 🚀 **完全离线、无需网络**：所有数据来源于本地存档，HTML 页面内嵌全部数据，打开即用。



## 🚀 快速开始

### 前提条件
- Python 3.6 或更高版本（无需额外安装第三方库，仅使用标准库）

### 使用步骤

1. **准备数据**：确保你的 Minecraft 服务器存档目录下包含以下文件（通常是服务端根目录）：   

    服务器根目录/
   ├── stats/
   │ ├── <玩家UUID>.json
   │ └── ...（每个玩家一个 JSON 文件）
   └── usernamecache.json （用于将 UUID 映射为玩家名） 

   这些文件是 Minecraft 服务端自动生成的。

2. **下载脚本**：将本仓库中的 `report_maker.py` 放置到**服务器根目录**（即与 `stats/` 和 `usernamecache.json` 同一级）。

3. **运行生成**：在终端中执行：

   ```bash
   python report_maker.py
   ```

4. **查看报告**：运行完成后，会在当前目录生成 `stats.html`，用浏览器打开即可。

### 自定义配置
你可以在脚本开头修改以下变量，以适应不同的目录结构：
- `STATS_DIR = "stats"` — stats 文件夹名称
- `UUID_MAP_FILE = "usernamecache.json"` — 映射文件名
- `OUTPUT_HTML = "stats.html"` — 输出 HTML 文件名



## 📁 项目文件说明

| 文件               | 说明                                 |
| ------------------ | ------------------------------------ |
| `report_maker.py`  | **主程序**，读取数据并生成 HTML 报告 |
| `stats.html`       | 生成的报告文件                       |
| `README.md`        | 本文件                               |
| `LICENSE`          | MIT 许可证                           |
| `requirements.txt` | 环境要求                             |



## 🤝 贡献与反馈

如果你希望增加更多汉化映射、优化格式化规则，或发现任何问题，欢迎提交 Issue 或 Pull Request。 
项目代码结构清晰，主要逻辑集中在 `keyTranslations` 和 `formatValue` 函数中，易于修改。



## 📄 许可证

本项目采用 [MIT License](LICENSE)，允许自由使用、修改和分发。



## 🙏 致谢

- 表格交互由 [DataTables](https://datatables.net/) 提供支持
- 灵感来源于 Minecraft 服务器管理中对玩家数据分析的需求
