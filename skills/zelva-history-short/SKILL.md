---
name: zelva-history-short
description: 用 100% 国产 AI 模型（即梦 Seedream 5.5 + MiniMax-H3 / 阿里云百炼 HappyWan + MiniMax TTS/ASR + FFmpeg）全流程复刻 Zelva 爆款风格 80 秒法漫清线历史动画短片（24fps 竖屏，含原生中文口型对白、连续长运镜、动态闪避混音与抖音/视频号安全区黄字黑边字幕）。
---

# Zelva 风格法漫历史短片全自动制作 Skill（国产全链路版）

> 实测沉淀，开源共享。适配 Claude Code / Antigravity / Cursor / Codex 等主流 AI Agent。

## 一、核心原则（必须遵守）
1. **史料真实第一**：动笔前必须核对正史、权威百科或博物馆/学术文献，严禁把演义野史或张冠李戴的网传段子当史实；存在史学争议的细节必须加“相传/据记载”或删去。
2. **画风死锁“法漫清线”**：绝不使用 `thick outlines / painterly / chunky / big eyes`（否则会变成厚涂绘本）。全程锁定「欧洲清线漫画（Ligne Claire / Moebius）+ 纤细纯黑钢笔线 + 零笔触平涂 + 珊瑚粉肤色 + 钴蓝/深靛蓝硬影」。
3. **独立配角定妆防撞脸**：超过 1 位出场人物时，必须给每个主要配角单独生成正面定妆图，严禁只给主角一张脸。
4. **连续长镜头 + 原生角色口型对白**：放弃“3 秒静帧图生视频硬切”，改用 8~10 秒两级微时间轴长镜（含推拉、甩镜 whip pan），每片嵌入 2~3 处高潮角色原声中文口型对白。
5. **逐条听音防生僻字翻车**：TTS 合成后必须逐条核验（或转写回检），遇到古文生僻字（如“饿殍”）直接替换为自然口语表达。

---

## 二、标准 6 步工作流

### 第 1 步：选题与正史核查
检查故事是否同时满足 3 条爆款门槛：
- **真**：有可靠正史/档案出处；
- **冷**：大多数观众不知道这个反转细节；
- **惊**：存在一个“听起来不可能”的瞬间，能放在第 0 秒直接抓人。

### 第 2 步：写 80 秒五段式脚本（拆为 8 段 × 10 秒）
- `0–10s`（S01）：第 0 秒零废话入冲突 + 第 1 处角色原声口型对白（情绪引爆）。
- `10–20s`（S02）：预留上三分之一天空叠白字宋体时代标题卡，约 15~18 秒抛出核心悬念问句。
- `20–30s`（S03）：故事转折引擎 + 第 2 处角色原声金句对白。
- `30–50s`（S04–S05）：视觉大场面推进 + 冲突升级 + **第 1/2 处才揭晓主角姓名**。
- `50–70s`（S06–S07）：底层真相大反转 + 标志性垂直对称俯拍 / 冷暖对比全景。
- `70–80s`（S08）：一句与今天相通的强回响，说完戛然而止（零片尾导流废话）。
- 中文总字数控制在 **260~310 字旁白 + 3 句角色对白（约 50~65 字）**，确保每段旁白 ≤ 9.3 秒且与角色对白零重叠。

### 第 3 步：生成美术设定锚点图（即梦 `dreamina-canvas` / Seedream 5.5 2K 9:16）
至少生成 5~7 张锚点图（主角 + 1~2 位独立配角 + 3~4 张核心场景）。每张图末尾统一拼接以下**已校准英文画风基线**：

```text
2D indie adult animated history short in European Ligne Claire and Moebius graphic novel style. Thin crisp pure black ink linework with intricate fine pen hatching for facial wrinkles, beard, and fabric folds; flat cel-shaded colors with zero painterly brush texture and hard solid pure-black cast shadows under chins and noses. Strictly limited high-contrast signature palette: coral salmon-pink human skin, deep cobalt and indigo-blue shadows, warm peach-salmon sunset highlights, heavy solid black silhouette accents. Editorial semi-realistic proportions with small sharp expressive eyes, subtle shallow depth-of-field background blur. No text, no letters, no captions, no watermark.
```

