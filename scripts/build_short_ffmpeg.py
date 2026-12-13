#!/usr/bin/env python3
"""
Assemble the 80-second Zelva-style Chinese AI history short:
《大饥荒百姓挨饿，知州却下令全城赛龙舟🤔》(1050 北宋范仲淹杭州荒政)
- 8 x 10.0s 24fps clips (7 MiniMax-H3 768P + 1 Bailian HappyWan 720P) -> 1080x1920 24fps
- Native clip audio (3 character lip-sync dialogues + rich diegetic SFX) with smart ducking
- Calm authoritative Chinese narrator (MiniMax speech-2.8-hd)
- Character-level ASR-aligned Zelva-style yellow black-outlined single-line Chinese subtitles (Y=73% safe zone)
- Classic white Songti serif era title card over S02 sky: 公元 1050 年 / 北 宋 · 杭 州
"""

import json
import os
import re
import subprocess
from pathlib import Path

BASE = Path(os.environ.get("SHORT_PROD_DIR", "./production"))
CLIPS_DIR = BASE / "clips"
NAR_DIR = BASE / "audio" / "nar_v2"
ASR_DIR = BASE / "audio" / "asr"
OUT_DIR = BASE / "final"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Narrator placement schedule: (id, global_start_s, atempo, display_chunks_override_optional)
# Carefully timed so ZERO collision with native character dialogues:
#   S01 dialogue: 5.88s - 9.75s (global 5.88s - 9.75s)
#   S03 dialogue: 2.98s - 7.55s (global 22.98s - 27.55s)
#   S05 dialogue: 0.86s - 4.60s (global 40.86s - 44.60s)
NARRATION_SCHEDULE = [
    ("S01",  0.18, 1.06),
    ("S02", 10.25, 1.00),
    ("S03a", 20.08, 1.08),
    ("S03b", 27.85, 1.06),
    ("S04", 30.20, 1.09),
    ("S05", 45.35, 1.00),
    ("S06", 50.25, 1.08),
    ("S07", 60.25, 1.03),
    ("S08", 70.40, 1.00),
]

# Native dialogue ASR mappings: (asr_file, clip_offset_s, corrected_text)
# Corrected text ensures exact historical spelling (e.g. 嬉游 not 西游)
DIALOGUE_SCHEDULE = [
    ("clips_S01.json",  0.0, "「百姓都要饿死了，他居然在西湖赛龙舟！」"),
    ("clips_S03.json", 20.0, "「荒年工钱最贱，此时大兴土木，最划算。」"),
    ("clips_S05.json", 40.0, "「不恤灾情，嬉游浪费，请陛下治罪！」"),
]

# Manual clean phrase splits (5-10 chars per single-line Zelva beat) matched against ASR character timestamps
NARRATION_PHRASES = {
    "S01": ["大饥荒百姓挨饿", "杭州知州却下令", "全城赛龙舟", "天天在西湖摆宴"],
    "S02": ["公元1050年", "两浙特大饥荒", "新知州不仅放开", "全城赛龙舟", "还找来寺庙住持", "劝他们砸钱大修殿宇", "他是不是疯了？"],
    "S03a": ["面对满脸疑惑的老方丈", "他只说了一句话"],
    "S03b": ["方丈听完", "瞬间懂了"],
    "S04": ["转眼间", "杭州各大寺庙破土动工", "官府也翻修粮仓", "每天雇上千灾民", "领钱吃饭", "消息传到京城", "御史连夜上书弹劾"],
    "S05": ["面对朝堂指责", "知州连夜提笔回信", "他叫范仲淹"],
    "S06": ["他在奏折里道破真相", "饥荒不是没钱", "而是富人不敢花钱", "办龙舟 修寺庙", "就是把富户库里的余财", "逼进穷人口袋"],
    "S07": ["卖吃的 做手艺的", "出苦力的", "每天靠此吃上饭的", "足足数万人", "这一年江南灾民", "四散逃荒", "唯独杭州安然无恙", "无一人流亡"],
    "S08": ["朝廷把他的办法", "写进国家法令", "比西方提出以工代赈", "早了八百多年", "救活一座城的", "从不是施舍", "而是让钱重新流动起来"],
}

DIALOGUE_PHRASES = {
    "clips_S01.json": ["「百姓都要饿死了」", "「他居然在西湖赛龙舟！」"],
    "clips_S03.json": ["「荒年工钱最贱」", "「此时大兴土木，最划算」"],
    "clips_S05.json": ["「不恤灾情，嬉游浪费」", "「请陛下治罪！」"],
}


