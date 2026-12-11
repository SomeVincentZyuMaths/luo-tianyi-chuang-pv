# 《窗》V3

左边是固定位置的霞鹜文楷逐字歌词，右边是一扇独立的双扇窗。窗光、墨紫窗棂和窗台上的蓝色护目镜取自 B 站封面的配色和物件。窗框、五金、玻璃、帘边、护目镜、弯月和远山都由本版代码绘制。唯一载入的媒体文件是项目里的网易云音频。

## 重渲染

在项目根目录的 PowerShell 中运行下列命令。默认输出为 `output/V3/张卡斯、洛天依 - 窗（V3 二创MV）.mp4`。构建器会先完成转码、音画校验，再发布正片。

```powershell
uv run --no-project --python 3.13 .\src\v3\build.py
```

单独复核已导出的正片可运行以下命令。

```powershell
uv run --no-project --python 3.13 .\src\v3\build.py --verify
```

改画面时，可以指定原曲中的秒数和 PNG 输出路径，快速查看一帧。

```powershell
uv run --no-project --python 3.13 .\src\v3\build.py --frame 95.1 --output "D:\temp\codex\20261210张卡斯窗\开窗.png"
```

## 画面与节奏

| 内容 | 源码与素材 |
| --- | --- |
| 立体窗、可动窗扇、窗台和蓝色护目镜 | `model.py` 生成三角网格，`model.vert` 计算窗扇铰链、姿态与透视。 |
| 窗上反光、撞击波纹、月亮和三层纸感远山 | `paint.frag`。 |
| 墨紫纸纹、窗外弧线和星芒 | `paper.frag`。 |
| 窗框的震动和回弹 | `score.py` 从鼓声强度提取起音。鼓声轻的段落补入原曲的拨弦等起音。带衰减的弹簧响应驱动 `render.py` 里的位移和旋转。 |
| 歌词、片名、署名、播放进度 | `lettering.py` 全部使用霞鹜文楷等宽 Medium。每个字的金色从左向右扫过，按该字的实际演唱时长计算。 |
| 短频谱 | `score.py` 以 24 kHz 解码音乐，每帧用 2,048 点 FFT 计算 32 个对数频带，`lettering.py` 把频带绘在左侧。 |

01:11.642 唱到“撞”，玻璃上出现一道扩散的波纹，窗框有一次较强的回弹。间奏时左边显示原曲署名，窗扇从 01:33.433 的“开”开始转动。末字“方”从 02:23.952 扫色至 02:27.800，之后全景淡出。

## 运行环境与输入

- 本机环境为 Windows、Python 3.13、uv、FFmpeg/ffprobe、OpenGL 3.3 以上显卡，以及字体 `C:\Windows\Fonts\LXGWWenKaiMono-Medium.ttf`。构建器会在临时环境中安装固定版本的 ModernGL、glcontext、NumPy 和 Pillow。
- 使用 `music/张卡斯、洛天依 - 窗.mp3`、`src/v1/data/aligned.json` 的 28 句 204 字时码，以及 `src/v1/data/motion.npz` 的鼓声和贝斯强度。色彩打包复用 `src/v2.1/pack.frag`，成片复核复用 `src/v2.1/verify.py` 的全曲校验。
- 正片为 1920 × 1080、60 fps、BT.709 H.264，音轨为 48 kHz 双声道 AAC。支持 NVENC 时用硬件编码，其他情况使用 libx264。校验覆盖全部画面的显示时间戳、全片解码，以及与原曲 14 个片段的波形对齐。另取开窗前后的两帧，比较成片与源渲染的亮度及色度偏差。
- 构建器在 `D:\temp\codex\20261210张卡斯窗\v3-build-*` 内准备依赖与待验视频，运行结束自动清理。