> 生成后必须用读图工具逐张验图，确认无文字瑕疵、配角与主角脸型明显区隔。

### 第 4 步：生成 8 段 10 秒 24fps 视频（主力 MiniMax-H3 768P，备选阿里云百炼 HappyWan 720P）
- 每段视频使用**两级微时间轴结构化 Prompt**：
  1. `[OUTPUT SPECIFICATION]` 声明时长、9:16 竖屏、参考图顺序编号；
  2. `[OVERALL LOOK]` 锁定 24fps 2D 平涂清线、严控色板，明确写清哪几秒有角色中文口型对白、哪几秒严格无说话（`Strictly NO spoken dialogue, NO narration`）；
  3. `[CHARACTER AND SPATIAL CONTINUITY]` 把每个角色严格绑定到对应的 `reference image N`；
  4. `[TWO-LEVEL TIMELINE]` 拆出 `0:00–0:04.5` 与 `0:04.5–0:10.0` 两段，用高速甩镜（`fast horizontal motion-blur whip-pan`）或物体匹配剪辑（`match-cut`）衔接；
  5. `[NEGATIVE CONSTRAINTS]` 禁止 3D 渲染、厚涂、字幕、水印、分屏黑边。
- 推荐命令（MiniMax-H3，实测 ¥0.50/秒，768×1344 24fps）：
  ```bash
  mmx video generate --model MiniMax-H3 --duration 10 --resolution 768P --ratio 9:16 \
    --reference-image ref_char.png --reference-image ref_scene.png \
    --prompt "<结构化分镜提示词>" --download S01.mp4 --poll-interval 10 --timeout 1800 --non-interactive
  ```
- 备选/补位引擎（阿里云百炼直连 HappyWan，官方 ¥0.60/秒，720P 24fps 无水印，最长支持 45s）：
  ```bash
  bl video ref --model happywan --image ref_char.png --image ref_scene.png \
    --resolution 720P --ratio 9:16 --duration 10 --watermark false \
    --prompt "<提示词，用 Image 1 / Image 2 指代参考图>" --download S05.mp4
  ```

### 第 5 步：旁白合成与字级时间戳对齐
1. 使用冷静克制男声（如 MiniMax `speech-2.8-hd`，音色 `Chinese (Mandarin)_Reliable_Executive`，语速 `1.15~1.18`）分段合成旁白。
2. 对所有旁白与含对白的视频音轨运行 `mmx speech transcribe --timestamp-level word --response-format verbose_json`，双重作用：**① 检查生僻字有没有读错；② 拿到精确到 0.01 秒的字幕与避让时间戳**。

### 第 6 步：FFmpeg 一键合片与抖音/视频号安全区渲染
- 画面统一 `1080×1920, 24fps`（Lanczos 缩放）。
- **动态避让混音**：角色对白段保持原生音量 `0.95`；旁白开口时原生环境音压至 `0.28`，旁白增益 `1.35`，最终母带 `loudnorm=I=-14:TP=-1.0`。
- **中文字幕安全区规范**：
  - 位置：`Y = 73%`（1920 竖屏 `MarginV = 515`，安全避开抖音/视频号底部 24% 文案栏与右侧 14% 按钮栏）；
  - 样式：粗体黑体 `88px`，明黄色 `#FFD426` + 纯黑 `7.5px` 粗描边，严格单行 `5~10` 字；
  - 时代标题卡：在 S02 天空留白区叠加高对比白色宋体大字（如 `公元 1050 年 / 北宋 · 杭州`）。
- 最后抽 16 帧验收图 + 逐段试听音轨交接点，确认零穿帮、零叠音后交付。