def run(cmd):
    print(">>>", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        cs = 0
        s += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def map_phrases_to_asr(asr_path: Path, phrases: list[str], global_offset: float, atempo: float):
    """Map clean display phrases proportionally onto character-level ASR segments."""
    data = json.load(open(asr_path))
    segs = data.get("segments", [])
    if not segs:
        return []
    # Build flat list of (start, end) per spoken token/char from ASR
    # Note: ASR segments are 1 Chinese char (or short word) each
    char_spans = []
    for seg in segs:
        txt = re.sub(r"[，。！？、：；「」\s]", "", seg.get("text", ""))
        if not txt:
            continue
        st = float(seg["start"]) / atempo + global_offset
        en = float(seg["end"]) / atempo + global_offset
        n = len(txt)
        for i in range(n):
            c_st = st + (en - st) * (i / n)
            c_en = st + (en - st) * ((i + 1) / n)
            char_spans.append((c_st, c_en))

    total_asr_chars = len(char_spans)
    # Count spoken chars per display phrase (digits like 1050 read as 4 chars 一零五零)
    def spoken_len(p: str) -> int:
        clean = re.sub(r"[，。！？、：；「」\s]", "", p)
        return max(1, len(clean))

    lengths = [spoken_len(p) for p in phrases]
    total_phrase_chars = sum(lengths)

    events = []
    cum = 0
    for idx, (phrase, plen) in enumerate(zip(phrases, lengths)):
        i0 = int(round((cum / total_phrase_chars) * total_asr_chars))
        i1 = int(round(((cum + plen) / total_phrase_chars) * total_asr_chars)) - 1
        i0 = max(0, min(total_asr_chars - 1, i0))
        i1 = max(i0, min(total_asr_chars - 1, i1))
        st = char_spans[i0][0]
        en = char_spans[i1][1] + 0.08
        events.append((st, en, phrase))
        cum += plen

    # Prevent tiny overlaps between consecutive chunks
    for i in range(len(events) - 1):
        if events[i][1] > events[i + 1][0] - 0.02:
            events[i] = (events[i][0], max(events[i][0] + 0.15, events[i + 1][0] - 0.02), events[i][2])
    return events


def build_ass(sub_path: Path, include_ai_tag: bool = False):
    # 1080x1920 vertical canvas. Y=73% => MarginV = 518 px from bottom (safely above Douyin/WeChat bottom 24% UI!)
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ZelvaSub,Hiragino Sans GB,88,&H0026D4FF,&H0026D4FF,&H0008080A,&H90000000,-1,0,0,0,100,100,2,0,1,7.5,2.5,2,70,70,515,1
Style: ZelvaDlg,Hiragino Sans GB,88,&H0066EEFF,&H0066EEFF,&H0008080A,&H90000000,-1,0,0,0,100,100,2,0,1,7.5,2.5,2,70,70,515,1
Style: EraTop,Songti SC,80,&H00FFFFFF,&H00FFFFFF,&H00121828,&H90000000,-1,0,0,0,100,100,6,0,1,2.5,4,8,60,60,285,1
Style: EraMain,Songti SC,120,&H00FFFFFF,&H00FFFFFF,&H00121828,&H90000000,-1,0,0,0,100,100,14,0,1,3,5,8,60,60,382,1
Style: AiBadge,Hiragino Sans GB,28,&H66FFFFFF,&H66FFFFFF,&H66000000,&H00000000,0,0,0,0,100,100,1,0,1,1.5,0,7,44,44,58,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header.strip()]

    # Classic Zelva serif era title card over S02 peach sunset sky (10.3s - 13.7s)
    lines.append(f"Dialogue: 2,{fmt_ass_time(10.30)},{fmt_ass_time(13.70)},EraTop,,0,0,0,,{{\\fad(250,350)}}公元 1050 年")
    lines.append(f"Dialogue: 2,{fmt_ass_time(10.30)},{fmt_ass_time(13.70)},EraMain,,0,0,0,,{{\\fad(250,350)}}北宋 · 杭州")

    if include_ai_tag:
        lines.append(f"Dialogue: 3,{fmt_ass_time(0.0)},{fmt_ass_time(80.0)},AiBadge,,0,0,0,,AI 辅助生成动画")

    all_subs = []
    for nar_id, g_start, atempo in NARRATION_SCHEDULE:
        asr_file = ASR_DIR / f"audio_nar_v2_{nar_id}.json"
        evs = map_phrases_to_asr(asr_file, NARRATION_PHRASES[nar_id], g_start, atempo)
        for st, en, txt in evs:
            all_subs.append((st, en, "ZelvaSub", txt))

    for asr_name, clip_offset, _ in DIALOGUE_SCHEDULE:
        asr_file = ASR_DIR / asr_name
        evs = map_phrases_to_asr(asr_file, DIALOGUE_PHRASES[asr_name], clip_offset, 1.0)
        for st, en, txt in evs:
            all_subs.append((st, en, "ZelvaDlg", txt))

    all_subs.sort(key=lambda x: x[0])
    # Ensure zero overlap across merged timeline
    for i in range(len(all_subs) - 1):
        if all_subs[i][1] > all_subs[i + 1][0] - 0.03:
            st, _, sty, txt = all_subs[i]
            all_subs[i] = (st, max(st + 0.2, all_subs[i + 1][0] - 0.03), sty, txt)

    for st, en, sty, txt in all_subs:
        lines.append(f"Dialogue: 1,{fmt_ass_time(st)},{fmt_ass_time(en)},{sty},,0,0,0,,{{\\fad(60,60)}}{txt}")

    sub_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(all_subs)} subtitle events to {sub_path}")
    return all_subs


