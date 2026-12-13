# 🎬 Zelva-Style AI History Shorts Kit（$6.3 / ¥45.6 国产全链路开源工具包）

> **English TL;DR**: Open-source Agent Skill, calibrated Ligne Claire prompts, FFmpeg auto-ducking + vertical subtitle pipeline, and a controlled 6-model benchmark (MiniMax-H3, Alibaba Wan / HappyWan, Jimeng Seedance 2.5) that rebuilds the viral 13.4M-view `@ZelvaStudio` AI history animation format in **80s 1080p for ~$6.30 (¥45.6)** — half the cost of popular $13 static-slideshow workflows, with continuous 10s camera motion and native lip-sync dialogue.

![Cover](benchmarks/00_cover_x_article.jpg)

---

## ✨ 仓库里有什么？（What's Inside）

| 目录 / 文件 | 说明 |
| :--- | :--- |
| [`skills/zelva-history-short/SKILL.md`](skills/zelva-history-short/SKILL.md) | **可直接安装的 Agent Skill**：放入 Claude Code / Cursor / Antigravity / Codex，输入一个历史人物或事件名，即可按标准 6 步端到端生成 80 秒法漫清线历史动画 |
| [`prompts/PROMPTS_AND_TOPICS_PACK.md`](prompts/PROMPTS_AND_TOPICS_PACK.md) | **已校准提示词 + 10 个冷门正史爆款选题库**：包含法漫清线（Ligne Claire / Moebius）万能生图词、10 秒两级微时间轴视频提示词，以及 10 个已核实权威史料出处的冷门爆款选题 |
| [`scripts/build_short_ffmpeg.py`](scripts/build_short_ffmpeg.py) | **本地 FFmpeg 一键合片脚本**：自动统一 1080×1920 24fps、动态闪避混音（旁白时环境音自动压低至 0.28，角色原声对白保持 0.95）、ASR 字级时间戳对齐黄字黑边字幕（安全区 `Y=73%`）与宋体时代标题卡 |
| [`benchmarks/`](benchmarks/) | **3 平台 × 6 款国产视频模型同镜头实测图集**：开场 6 秒三方对比图、单价柱状图、6 模型四帧同场实拍图、双币横评表与 ¥45.61 完整成本账单 |

---

## 📊 核心实测对比一览

### 1. 开场 6 秒三方对比（千万原版 vs $13 海外教程 vs $6.3 国产实测）
![3-Way Comparison](benchmarks/01_compare_3way.jpg)

### 2. 3 平台 × 6 款国产视频模型同镜头实测（双币口径）
![6-Model Cost Chart](benchmarks/06_6models_cost_chart.png)

![6-Model Benchmark Table](benchmarks/08_table_6models_benchmark.jpg)

### 3. 80 秒 1080P 完整成片真实账单（总计 ¥45.61 / ~$6.30）
![Cost Breakdown](benchmarks/11_table_cost_breakdown.jpg)

---

## 🚀 快速开始（Quick Start）

### 方式 1：安装为 AI Agent Skill（推荐）
将 `skills/zelva-history-short/` 复制到你的 Agent Skills 目录即可：

```bash
# Claude Code / 通用 Agent Skills 目录
mkdir -p ~/.agents/skills
cp -r skills/zelva-history-short ~/.agents/skills/

# 或者单独安装到 Claude Code
mkdir -p ~/.claude/skills
cp -r skills/zelva-history-short ~/.claude/skills/
```

安装完成后，直接对你的 AI Agent 说：
> “用 `zelva-history-short` Skill，帮我做一个 80 秒法漫清线历史短片，选题是 1910 年伍连德哈尔滨抗疫。”

### 方式 2：直接复制提示词与 FFmpeg 合片脚本
1. 打开 [`prompts/PROMPTS_AND_TOPICS_PACK.md`](prompts/PROMPTS_AND_TOPICS_PACK.md) 复制已校准的法漫清线生图词与 10 秒视频微时间轴模板；
2. 准备好 8 段 10 秒视频、分段旁白和 ASR 字级时间戳 JSON 后，运行合片脚本：
   ```bash
   SHORT_PROD_DIR=./production python3 scripts/build_short_ffmpeg.py
   ```

---

## 🛠️ 依赖工具链
- 生图定妆锚点：即梦 Seedream 5.5（或其他支持参考图锁定画风的 2K 文生图模型）
- 原生音画视频生成：MiniMax-H3（768P 24fps，¥0.50/s）+ 阿里云百炼 HappyWan（720P 24fps，¥0.60/s）
- 语音合成与字级对齐：MiniMax `speech-2.8-hd` + `asr-1.0`
- 本地合片与字幕渲染：`ffmpeg` / `ffprobe` + Python 3.10+

---

## 📄 License

MIT License — 自由使用、修改与二次创作。如果这个工具包帮到了你，欢迎点一个 **Star ⭐**！
