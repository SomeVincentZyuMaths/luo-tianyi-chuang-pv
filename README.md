# 《窗》｜洛天依 · 粉丝二创 MV

**V7.7 双声部窗前总谱**　[![在哔哩哔哩播放](https://img.shields.io/badge/去_B站播放-FB7299?logo=bilibili&logoColor=white)](https://www.bilibili.com/video/BV166CozWEKP/)

[![B 站投稿页截图：星空窗景前，主唱与和声音轨沿谱面展开](docs/bilibili-v7.7.png)](https://www.bilibili.com/video/BV166CozWEKP/)

![Three.js](https://img.shields.io/badge/Three.js-20242B?logo=three.js&logoColor=white)
![OpenGL](https://img.shields.io/badge/OpenGL-476678?logo=opengl&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-963B2A?logo=pytorch&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-23546C?logo=numpy&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-326A38?logo=ffmpeg&logoColor=white)

**V7.6 制作技术栈**  
Three.js 搭建窗框、窗扇和黄铜仪器，Python 通过 ModernGL 调用 GLSL 着色器，逐帧画出玻璃反光、星空和谱面。音频部分用 PyTorch 上的 Demucs 分离声部，再用 NumPy 和 SciPy 从人声中估测主唱与和声的音高，叠到 MIDI 旋律谱旁。最后由 FFmpeg 将画面和原曲合成为 1080p60 成片。

> **主旋律 MIDI 扒谱：木又寸（B 站 UID 456255451）。**  
> **曲谱原始发布页：[MidiShow《【洛天依原创】窗【张卡斯】》](https://www.midishow.com/midi/262236.html)**  
> 木又寸于 2026 年 10 月 12 日发布此谱，在机器转录的底稿上做了人工修正。作者允许非商业使用，使用时请注明来源。窗前总谱中带歌词的 207 个主旋律谱音取自这份谱。[扒谱作者的 B 站主页](https://space.bilibili.com/456255451)

原曲《窗》由张卡斯作词、作曲、编曲、调校、混音并制作原版 PV，洛天依演唱。感谢张卡斯和扒谱作者分享作品。[B 站原作](https://www.bilibili.com/video/BV1r7et6PEgG/) · [网易云音乐](https://music.163.com/song?id=3459793489)

## B 站投稿简介

```text
唱到「都被照亮」时，可以留意窗前的两条线：青白色跟着洛天依的主唱，琥珀色跟着低处的和声。唱到「撞在」时，镜头就穿过碎玻璃，飞向窗外的星空。

原曲《窗》｜演唱（虚拟歌姬）：洛天依
P 主：张卡斯（作词、作曲、编曲、调校、混音、原版 PV）
原版 PV：https://www.bilibili.com/video/BV1r7et6PEgG/

主旋律 MIDI 扒谱：木又寸（B 站 UID 456255451），机器扒谱后人工修正。窗前总谱里的 207 个旋律音符来自这份谱，作者允许非商业使用，使用请注明来源。
扒谱出处：https://www.midishow.com/midi/262236.html
GitHub 工程（公开仓库）：https://github.com/SomeVincentZyuMaths/luo-tianyi-chuang-pv

本片为非商业粉丝二创，欢迎保留署名，用本片自制画面继续非商业二创。原曲、录音、角色、原版 PV、曲谱及素材的版权和相关权益归各自原作者及权利人所有。如有侵权，请 B 站私信联系我删除。
```

## 项目与成片

### B 站字幕

[简体中文 SRT](subtitles/chuang.zh-CN.srt) · [带声调拼音＋英文翻译 SRT](subtitles/chuang.pinyin-en.srt)。两轨共用 V7.7 的演唱时间轴，每句从首字起音显示至末字收声；第二轨上行是拼音，下行是本项目为这支 PV 翻译的英文。间奏与片尾留白。

恢复 `render-inputs` 后，在工程根目录运行 `uv run --no-project --python 3.13 src/export_subtitles.py` 即可重新生成。[字幕生成脚本](src/export_subtitles.py)

### V7.7 画面细读

可以一边[播放 B 站正片](https://www.bilibili.com/video/BV166CozWEKP/)，一边对照下面四张图。它们直接用 V7.7 的分析数据、字体和着色器单独渲染。图里省去了窗景，方便读出每层图形的含义。

#### 00:03.65 · 主唱与和声怎样一起读

看「漫天星光」的「星」：中间竖线是当前播放位置；字旁的细线来自木又寸的 MIDI 扒谱，青白色亮线跟着录音里估测的主唱音高。下栏的琥珀色线画出较低的和声，较细的珊瑚线表示候选叠唱。两栏背后的明暗纹理来自各自的音色分析。和声线是从分离录音估测的，仍可能混入主唱或伴奏。

![「漫天星光」的逐字 MIDI 音符、主唱音高与两层和声](docs/preview/vocal-score.png)

#### 00:50.80 · 歌词和频谱各自跟着什么走

「都被照亮」按每个字的演唱时间依次高亮。字下方的 96 根圆头柱读取同期整段混音，从左到右覆盖 25 Hz 至 20 kHz。持续的长音也能伴随柱形起伏，因为鼓、低音和其他伴奏同样贡献能量。

![「都被照亮」逐字高亮，下方展示同一刻的 96 个频带](docs/preview/lyric-spectrum.png)

#### 01:23.50 · 间奏里的鼓点与贝斯

三行小符号分别是底鼓的圆点、军鼓的菱形和镲的斜线。从左到右读，可以看到哪些击打同时落下，哪些落在拍与拍之间。最下方薄荷绿的线跟随贝斯音高，上方的色带表现钢琴、吉他和其余伴奏的频带能量。

![间奏的钢琴与吉他色带、三种打击乐符号和贝斯线](docs/preview/rhythm-section.png)

#### 95 BPM · 看摆针怎样数拍

从左往右是一个拍点、半拍后和下一个拍点。摆针在两个端点之间交替，抵达端点时针尖亮起。两端各算一拍，完整来回是两拍。

![同一节拍器在右端、中央和左端的三次独立绘制](docs/preview/metronome.png)

在 Windows 工程根目录用 `uv run --no-project src/v7.7/render_details.py` 可重新生成这四张 PNG。先按下文「下载与还原」恢复 `music` 和 `render-inputs`，并准备好 [工程所用字体](src/README.md)。[细节渲染脚本](src/v7.7/render_details.py) · [V7.7 完整成片下载](https://github.com/SomeVincentZyuMaths/luo-tianyi-chuang-pv/releases/tag/v7.7)

[V7.6 成片、三张投稿封面与素材备份（GitHub Release）](https://github.com/SomeVincentZyuMaths/luo-tianyi-chuang-pv/releases/tag/v7.6)。本仓库公开保存工程源码和版本备份。下文的 `output/`、`midi/` 等相对链接指向本地工程文件。Git 保存 Python、JavaScript、着色器、依赖清单和文档。

### 下载与还原

登录 GitHub CLI 后，在工程根目录运行以下命令。可在 `--work-dir` 前添加组名，单独取回 `music`、`video`、`lyric`、`midi`、`image` 或 `render-inputs`。已有同名文件会保留。

```powershell
uv run --no-project --python 3.13 src/release_assets.py --work-dir D:\temp\codex\chuang-restore
```

六组附件分别保存发行音频、B 站原版 PV、歌词（含本工程对齐版本）、木又寸的 MIDI、原始封面，以及渲染用字体、贴图和分析数据。GitHub 自动生成的 Source code 压缩包只含仓库源码。参考素材的署名和使用条件随原作保留，备份不构成对这些素材的再授权。

V7.6 的完整渲染入口是 `src/v7.6/build.py`，环境配置见 [src/README.md](src/README.md)。成片在位后，可用 `uv run --no-project --with pillow --python 3.13 src/publication_covers.py` 重新生成三张 1920×1080 投稿封面。

### V7.6 窗前总谱

可以从「都被照亮」听起。青白色细线标出谱上的音，旁边的亮线跟着洛天依的实际唱腔起伏。下方的琥珀线跟着和声，有些地方还能分辨出一层珊瑚色的叠唱。这些人声线从发行录音估测。右上角的黄铜摆针每拍到达一侧，配乐使用原曲混音。

V7.6 的 20 秒看样一开场就是原曲 00:47–00:54，可以听到「亮」的主唱和较低的和声分别收尾。正片保留了穿窗回到室内的五秒片尾。两角的完整出处使用半透明 Segoe UI Semilight。[完整 MV](output/V7.6/张卡斯、洛天依%20-%20窗（V7.6%20窗前总谱）.mp4) · [20 秒有声看样](output/V7.6/窗（V7.6%20窗前总谱）-%2020秒看样.mp4) · [V7.6 源码](src/v7.6/)

### 此前版本

V7.5 在「回到远方」的长音中推近敞开的窗扇。镜头穿入房间，掠过吉他和台灯，转身望向窗外的月亮与星野。五秒歌曲信息叠在同一个移动镜头上。谱面的逐字从右侧渐显，到左侧渐隐，左上角与左下角全程列出原版 PV 和 MIDI 扒谱的完整出处。[完整 MV](output/V7.5/张卡斯、洛天依%20-%20窗（V7.5%20窗前总谱）.mp4) · [20 秒看样，后十秒为连续片尾](output/V7.5/窗（V7.5%20窗前总谱）-%2020秒看样.mp4) · [V7.5 源码](src/v7.5/)

V7.4 的[完整 MV](output/V7.4/张卡斯、洛天依%20-%20窗（V7.4%20窗前总谱）.mp4)使用英文轨名。休止时，谱线、标注和轨道一起收起，演奏中的声部随之展开。「回到远方」的拖音结束后，另有五秒月下片尾，列出原曲、演唱、制作分工、扒谱署名和出处。[20 秒看样，含完整片尾](output/V7.4/窗（V7.4%20窗前总谱）-%2020秒看样.mp4) · [V7.4 源码](src/v7.4/)

V7.3 的[完整 MV](output/V7.3/张卡斯、洛天依%20-%20窗（V7.3%20窗前总谱）.mp4)与[20 秒有声看样](output/V7.3/窗（V7.3%20窗前总谱）-%2020秒看样.mp4)同在一个版本目录。谱上逐字、声部名和片中署名与中央歌词使用同一款得意黑，歌词下方的 96 根圆头柱覆盖 25 Hz 至 20 kHz。[V7.3 渲染与频谱分析源码](src/v7.3/)

此前的[完整 V7.2](output/V7.2/)可供对照。项目使用的[原始 MIDI](midi/【洛天依原创】窗【张卡斯】.mid)保留下载时的内容。和声、鼓、低音及其他伴奏来自发行录音的音频分析。六声部模型估出的钢琴、吉他和其余伴奏可在[分轨目录](output/V7.2/分轨/)单独试听。

[源码与重建方法](src/README.md) · [星空、月球地形与字体的素材署名](src/README.md#v65-一片月光)