def main():
    # 1. Normalize all 8 clips to uniform 1080x1920 24fps exact 10.0s with 48kHz stereo audio
    norm_dir = OUT_DIR / "norm_clips"
    norm_dir.mkdir(exist_ok=True)
    concat_list = []
    for i in range(1, 9):
        src = CLIPS_DIR / f"S0{i}.mp4"
        dst = norm_dir / f"S0{i}_norm.mp4"
        run([
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-t", "10.0",
            "-vf", "scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,fps=24,setsar=1",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            str(dst)
        ])
        concat_list.append(f"file '{dst}'")

    concat_txt = OUT_DIR / "concat.txt"
    concat_txt.write_text("\n".join(concat_list) + "\n")

    raw_video = OUT_DIR / "concat_80s.mp4"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(raw_video)
    ])

    # 2. Build dynamic volume envelope for native clip audio:
    # Full 1.0 during character dialogues & key dramatic beats; gentle 0.34 ducking when narrator speaks
    # Dialogue & key SFX full-volume windows:
    #   S01: 5.15s - 9.95s (fist slam + censor shout)
    #   S03: 22.90s - 27.80s (table tap + Fan Zhongyan line)
    #   S05: 40.20s - 45.20s (scroll + court shout)
    #   S08: 78.70s - 80.00s (closing guqin resonance)
    # Narrator active windows (approximate ducking ranges):
    nar_windows = []
    for nar_id, g_start, atempo in NARRATION_SCHEDULE:
        dur = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
            str(NAR_DIR / f"{nar_id}.mp3")
        ]).decode().strip()) / atempo
        nar_windows.append((g_start - 0.08, g_start + dur + 0.08))

    # Build FFmpeg volume expression for native audio
    # Base = 0.95; when inside any narration window, duck to 0.30 (except S07 strings slightly warmer 0.36)
    conds = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in nar_windows)
    vol_expr = f"if(gt({conds},0),0.28,0.95)"

    # Build audio filter_complex mixing native ducked audio + all 9 timed narrator clips
    inputs = ["-i", str(raw_video)]
    f_parts = [f"[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume='{vol_expr}':eval=frame[bg]"]
    mix_labels = ["[bg]"]
    for idx, (nar_id, g_start, atempo) in enumerate(NARRATION_SCHEDULE, start=1):
        inputs.extend(["-i", str(NAR_DIR / f"{nar_id}.mp3")])
        delay_ms = int(round(g_start * 1000))
        atempo_f = f"atempo={atempo:.4f}," if abs(atempo - 1.0) > 0.001 else ""
        # Boost narrator slightly (+2.5dB) for crisp foreground presence
        f_parts.append(
            f"[{idx}:a]{atempo_f}aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"volume=1.35,adelay={delay_ms}|{delay_ms}[n{idx}]"
        )
        mix_labels.append(f"[n{idx}]")

    n_mix = len(mix_labels)
    f_parts.append(
        f"{''.join(mix_labels)}amix=inputs={n_mix}:duration=first:dropout_transition=0:normalize=0,"
        f"loudnorm=I=-14:TP=-1.0:LRA=9[aout]"
    )

    mixed_audio = OUT_DIR / "master_audio.m4a"
    run([
        "ffmpeg", "-y", "-v", "error",
        *inputs,
        "-filter_complex", ";".join(f_parts),
        "-map", "[aout]",
        "-t", "80.0",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
        str(mixed_audio)
    ])

    # 3. Generate ASS subtitles (both AI-labeled publish version & clean version)
    ass_labeled = OUT_DIR / "subtitles_labeled.ass"
    build_ass(ass_labeled, include_ai_tag=False)

    final_labeled = OUT_DIR / "fan_zhongyan_1050_final.mp4"
    # Escape path for ffmpeg ass filter
    ass_esc = str(ass_labeled).replace(":", "\\:")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_video),
        "-i", str(mixed_audio),
        "-vf", f"ass='{ass_esc}'",
        "-map", "0:v:0", "-map", "1:a:0",
        "-t", "80.0",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        str(final_labeled)
    ])
    print("DONE! Final video:", final_labeled)


if __name__ == "__main__":
    main()
