# 《窗》二创 MV 源码

> **窗前总谱系列主旋律 MIDI 扒谱：木又寸，B 站 UID 456255451。原始出处：[MidiShow 编号 262236](https://www.midishow.com/midi/262236.html)。**  
> 这是粉丝二创 MV。原曲及第三方素材的版权和相关权益归各自原作者与权利人所有。欢迎用本片自制画面继续非商业二创。如有侵权，请私信本片 B 站发布账号联系删除。[投稿简介及完整声明](../README.md#b-站投稿简介)

## V7.6 窗前总谱

木又寸的 207 个 MIDI 谱音及逐字标注位于主唱行。与谱音并行的青白线记录实唱的滑音、起音和收音。和声有独立的琥珀色音高行，分辨出第二个同时音高时会出现更细的珊瑚色线。三条曲线均按每秒 60 帧绘制，亮点与中央读谱线相交的位置就是当前唱到的音。低声部由发行录音估测，演唱者身份未核实。[成片与看样](../output/V7.6/) · [声部绘制](v7.6/vocal_score.py) · [逐帧音高数据](v7.6/data/vocal_contours.npz)

分析读入项目已有的五条立体声 FLAC。在左右声道分别变换到频域，合并能量，用主唱、和声和伴奏之间的能量比削弱串音。连续音高搜索同时比较八个谐波，允许进入休止。额外的和声只从移去主唱和第一条和声谐波后的剩余频谱提取。「都被照亮」的延音中，00:51.63 同时测到主唱约 MIDI 70 和较低的和声约 MIDI 63。看样前七秒连续采用正片 00:47–00:54。[音高提取](v7.6/analyze.py) · [看样剪辑](v7.6/preview.py)

左上原版 PV 和左下 MidiShow 的完整网址使用 Windows 的 Segoe UI Semilight，上下两处文字不透明度分别为 62% 和 64%。黄铜摆针每个四分音符抵达一端，亮起对应刻度。针和谱面节拍格共用 MIDI 的 0.631579 秒拍长与录音测得的约 0.014 秒起拍相位。片尾仍保留五秒原场景运镜及歌曲署名。[字体、节拍器与片尾](v7.6/film.py)

从项目根目录运行下面的命令可以重建正片和看样。默认读取随源码保存的音高数据。加 `--verify` 可以复核成片、原曲同步与看样。重做声部分析时，在装有 NumPy、SciPy 和 SoundFile 的 Python 环境中先运行 `python -B .\src\v7.6\analyze.py`。

```powershell
uv run --no-project --python 3.13 .\src\v7.6\build.py
```

## V7.5 窗前总谱

尾声沿用最后一个外景长镜头的窗、帘和灯。相机从打开的右扇进入，经过室内的吉他和暖灯，再转向星空。歌曲信息固定在左侧，月亮和窗扇留在右侧。场景按每秒 60 帧继续渲染，最后 300 帧为静音。看样最后十秒保留这段完整运动。[成片与看样](../output/V7.5/) · [相机轨迹](v7.5/coda.py) · [看样剪辑点](v7.5/preview.py)

每个谱字在右侧 170 像素内逐渐显现，在左侧 150 像素内逐渐隐去。按每秒 203 像素的谱速，两端分别约为 0.84 秒和 0.74 秒。中央大字按原唱逐字点亮。原版 PV 地址和木又寸的 MidiShow 地址在左侧上下两角印满全程，片尾另列演唱、原曲制作分工、扒谱作者和 UID。[谱词、来源与片尾排字](v7.5/film.py)

在项目根目录运行下列命令可重建正片和看样。加 `--verify` 可复核已发布文件，加 `--frame 151.8 --output <PNG路径>` 可导出室内回望的单帧。

```powershell
uv run --no-project --python 3.13 .\src\v7.5\build.py
```

## V7.4 窗前总谱

正片前 8,917 帧跟随原曲，随后 300 帧留给歌曲信息，全片约 2 分 33.62 秒。尾声的「方」唱到 02:27.80，歌词正常收尾。02:28.62 起的片尾使用自建窗框与月球场景，标出演唱与虚拟歌姬洛天依、原曲作者张卡斯的创作分工，以及木又寸的主旋律扒谱、B 站 UID 和 MidiShow 完整出处。新增五秒的音轨为静音。[完整正片和 20 秒看样](../output/V7.4/) · [片尾排字与绘制](v7.4/film.py)

左侧标注使用英文。Lead Melody 与 Harmony 在同一音高刻度上显示。Lead Tone 和 Harmony Tone 显示两个声部各自的音色。鼓组按实际击点进出，Bass 按低音能量进出，Piano、Guitar、Other Inst. 按各自估分轨的能量进出。长休止会释放整行高度，短休止维持位置。谱线、音符、标签与频带共同移动。约 01:38 的吉他行占 114 像素，约 01:58 鼓组和低音回来时占 58 像素。[音轨活动与行高分配](v7.4/layout.py) · [谱面着色](v7.4/lanes.glsl)

在项目根目录运行以下命令可重建两份视频。加 `--verify` 可复核正片和看样，加 `--frame 150 --output <PNG路径>` 可单独导出片尾。看样最后八秒包含「方」的拖音和整张片尾卡。[重建入口](v7.4/build.py) · [看样剪辑点](v7.4/timeline.py)

```powershell
uv run --no-project --python 3.13 .\src\v7.4\build.py
```

## V7.3 窗前总谱

正片和 20 秒有声看样在 [output/V7.3](../output/V7.3/)。看样从 00:12.40「一片月光」开始，连续经过暖窗上的「透亮的窗」，随后选取罗盘、撞窗、间奏署名与后段副歌。中间歌词、音符上方的逐字、声部名、片名、速度和来源署名均用得意黑 Smiley Sans 的同一份字体。小字单独排版，带淡冷光和窄暗影。两侧的大字使用思源宋体风格的 Noto Serif SC。[排字与频谱绘制](v7.3/film.py) · [得意黑及许可证](v6.1/assets/smiley-sans/)

谱顶的 96 根圆头柱宽约 1,339 像素，最高约 117 像素，随字面形成浅弧。从 48 kHz 双声道原曲提取 25 Hz–20 kHz 的 96 个听觉频带，每秒 60 次。低、中、高频分别用 8,192、4,096、1,024 点分析窗。左右声道分别计算功率，偏向一侧的打击乐也能点亮乐句右端的高频柱。间奏的频谱同样读取原曲录音。[分析程序](v7.3/spectrum.py) · [逐帧数据](v7.3/data/spectrum.npz)

在项目根目录重建正片和看样可运行下列命令，加 `--verify` 可单独验片。资源管理器会在两份视频验完后打开并选中正片。

```powershell
uv run --no-project --python 3.13 .\src\v7.3\build.py
```

若要重新计算 96 频带，在有 NumPy 与 FFmpeg 的环境中运行 `python -B .\src\v7.3\spectrum.py`。渲染时核对母带的 SHA-256、帧数和频带边界。主旋律、歌词对齐和乐器分轨的数据来源见下方 V7.2 的说明。

## V7.2 窗前总谱

正片、20 秒有声看样和新增的三条 FLAC 在 [output/V7.2](../output/V7.2/)。从项目根目录运行下列命令可重建两份视频。单独复核时加 `--verify`。正片和看样通过校验后，入口会打开文件资源管理器并选中正片。

```powershell
uv run --no-project --python 3.13 .\src\v7.2\build.py
```

正片的青白音符取自[下载的原始 MIDI](../midi/【洛天依原创】窗【张卡斯】.mid)。文件内一个音轨含有 207 个音符，主唱唱出 204 个字，有 3 处一字多音。按原唱逐字起点作局部时间校准，音高保留谱值。「撞」的谱音与撞击画面同时到达读谱线。谱网页面显示 94 BPM，SMF 文件内的速度事件是每四分音符 631,579 微秒，即 95 BPM。画面与节拍格使用文件值。[谱源与作者使用说明](https://www.midishow.com/midi/262236.html) · [谱音和编曲分析](v7.2/analyze.py)

| 成片时段 | 画面中如何读音乐 |
| --- | --- |
| 开头及尾声 | 中央得意黑随实际演唱逐字点亮，较大的宋体在两侧呼应。青白音符上方标出所唱的字，琥珀线跟随和声音高。下方两带分别显示主唱、和声的频谱。 |
| 鼓组与贝斯进场 | 底鼓用圆点，军鼓用菱形，镲用斜笔。薄荷色低音带的位置随估计基频移动，厚度对应音量。钢琴、吉他及其余伴奏各有独立的 16 频带。 |
| 约 01:15–01:33 的间奏 | 钢琴、吉他和其余伴奏的频谱移到主谱区，底鼓、军鼓、镲和贝斯在下方展开。01:17.4–01:27.0 单独展示木又寸、B 站 UID 及曲谱完整网址。全片左下另有常驻的简短署名。 |

声音使用原曲混音。和声、底鼓、军鼓、镲和贝斯由 V7 的发行录音估分轨提取。新增的钢琴、吉他和其余伴奏来自 HTDemucs 六声部模型，音色相近时会串音。谱中用来承载主唱旋律的 GM 大钢琴音色与录音中估出的钢琴层各有独立的数据来源。[新增三条同步 FLAC](../output/V7.2/分轨/) · [官方模型说明](https://github.com/facebookresearch/demucs) · [画面排版](v7.2/folio.py) · [频谱着色](v7.2/folio.frag)

日常渲染直接读取[已校准的数据](v7.2/data/arrangement.npz)。重新分析时，在安装了 [V7 音频依赖](v7/audio-requirements.txt) 的 Python 环境中运行以下命令。分析会读取保存在 `output/V7/分轨` 的五条 V7 分轨，并核对 MIDI 和母带。Windows 环境中的字体与星图署名见下文。

```powershell
python -B .\src\v7.2\separate.py .\output\V7.2\分轨
python -B .\src\v7.2\analyze.py
```

## V7 星轨与和声

正片、20 秒有声看样和分轨在 `output/V7/`。看样前 9 秒连续使用正片 00:38–00:47，后面节选望月、撞击、间奏和穿过星团的副歌。用下面的命令重建两份视频。加 `--verify` 可以复核已经发布的视频。渲染直接读取随源码保存的全曲音乐分析。

```powershell
uv run --no-project --python 3.13 .\src\v7\build.py
```

00:42.53 从桌上的罗盘切到窗台上的黄铜寻星环。两只圆环在画面里大小、位置相近，窗台道具带有黄铜车纹、刻度、时标、支架和双面指针。镜头移向星群时，焦点从黄铜边缘移往远处。01:55.82–02:00.78 的副歌穿过近处星团和一簇星尘，远处星野持续可见。星场有 6,203 个有限距离的光点和四团三维尘埃，远景使用 V6.4 的天文观测图。月球、窗扇、玻璃和歌词均接受原场景的遮挡。[窗台建模](v7/scene.mjs) · [星团与尘埃](v7/field.py) · [分镜和渲染](v7/film.py)

频谱下的青白线记录主唱音高，琥珀线记录能与主唱区分的和声，末端为当前演唱位置。纸面镜头使用深青和赭色墨线。在星空里，两颗近星也跟随两条音高轨迹。贝斯调节星尘的亮度，鼓的低频攻击和高频打击分别点亮不同星群，其余伴奏的起音驱动少数星点、罗盘高光和实景灯晕。MV 使用原曲混音。[音高与节奏分析](v7/transcribe.py) · [逐帧数据](v7/data/music.npz) · [双轨 MIDI](v7/data/voices.mid)

分轨先用 HTDemucs 分出人声、鼓、贝斯和其余伴奏，再用 UVR KARA_2 从人声中估计主唱与背景人声。Basic Pitch 独立分析两条人声，随后检查重叠音高、持续时间和伴奏泄漏。合唱同音、混响和声部交叉会影响辨识。MIDI 保存 245 个主唱音符和 193 个和声音符，画面另外使用连续音高。分轨文件均从第一个采样开始，使用相同增益导出为 44.1 kHz 双声道、24 位 FLAC。五份文件可以原位拖入同一工程。[HTDemucs](https://github.com/facebookresearch/demucs) · [UVR 模型](https://github.com/TRvlvr/model_repo) · [Spotify Basic Pitch](https://github.com/spotify/basic-pitch)

需要从原始 MP3 重新提取时，在项目根目录运行以下命令。`$audioWork` 使用单独的可清理工作目录。模型权重下载时校验摘要，分轨导出后会逐样本复核。

```powershell
$audioWork = 'D:\temp\codex\20261210张卡斯窗\v7-audio'
uv venv --no-project --python 3.13 "$audioWork\py"
uv pip install --python "$audioWork\py\Scripts\python.exe" -r .\src\v7\audio-requirements.txt
& "$audioWork\py\Scripts\python.exe" -B .\src\v7\sources.py $audioWork
& "$audioWork\py\Scripts\python.exe" -B .\src\v7\transcribe.py $audioWork
& "$audioWork\py\Scripts\python.exe" -B .\src\v7\export_audio.py $audioWork '.\output\V7\分轨'
```

## V6.5 一片月光

正片和 20 秒有声看样在 `output/V6.5/`。从项目根目录重建可运行下面的命令。加 `--verify` 会复核正片和看样。发布完成后，Windows 文件资源管理器会选中正片。

```powershell
uv run --no-project --python 3.13 .\src\v6.5\build.py
```

00:12.23 切到室内，00:12.312 起唱「一片月光」。左扇框住月亮，右扇留给逐字歌词和频谱。望月特写放大月盘，让明暗交界处的地形在 1080p 画幅里也能辨认。00:14.75 切向窗外，接 00:14.772「透亮的窗」的暖室反打。01:11.642 的撞击、镜头穿窗、间奏飞片和后续带缺口开窗沿用 V6.4 的连续轨迹。

两块窗玻璃都用平面网格。窗面直接读取同一个屏幕像素，只有靠外侧压条的角落带有很淡的冷光。飞片的亮度随转动和切边朝向变化。窗框、窗帘的遮挡和月光分别在三维场景中绘制。[角落反光](v6.5/corner.glsl) · [玻璃材质](v6.5/glass.frag) · [分镜与渲染](v6.5/film.py)

月球使用 256 × 144 格球面，顶点按 LOLA 高程起伏，细小环形山的光照由同一份高度图计算。明暗交界、暗面的反照光和月晕由本片渲染。月球模型使用的 LROC 颜色图和 LOLA 高程图随源码保存在 `v6.5/assets/`，署名 NASA’s Scientific Visualization Studio，Ernie Wright；观测数据来自 LRO/LROC 和 LRO/LOLA。[模型源码](v6.5/moon.py) · [NASA CGI Moon Kit](https://svs.gsfc.nasa.gov/4720/)

## V6.4 破窗见星

正片和 20 秒有声看样位于 `output/V6.4/`。从项目根目录重建用以下命令。加 `--verify` 可以复核已发布的两份视频，成片导出后会在文件资源管理器中选中正片。

```powershell
uv run --no-project --python 3.13 .\src\v6.4\build.py
```

| 歌曲位置 | 镜头 |
| --- | --- |
| 00:12.23–00:17.22「一片月光，透亮的窗」 | 镜头从窗外斜侧面移近，冷光描出拱顶，室内的黄铜阅读灯透过玻璃可见。下一句「指向」接黄铜浑仪。 |
| 01:11.642「撞」至 01:11.983「在」 | 裂纹从右扇受力点向外传开，镜头跟着飞片越过窗面。106 块共边玻璃中有 86 块脱落，余下 20 块固定在扇框上。 |
| 01:14.55–01:24.52 | 镜头先回望有缺口的暖窗，再与外飞的碎片并行。碎片的转动、位移、焦点和暖光反射延续自同一次撞击。 |
| 01:33.433「开」及以后 | 同一扇窗带着残玻璃转开，缺口一直保留。 |

[分镜与穿窗轨迹](v6.4/cut.py) · [玻璃分块与厚度](v6.4/fracture.py) · [渲染入口](v6.4/film.py) · [星空贴图](v6.4/assets/)

星空以已有的银河全天图作底。开头与尾声用昴星团的蓝紫色尘埃，撞击与间奏共用蛇夫座 ρ 云，后半段使用仙女座星系。三张天文观测图均经艺术调色，以同一组方向投影到夜空和各块玻璃。原图出处及署名如下。

- 昴星团，WISE 红外，PIA13121。NASA/JPL-Caltech/UCLA。[Seven Sisters Get WISE](https://science.nasa.gov/photojournal/seven-sisters-get-wise/)
- 蛇夫座 ρ 云，WISE 红外，PIA13974。NASA/JPL-Caltech/UCLA。[WISE Unveils a Treasure Trove of Beauty](https://science.nasa.gov/photojournal/wise-unveils-a-treasure-trove-of-beauty/)
- 仙女座星系，GALEX 紫外，PIA15416。NASA/JPL-Caltech。[Andromeda](https://science.nasa.gov/photojournal/andromeda/)

用于渲染的 WebP 已随源码保存。若要重做调色，把三个来源页面的原始 JPEG 分别命名为 `m45.jpg`、`rho.jpg`、`m31.jpg`，在装有 NumPy 和 Pillow 的项目工作环境中运行 `python src/v6.4/skyplates.py <原图目录>`。

## V6.3 循光

全曲正片和 20 秒运镜看样均在 `output/V6.3/`。从项目根目录运行下列命令即可重建两份视频，单独复核时加 `--verify`。验片通过后，文件资源管理器会打开这个目录并选中正片。

```powershell
uv run --no-project --python 3.13 .\src\v6.3\build.py
```

| 正片位置 | 场景和运镜 |
| --- | --- |
| 00:12.23–00:17.22 | 镜头绕过黄铜浑仪，内环和星座球缓缓转动，圆窗后的银河在铜环间移动。 |
| 01:43.21–01:55.82 | 先沿站台推向双面站钟，01:48.23 切低机位沿铁轨前行，经过站牌、廊柱与雨后的地面倒影。 |
| 02:00.78–02:05.88 | 从海面向礁岸横移升高，掠过灯塔的拱窗、环廊和菲涅耳透镜，光束扫过水面。 |

窗帘每侧主体使用 128 × 84 格网，帘头和束带固定，帘腹与下摆分别响应气流。窗台接收实时布影。32 根圆头音频柱使用当前主歌词实际绘制的字面坐标，跟随文字的浅弧、透视和遮挡，竖排时位于最下一个字下方。建模、布料和排字分别见 [场景入口](v6.3/scene.mjs)、[布料形变](v6.3/cloth.glsl) 和 [频谱排版](v6.3/inscriptions.py)。

新场景使用程序建模和自绘表盘、星座图及站牌，银河底图沿用 V6 的调色版本。渲染使用半浮点离屏画面、最高 8× 多重采样、动态窗影，以及雨地和海面的镜像反射。相机轨迹在 [directions.py](v6.3/directions.py)，材质、照明和合成在 [film.py](v6.3/film.py)。[导出程序](v6.3/export.py) 按段写无损画面，在释放 OpenGL 上下文后编码，最后一次性合入整首歌。[看样剪辑](v6.3/preview.py) 从已验正片截取浑仪、暖窗、「都被照亮」、月台和灯塔五段。

## V6.2 帘影与星屑

正片为 `output/V6.2/张卡斯、洛天依 - 窗（V6.2 帘影与星屑）.mp4`。在项目根目录运行下面的命令可重建 1080p60 全曲，加 `--verify` 可单独验片。

```powershell
uv run --no-project --python 3.13 .\src\v6.2\build.py
```

主窗采用宽褶亚麻帘，帘头和系带固定，帘面随气流起伏。32 根频谱柱使用抗锯齿圆头。00:32.41–00:42.53 的桌面镜头从帆布行囊移向折页海图和黄铜罗盘，01:15.86–01:24.52 的间奏穿过两层碎玻璃，焦点逐渐移向远处。海图、罗盘刻度和碎片均由本版源码生成。逐字时间、字体和银河沿用 V6.1。

窗帘的轮廓与运动见 [scene.mjs](v6.2/scene.mjs) 和 [room.vert](v6.2/room.vert)。两处新布景见 [sets.mjs](v6.2/sets.mjs)，海图与刻度见 [chart.py](v6.2/chart.py)，运镜见 [shots.py](v6.2/shots.py)，对焦、频谱和合成入口见 [film.py](v6.2/film.py)。

## V6.1 星幕

正片位于 `output/V6.1/张卡斯、洛天依 - 窗（V6.1 星幕）.mp4`。在项目根目录运行下面的命令重建，或加 `--verify` 复核成片。

```powershell
uv run --no-project --python 3.13 .\src\v6.1\build.py
```

中央逐字歌词使用得意黑 Smiley Sans v2.0.1 的原版 OTF。两侧青蓝大字保留五分之一的曲面变形，随镜头产生透视。下方 32 频段的总宽约为 V6 的 2.3 倍，单柱宽约为 3.4 倍。字体、弯曲程度和柱形尺寸集中在 [V6.1 渲染源码](v6.1/film.py)，窗景和相机沿用 V6。[字体与许可证](v6.1/assets/smiley-sans/) · [得意黑原版发布](https://github.com/atelier-anchor/smiley-sans/releases/tag/v2.0.1)

## V6 星幕

V6 正片位于 `output/V6/张卡斯、洛天依 - 窗（V6 星幕）.mp4`。在项目根目录用以下命令重建。入口会生成三维场景、渲染全曲、检查成片，并在 Windows 文件资源管理器中选中 MP4。

```powershell
uv run --no-project --python 3.13 .\src\v6\build.py
```

单独复核成片使用 `--verify`。检查排字或镜头时，可先导出指定时刻的静帧。

```powershell
uv run --no-project --python 3.13 .\src\v6\build.py --frame 19.60 --output "D:\temp\codex\20261210张卡斯窗\V6-19.60.png"
```

镜头从窗内看银河、从窗外回望暖房，在 01:36 左右穿过打开的窗扇，02:13 左右反向穿回。窗、帷幔和五金由 Three.js 生成，OpenGL 将逐字歌词绘在玻璃后方的曲面上，再合成玻璃折射、窗棂遮挡和柔焦。剪辑与相机轨迹见 [shots.py](v6/shots.py)，建模见 [scene.mjs](v6/scene.mjs)，分句、排字和三维位置见 [subtitles.py](v6/subtitles.py)。

主字幕、片名和署名使用站酷庆科黄油体，字体文件与许可证随源码保存。远处的大字残影使用本机 `C:\Windows\Fonts\NotoSerifSC-VF.ttf`，字重 815。逐字时间来自 `v1/data/aligned.json`。[字体与许可证](v6/assets/zcool-qingke/)

窗外使用经本片重新调色的 8192 × 4096 银河坐标星图。NASA/Goddard Space Flight Center Scientific Visualization Studio 的 Ernie Wright 制作原始星图，恒星资料来自 ESA/Gaia/DPAC、Hipparcos、Tycho-2 和耶鲁亮星星表，银河全景摄影来自 ESO / Serge Brunier。调色结果已随源码保存。若要从原始数据重做调色，可将来源页面的 `starmap_2020_8k_gal.exr` 交给 [grade_sky.py](v6/grade_sky.py)，输出 `v6/assets/galactic-night.webp`。[NASA SVS《Deep Star Maps 2020》](https://svs.gsfc.nasa.gov/4851/)

## V5 穿窗

V5 正片保存到 `output/V5/张卡斯、洛天依 - 窗（V5 穿窗）.mp4`。从项目根目录运行下面的命令即可重建。渲染后会复核画面色彩、全曲帧时间戳和音频同步，再用文件资源管理器选中成片。

```powershell
uv run --no-project --python 3.13 .\src\v5\build.py
```

镜头轨迹和切点在 [camera.py](v5/camera.py)，逐字排版与擦镜时机在 [lyrics.py](v5/lyrics.py)。[scene.mjs](v5/scene.mjs) 在 V4 原创窗景上补齐内外两面、屋檐和路旁树木。[night.py](v5/night.py) 和 [horizon.frag](v5/horizon.frag) 绘制星空、远山与夜路。歌词沿用项目已有的人声对齐时间，全片使用霞鹜文楷等宽 Medium。

可以用 `--frame 96.2 --output "D:\temp\codex\20261210张卡斯窗\穿窗.png"` 单独导出穿窗瞬间，或用 `--verify` 复核已发布的正片。

## 之前的版本

[V4 美术与建模方案](v4/PLAN.md)记录暖窗、帘影和开窗动作的试片设计。

[V3 源码与重渲染说明](v3/README.md)对应左侧逐字歌词、右侧节奏窗景的 1080p60 正片。

[V2.1 三维版的源码与重渲染说明](v2.1/README.md)包含 1080p60 正片和 01:07 至 01:37 的有声样片。

`v1/` 对应项目中已交付的 `output/V1/张卡斯、洛天依 - 窗（二创MV）.mp4`。成片使用 1920 × 1080、30 fps，共 4459 帧。

2026 年 12 月 11 日，本机从这些源码重新导出全片。重渲染文件和原成片的 SHA-256 均为 `958F8E73E56F851955A6D00FEE3636B0311E09DF09AE5A7FFE6C403C23C575DC`。

## 渲染与预览

在项目根目录 `D:\TMP\music\20261210张卡斯窗` 打开 PowerShell。导出全片使用下面的命令。

```powershell
uv run --no-project --python 3.13 .\src\v1\build.py
```

默认写入 `output/V1/张卡斯、洛天依 - 窗（V1 重渲染）.mp4`。改字体、字距或构图时，可以先导出一张包含 24 个画面取样的分镜预览。

```powershell
uv run --no-project --python 3.13 .\src\v1\build.py --preview
```

两个命令都接受 `--output "路径"`。入口从项目的 `music`、`video` 和 `image` 目录读取首版素材，从 `v1/data` 读取时间轴。依赖版本列在 `v1/requirements.txt`，渲染期间的 Python 环境、纹理和中间文件使用 `D:\temp\codex\项目目录名\` 下的独立临时目录，运行结束后自动清理。

本机使用 Windows、uv、FFmpeg、OpenGL 3.3 和 NVIDIA 的 `h264_nvenc` 编码器。首版从 `C:\Windows\Fonts` 加载 `NotoSerifSC-VF.ttf`、`NotoSansSC-VF.ttf`、`LXGWWenKaiMono-Medium.ttf` 和 `georgiai.ttf`。

## 修改位置

| 要改的内容 | 对应源码 |
| --- | --- |
| 分镜、切点、构图 | `v1/film.py` 中的 `SHOTS`、`CUTS` 和 `Film.draw()` |
| 字体、分行、横排与竖排 | `v1/film.py` 中的 `FONTS`、`SPLIT`、`LAYOUT` 和 `Typesetter` |
| 每个字的高亮与拖音 | `v1/text.vert`、`v1/text.frag` 和 `v1/data/aligned.json`，其中 `s`、`e` 以秒为单位 |
| 窗景、门、月亮和远山 | `v1/bg.frag`、`v1/assets.py` 和 `v1/moon.py` |
| 玻璃碎裂和倒影 | `v1/film.py` 中的 `Glass`、`v1/glass.vert` 和 `v1/glass.frag` |
| 原封面人物提取和边缘处理 | `v1/assets.py` 中的 `portrait()` 及 `v1/tidy.py` |

## 音频分析来源

`v1/data/aligned.json` 保存 28 句、204 个字的字级时间。`v1/data/motion.npz` 保存每 10 毫秒的鼓、贝斯、人声强度，以及节拍周期和相位。日常渲染直接使用这两个文件。

需要重新计算时，在独立工作目录中复制 `v1/analysis/lyric.json`，并用 FFmpeg 把项目 MP3 转为 44.1 kHz、双声道、`pcm_f32le` 的 `mix.wav`。使用安装了 `v1/analysis/requirements.txt` 的 Python 3.13 环境，依次运行 `align.py`、`sustain.py`，再从同一工作目录调用 `v1/assets.py` 的 `timing()`。这三个步骤分别完成人声分离与逐字对齐、尾音校正、节拍分析与逐字 LRC 导出，生成的 `aligned.json` 和 `motion.npz` 可以作为新的渲染输入。人声分离模型使用 HTDemucs，逐字对齐使用 TorchAudio MMS_FA。

