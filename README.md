# 《窗》｜洛天依 · 粉丝二创 MV

**V8.2 观星室**　[房间三视图](#房间三视图) · [片尾运镜](#片尾运镜) · [无字场景与道具](#无字场景与道具) · [成片实帧](#成片实帧) · [投稿封面](#投稿封面) · [拍摄与复现](#拍摄与复现)

**V7.7 双声部窗前总谱**　[![在哔哩哔哩播放](https://img.shields.io/badge/去_B站播放-FB7299?logo=bilibili&logoColor=white)](https://www.bilibili.com/video/BV166CozWEKP/)

[![B 站投稿页截图：星空窗景前，主唱与和声音轨沿谱面展开](docs/bilibili-v7.7.png)](https://www.bilibili.com/video/BV166CozWEKP/)

![Three.js](https://img.shields.io/badge/Three.js-20242B?logo=three.js&logoColor=white)
![OpenGL](https://img.shields.io/badge/OpenGL-476678?logo=opengl&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-963B2A?logo=pytorch&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-23546C?logo=numpy&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-326A38?logo=ffmpeg&logoColor=white)

**制作技术栈**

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

## V8.2 观星室

第一遍唱「远方」，镜头从屋里向外看。等唱到「回到远方」，镜头却朝着这间亮灯的屋子飞回来。我想让人先记住那把靠在门边的吉他，等最后几秒再认出它。转身之后，月亮还在窗外。

| 从长凳旁望向两扇窗 | 从窗台回望吉他与书桌 |
| --- | --- |
| ![沿房间长轴望向圆窗，主窗和窗台观星环在右侧](docs/preview/scenes/gallery.jpg) | ![吉他、后门、台灯、书桌与天球仪同框](docs/preview/scenes/entrance.jpg) |

本页的 B 站播放入口对应已投稿的 **V7.7**。下方图纸和影像来自 **V8.2**，正片为 1920 × 1080、60 fps、9217 帧。24 张无字场景照里有 16 张沿用片中机位，另 8 张为这本图册重新取景。想看谱面与画面如何配合，可以直接翻到[成片实帧](#成片实帧)。

## 房间三视图

观星室净宽 **7450 mm**，进深 **2595 mm**，净高约 **3408 mm**。这间约 **19.33 m²** 的房间很浅。把镜头朝短边摆，窗框会很快占满画面。沿着长边转过去，吉他、灯、罗盘和天球仪才有机会依次出现。

三视图按布景坐标正投影绘制，另附后墙立面。点图可看 3400 × 1910 原图。图中以室内地坪为 ±0.000，尺寸按模型换算，墙体剖线和装饰纹理作示意，供场景设计参考。[房间主体](src/v4/scene.mjs) · [内墙与窗洞](src/v5/scene.mjs) · [观星室陈设](src/v8.1/scene.mjs) · [出图脚本](src/v8.2/room_drawings.py)

### A-01　平面布置

![观星室平面布置图，标出拱窗、后门开启方向、长凳、吉他、边几、书桌及圆窗位置](docs/preview/plans/a01-plan.png)

平面图上方是朝向星空的主窗，右边是圆窗。对面的后门往走廊开。片中「打开那扇窗」的「开」落在 01:33.433，活动扇从这里开始往外转。「合上身后门」的「上」落在 01:35.943，门在镜头身后慢慢合拢。等到片尾穿窗回来，才能看到关上的门。

### A-02　主窗立面

![主窗立面，标注弧形窗楣、帘杆、束帘、执手、窗台观星环及离地高度](docs/preview/plans/a02-casement.png)

| 从里面看到的银河 | 从外面看到的灯 |
| --- | --- |
| ![月亮落在窗框左上方，右下方露出观星环](docs/preview/scenes/window.jpg) | ![隔着街面一侧的拱窗看见灯、吉他和挂图](docs/preview/scenes/lantern.jpg) |

窗外看去，活动扇在右手边。走进屋里再回头，它就到了左手边。为了让观众跟得上这个方向变化，窗台上的小铜环始终放在固定扇这一侧。玻璃中央保持平整，只有靠近窗框的几个角接住一点冷光，月面轮廓经过玻璃时依然清楚。[玻璃边角反光](src/v6.5/corner.glsl)

两幅帘子宽度相差 50 mm。帘杆挂住上沿，编绳束住中腰，呼吸起伏主要落在下摆。音乐推动窗扇时，帘子晚 **7 帧**才接到这一阵风。撞击时另有一阵很短的余振，开窗后才持续向外鼓起。[帘布与包边](src/v6.2/scene.mjs) · [布面变形](src/v6.2/room.vert) · [动作时间轴](src/v4/film.py)

### A-03　圆窗侧立面与桌面详图

![圆窗及木护墙侧立面，右侧为书桌、天球仪、罗盘与书籍的两倍放大图](docs/preview/plans/a03-oculus.png)

| 00:20.85 · 独立观星台布景 | 片尾房间 · 书桌上的同一架仪器 |
| --- | --- |
| ![观星台的天球仪，四层铜环围着蓝绿色星球](docs/preview/scenes/observatory.jpg) | ![观星室的台灯、海图、书和小一号天球仪](docs/preview/scenes/writing-desk.jpg) |

天球仪第一次出现时，内侧两道铜环各绕一根斜轴缓慢摆动，球体独自转动。片尾把同一套几何缩到 90%，安放在胡桃木桌上。桌上的球心离地约 1590 mm，圆窗中心高 1940 mm。两圆错开 350 mm，镜头降低时，铜环就能从窗沿下方慢慢升进星空。

侧墙的圆窗是一块带 96 道刻线的圆形星空景片。铜圈有真实厚度，里面的星光按相机射线取样。横移时，近处的环、书脊和桌沿先滑开，远处的星云还留在原来的方向。台灯给黄铜一侧镀上暖色，另一侧接圆窗的蓝光。[天球仪模型](src/v6.3/observatory.mjs) · [独立布景的转轴动画](src/v6.3/location.vert) · [书桌与圆窗材质](src/v8.1/study.glsl)

### A-04　后墙与生活痕迹

![后墙立面，展示闭合的门、挂图、阅读长凳、摊开的书、木吉他和三足灯几](docs/preview/plans/a04-rear.png)

| 长凳上留着一本摊开的书 | 02:28.50 · 刚穿窗进屋 |
| --- | --- |
| ![长凳、条纹披毯、靠垫与六弦木吉他](docs/preview/scenes/guitar.jpg) | ![镜头从吉他的琴头转向台灯，桌角的罗盘刚露出来](docs/preview/scenes/landing.jpg) |

书翻到一半，毯子还搭在坐垫边上。吉他的六根弦从琴桥一直牵到弦钮，琴头比琴身更早进入片尾画面。后墙的圆幅挂图取自桌上那张海图，换了一个裁切范围。那个想出发的人始终没有露脸，屋里处处留着生活的痕迹。[书和吉他](src/v4/scene.mjs) · [挂图取景](src/v6.2/room-light.glsl) · [台灯与边几](src/v6.4/scene.mjs)

## 片尾运镜

![片尾相机轨迹，六个机位分别标注正片时间、镜头离地高度与视向](docs/preview/plans/c01-camera.png)

铜色曲线记录最后一段运镜每一帧的相机位置，青色箭头指向镜头正前方。留意 **03 → 04**。相机还在向桌边靠，视线已经从向下读图转成微微仰视。罗盘先从画面底部离开，天球仪和圆窗才接过视线。片尾署名放在左边，右边留给这次交接。[相机关键帧](src/v8.1/study.py) · [片尾文字背光](src/v8.1/credits.frag)

| 02:29.25 · 视线落到罗盘 | 02:29.97 · 抬眼看见圆窗 |
| --- | --- |
| ![贴近书桌俯看海图、罗盘和台灯](docs/preview/scenes/map.jpg) | ![铜环掠过圆窗下沿，蓝色星云出现在天球仪后面](docs/preview/scenes/study.jpg) |

| 另一台低机位看打开的窗扇 | 02:33.53 · 片尾最后一次回望 |
| --- | --- |
| ![低机位仰看打开的窗扇与银河](docs/preview/scenes/open.jpg) | ![月亮停在打开的窗扇中间，左侧仍能看到桌角](docs/preview/scenes/farewell.jpg) |

最后一段相机从约 1.62 米降到 0.94 米，视线反而抬高了。桌角、帘子、打开的窗扇依次从眼前经过，月亮留在框里。这样，五秒署名结束时，观众看见的仍是开头那片天。

## 无字场景与道具

下面这些场景沿用正片的灯光、材质和音乐时钟。拍照时跳过前景总谱、歌词、角标和片尾署名，再单独重绘海图、罗盘、观星环、站牌和时钟的印刷层。刻度、铆钉和折痕都保留下来。[无字摄影脚本](src/v8.2/gallery.py)

### 让远方先出现在桌上

| 00:33.40 · 旅行包的搭扣 | 00:40.50 · 指针与海岸线 |
| --- | --- |
| ![帆布旅行包的皮扣和铺开的折页海图](docs/preview/scenes/bag.jpg) | ![嵌在纸张折痕里的黄铜指南针和虚线航路](docs/preview/scenes/compass.jpg) |

镜头先对准旅行包的搭扣，再把焦点推到纸面，最后停在指南针上。海图折成六面，罗盘底下那一小块纸被压平了。包带顺着桌面落下，边上缝着两行线。镜头靠得足够近时，能分辨皮带边缘和纸页的起伏。[旅行包、纸张与罗盘](src/v6.2/sets.mjs) · [海图绘制](src/v6.2/chart.py) · [桌面拉焦](src/v6.2/film.py)

| 00:13.57 · 月亮的明暗交界 | 00:43.20 · 透过观星环 |
| --- | --- |
| ![拱窗外的月球近景，可见明暗交界处的陨石坑](docs/preview/scenes/moon.jpg) | ![带刻度的黄铜环与指针，远处的星云略微失焦](docs/preview/scenes/sight.jpg) |

从罗盘切到窗边时，我在窗台上放了另一根指针。两个圆把视线从纸上的航线带到天上。00:43.12 开始，远处的星点用 2.2 秒逐渐变清楚。月球则用了 NASA LRO 的高程数据把球面顶起，光照斜擦过坑沿时，能看到月面的凹凸。[观星环建模](src/v7/scene.mjs) · [星空拉焦](src/v7/film.py) · [月面网格](src/v6.5/moon.py) · [月球和星空素材署名](src/README.md#v65-一片月光)

### 撞碎之后，回头看一眼

| 01:11.80 · 裂纹沿共边展开 | 01:16.22 · 从窗外回看 |
| --- | --- |
| ![窗玻璃以撞击点为中心向四周裂开，后面是紫色星云](docs/preview/scenes/fracture.jpg) | ![飘过镜头的玻璃后面，吉他仍留在亮着灯的房间里](docs/preview/scenes/outside.jpg) |

「撞」在 **01:11.642** 起音，裂纹从一个点向四周传播。到「在」的 **01:11.983**，镜头越过玻璃。两字相隔 0.341 秒，约 20 帧。活动扇的 106 块玻璃共用相邻边，其中 86 块飞离窗框，20 块留在边上。01:14.55 回望屋内，01:18.55 再追出去，沿途跟拍的是同一批碎片。[穿窗轨迹](src/v6.4/cut.py) · [碎片生成](src/v6.4/fracture.py) · [裂纹传播](src/v6.5/splinters.frag)

### 从站台到海岸

| 月台入口 · 雨棚下的钟 | 补拍机位 · 靠近廊柱 |
| --- | --- |
| ![月台雨棚下的吊灯和钟，铁轨伸向画面左侧](docs/preview/scenes/concourse.jpg) | ![从廊柱旁仰望车站时钟与屋架](docs/preview/scenes/clock.jpg) |

| 01:50.00 · 铁轨和倒影 | 01:58.50 · 飞向星云 |
| --- | --- |
| ![两条铁轨和雨后地面的灯光倒影向远处汇聚](docs/preview/scenes/platform.jpg) | ![近处星点、雾状尘埃与后方的仙女座星系](docs/preview/scenes/nebula.jpg) |

月台和海岸各有独立的布景。镜头先从站钟旁经过，随后把机位压到离地约 55 厘米，让铁轨和灯的倒影一起收向远处。下一段飞行沿这个方向抬升。窗外除了远景星图，还有三维尘埃和 **6203 个**分布在不同深度的星点。两颗近星跟着主唱与和声挪动、明灭，另一些星点响应鼓和拨弦。[月台模型](src/v6.3/platform.mjs) · [转场机位](src/v6.3/directions.py) · [星群分布](src/v7/field.py) · [声音驱动星点](src/v7/stars.vert)

| 02:03.70 · 礁岸上的灯塔 | 补拍机位 · 退到侧面的海上 |
| --- | --- |
| ![灯光扫过海面，塔身倒影被浪切开](docs/preview/scenes/beacon.jpg) | ![从侧面望向礁石与灯塔，月牙和银河在远处](docs/preview/scenes/shore.jpg) |

塔灯每次扫过水面，下面的金色倒影也跟着变亮。四组方向和速度不同的行波一起决定水面高度与坡度，把一条长倒影切成零碎的光。等镜头回到窗前，那一点暖色就换成了桌边的灯。[礁岸与灯塔](src/v6.3/beacon.mjs) · [波面计算](src/v6.3/waves.glsl) · [水面反射](src/v6.3/location.frag)

## 成片实帧

以下 16 帧用 FFmpeg 从 V8.2 完整 MP4 解码，保留片中的文字、总谱、节拍器和署名。看同一排两张图时，可以拿中央竖线当参照。谱从右往左走，竖线右侧是即将唱到的字，左侧是刚刚唱过的音。

### 两条人声，各读两层

| 00:03.65 · 漫天星光 | 00:12.80 · 一片月光 |
| --- | --- |
| ![青白主唱、琥珀和声与逐字音符](docs/preview/frames/starlight.jpg) | ![大月亮升至频谱后方，两条人声各有独立的音高和音色](docs/preview/frames/moon.jpg) |

V8.1 将主唱音高、主唱音色、和声音高、和声音色分成四行。V8.2 把每个声部的音高线叠回自己的音色底纹。看「星」字时，细短横线给出谱上写的音，青白色的曲线带出实唱的滑动，底下竖向的明暗纹理随发声变化。低处琥珀色的一行也这样读。[双声部合并](src/v8.2/film.py) · [音高曲线](src/v7.6/vocal_score.py)

| 00:20.85 · 第一组鼓点进入 | 00:40.50 · 主唱与吉他 |
| --- | --- |
| ![天球仪前，谱下方出现吉他、底鼓、军鼓、镲和贝斯](docs/preview/frames/entry.jpg) | ![罗盘前的青白旋律下方，吉他音色带与三行打击乐展开](docs/preview/frames/chart.jpg) |

左侧轨名旁的小条显示当前能量，主唱音名跟随木又寸的 MIDI，和声音名先等音高稳定再亮。和声线取自录音估测，仍可能混入伴奏，所以先把相隔很近的音连成一组，再略过累计发声不足 36 帧的短组。遇到长休止，整行把空间让出来，下一句会提前展开。[和声短音过滤](src/v7.7/film.py) · [声部高度分配](src/v8.1/staves.py) · [轨名与电平](src/v8.0/film.py)

### 旋律拉长，伴奏仍在走

| 00:43.20 · 指针旁的拨弦 | 00:50.80 · 都被照亮 |
| --- | --- |
| ![观星环前的主唱与钢琴、吉他、鼓点和贝斯](docs/preview/frames/sight.jpg) | ![主唱与和声长音以及下方继续运动的伴奏](docs/preview/frames/chorus.jpg) |

「亮」拖长时，可以把视线从人声移到下面。吉他从 16 个频带的能量上升量里找出了 350 个候选拨弦音头，亮点落在变化最强的频带上。底鼓圆点、军鼓菱形和镲的斜线各自亮起、各自衰减，贝斯沿最下面的薄荷绿细线走。[拨弦与声道分析](src/v8.1/staves.py) · [击打与亮点绘制](src/v8.1/film.py)

| 01:11.75 · 撞在 | 01:14.90 · 玻璃上 |
| --- | --- |
| ![裂纹出现的一刻，两条人声和底部鼓点仍在演奏](docs/preview/frames/impact.jpg) | ![切到窗外的反打镜头，长音仍沿同一条谱线延续](docs/preview/frames/reverse.jpg) |

镜头从窗里冲到窗外，再转身看回来。总谱的速度和中央判定线一直固定，连着看这两帧，可以沿着同一条长音找到撞击前后的拍点。

### 间奏里看左右声道

| 01:24.25 · 器乐间奏 | 01:33.80 · 歌声回来 |
| --- | --- |
| ![扒谱署名下方的双声道波形，七行器乐展开](docs/preview/frames/stereo.jpg) | ![主唱回到谱面，伴奏的最后几拍流向左侧](docs/preview/frames/sash.jpg) |

01:16.50 到 01:32.40，频谱上方会多出两条细带。上半条取左声道，下半条取右声道，每帧各读 800 个采样点。两边能量相近时也可以留意颜色亮度，左右声道差异越大，细带越亮。[立体声绘制](src/v8.1/film.py)

| 01:50.00 · 前路的方向 | 01:54.70 · 换气处的 C6 |
| --- | --- |
| ![月台上长音逐渐收束，琴声和和声在下方延续](docs/preview/frames/platform.jpg) | ![月台短暂停顿，判定线旁亮起淡紫色 C6](docs/preview/frames/pause.jpg) |

在 **00:52.85–00:54.45** 和 **01:53.40–01:55.04**，伴奏里有两次突出的高音。画面用 100 毫秒的滑动窗追踪约 1046.5 Hz 的能量，让紫色 C6 随录音里的强弱变化。右图能看到下句「漫天」已经从右侧进场。[高音检测](src/v8.0/listening.py)

### 把画面还给房间

| 01:58.50 · 飞入星云 | 02:03.70 · 灯塔掠过 |
| --- | --- |
| ![银河前主唱和声与打击乐一起展开](docs/preview/frames/deep.jpg) | ![灯塔光束扫过画面，底鼓和镲横穿下方](docs/preview/frames/beacon.jpg) |

| 02:26.00 · 最后一口长音 | 02:29.97 · 片尾署名 |
| --- | --- |
| ![相机向窗内靠近，剩下两条人声与少量伴奏](docs/preview/frames/home.jpg) | ![左边列出演唱、原作及扒谱作者，右边天球仪和圆窗仍在移动](docs/preview/frames/credits.jpg) |

最后五秒沿用正在移动的镜头。左侧署名区根据局部亮度调整底色，经过灯罩和铜圈时，细碎高光会先被柔化，字边依旧清楚。[片尾光影](src/v8.1/credits.frag)

## 投稿封面

### V8.2 · 观星室

八张均为 1920 × 1080 JPG。**01** 从外面望进亮灯的房间，**02** 用两圈黄铜刻度呼应天球仪，**04** 把 00:50.80 的双声部和鼓点直接放上封面。其余画面取自无字场景照。[封面原图目录](docs/preview/covers/) · [排版脚本](src/v8.2/covers.py)

| 01 · 一盏归灯 | 02 · 黄铜星轨 |
| --- | --- |
| ![银河中的一扇暖窗，窗内亮着台灯](docs/preview/covers/v82-01-一盏归灯.jpg) | ![黄铜刻度围着片名，与右侧天球仪相呼应](docs/preview/covers/v82-02-黄铜星轨.jpg) |
| **03 · 一片月光** | **04 · 窗前编曲谱** |
| ![月相与楷体题字，左侧是高程建模的月球](docs/preview/covers/v82-03-一片月光.jpg) | ![得意黑题字下方保留完整的双声部和节奏乐器](docs/preview/covers/v82-04-窗前编曲谱.jpg) |
| **05 · 破窗而出** | **06 · 寄往远方** |
| ![和窗玻璃一起错开的片名笔画](docs/preview/covers/v82-05-破窗而出.jpg) | ![纸色海图上的深青题字、红印与罗盘](docs/preview/covers/v82-06-寄往远方.jpg) |
| **07 · 月台夜班车** | **08 · 海上回声** |
| ![悬挂的站牌写着片名，时钟和站台在后方](docs/preview/covers/v82-07-月台夜班车.jpg) | ![灯塔旁的片名与水面上破碎的倒影](docs/preview/covers/v82-08-海上回声.jpg) |

### V7.6 · 窗前总谱

当时的前三张分别从月亮、谱面和昴星团取景。后来又从「漫天星光」那句挑出一帧，保留了原帧和加题字的两个版本。

| 01 · 月夜推窗 | 02 · 窗前总谱 | 03 · 昴星窗框 |
| --- | --- | --- |
| ![V7.6 月夜推窗](docs/preview/covers/v76-01-月夜推窗.jpg) | ![V7.6 窗前总谱](docs/preview/covers/v76-02-窗前总谱.jpg) | ![V7.6 昴星窗框](docs/preview/covers/v76-03-昴星窗框.jpg) |

| 04 · 漫天星光，原帧 | 05 · 漫天星光，题字版 |
| --- | --- |
| ![V7.6 漫天星光的原始画面](docs/preview/covers/v76-04-漫天星光-原帧.jpg) | ![V7.6 漫天星光左侧增加片名与署名](docs/preview/covers/v76-05-漫天星光-题字版.jpg) |

## 拍摄与复现

在 Windows 项目根目录运行。完整渲染需要 Node.js、npm、uv、FFmpeg、可用的 OpenGL 环境和[工程字体](src/README.md)。先按[下载与还原](#下载与还原)准备 `music`、`midi`、`render-inputs`。本版复用前面几个版本的分析结果和贴图。[V8.2 成片入口](src/v8.2/build.py)

**重新拍摄无字剧照和房间图**　先用单帧构建生成 Three.js 网格和 Python 环境，后面两个脚本复用同一个工作目录。

```powershell
$work = 'D:\temp\codex\20261210张卡斯窗\gallery'
uv run --no-project --python 3.13 src/v8.2/build.py --work "$work" --frame 20.85 --output "$work\reference.png"
& "$work\py\Scripts\python.exe" -B src/v8.2/gallery.py --work "$work" --only scenes
& "$work\py\Scripts\python.exe" -B src/v8.2/room_drawings.py --work "$work"
```

[摄影脚本](src/v8.2/gallery.py)中的 `SCENES` 记录正片秒数，`PHOTOS` 另给相机位置、目标点、垂直视角和镜头偏移。场景照保存在 [scenes](docs/preview/scenes/)。[制图脚本](src/v8.2/room_drawings.py)读取同一份 `room.bin`，把模型投影到俯视、正视和侧视平面，通过深度与法线变化提取轮廓，再绘制尺寸链、剖线与图签。图纸保存在 [plans](docs/preview/plans/)。

**提取成片实帧与重做封面**　取帧默认读取本地 `output/V8.2/` 中的完整 MP4，也可通过 `--movie` 指定正片路径。`FRAMES` 里的时间按 60 fps 取最近一帧，输出到 [frames](docs/preview/frames/)。已有仓库中的剧照和字体时，直接运行封面脚本即可排版。

```powershell
uv run --no-project --python 3.13 --with pillow==13.0.0 src/v8.2/gallery.py --only frames
uv run --no-project --python 3.13 --with pillow==13.0.0 --with numpy==2.5.5 src/v8.2/covers.py
```

封面脚本使用 Noto Serif SC、Noto Sans SC、霞鹜文楷等宽 Medium、Georgia Italic 和得意黑。八张图写入 `output/V8.2/投稿封面/`，并在上一级生成 `封面选片.jpg` 供并排比较。脚本还会把各版本投稿封面的 JPG 原样复制到 [covers](docs/preview/covers/)。单独归档可运行 `gallery.py --only archive`。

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
