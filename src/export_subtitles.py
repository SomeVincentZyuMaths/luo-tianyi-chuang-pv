"""Build the two Bilibili SRT tracks from the vocal alignment (Python standard library)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALIGNMENT = ROOT / "src/v1/data/aligned.json"
OUTPUT = ROOT / "subtitles"

# One entry per distinct sung line. Reprises reuse the wording but have their own timing.
LINES = {
    "漫天星光荡漾回响": ("Màntiān xīngguāng dàngyàng huíxiǎng", "All across the sky, starlight ripples and echoes."),
    "远方 召唤我去流浪": ("Yuǎnfāng zhàohuàn wǒ qù liúlàng", "Somewhere far away calls me to wander."),
    "一片月光 透亮的窗": ("Yí piàn yuèguāng, tòuliàng de chuāng", "A patch of moonlight, a window bright and clear,"),
    "指向未曾谋面之乡": ("Zhǐxiàng wèicéng móumiàn zhī xiāng", "point to a land I've never known."),
    "永远到底有多遥远": ("Yǒngyuǎn dàodǐ yǒu duō yáoyuǎn", "How far away is forever?"),
    "明天究竟有多明艳": ("Míngtiān jiūjìng yǒu duō míngyàn", "How bright will tomorrow be?"),
    "这世界太多": ("Zhè shìjiè tài duō", "So much of this world"),
    "不愿困进文字的碎片": ("Bú yuàn kùnjìn wénzì de suìpiàn", "won't be confined to fragments of words."),
    "哦 好想亲自看一眼": ("Ó, hǎo xiǎng qīnzì kàn yì yǎn", "Oh, how I want to see it for myself."),
    "扛起这行囊": ("Kángqǐ zhè xíngnáng", "I shoulder my pack"),
    "靠近那扇窗": ("Kàojìn nà shàn chuāng", "and draw near that window."),
    "眼前的一切都被照亮": ("Yǎnqián de yíqiè dōu bèi zhàoliàng", "Everything before me fills with light."),
    "远方 催促我去流浪": ("Yuǎnfāng cuīcù wǒ qù liúlàng", "Somewhere far away urges me to wander."),
    "越靠向窗 世界越宽广": ("Yuè kàoxiàng chuāng, shìjiè yuè kuānguǎng", "The closer I get, the wider the world grows,"),
    "直到 撞在玻璃上": ("Zhídào zhuàng zài bōli shang", "until I hit the glass."),
    "打开那扇窗": ("Dǎkāi nà shàn chuāng", "I open that window"),
    "合上身后门": ("Héshàng shēnhòu mén", "and close the door behind me."),
    "我早就无法回到故乡": ("Wǒ zǎo jiù wúfǎ huídào gùxiāng", "It's been so long since I could go home."),
    "一路的彷徨": ("Yílù de pánghuáng", "All the doubts along the way,"),
    "一路撒的谎": ("Yílù sā de huǎng", "all the lies I've told,"),
    "汇聚成前路的方向": ("Huìjù chéng qiánlù de fāngxiàng", "come together and point the way ahead."),
    "前方 路途依然茫茫": ("Qiánfāng, lùtú yīrán mángmáng", "The road ahead still stretches out of sight."),
    "迈过遗忘 踏过以往": ("Màiguò yíwàng, tàguò yǐwǎng", "Past all I've forgotten, past all that was,"),
    "朝向 更远处眺望": ("Cháoxiàng gèng yuǎn chù tiàowàng", "I look farther into the distance."),
    "漫天星光闪亮苍茫": ("Màntiān xīngguāng shǎnliàng cāngmáng", "Starlight shines across the vast sky,"),
    "指引我回到远方": ("Zhǐyǐn wǒ huídào yuǎnfāng", "guiding me back to that faraway place."),
}


def stamp(ms):
    seconds, millis = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def main():
    chinese, bilingual = [], []
    previous_end = 0
    rows = json.loads(ALIGNMENT.read_text(encoding="utf-8"))
    if not rows:
        raise ValueError("Empty vocal alignment")
    for index, row in enumerate(rows, 1):
        text, words = row["text"], row["words"]
        if "".join(w["c"].strip() for w in words) != "".join(text.split()):
            raise ValueError(f"Alignment text mismatch in cue {index}")
        start, end = round(words[0]["s"] * 1000), round(words[-1]["e"] * 1000)
        if not previous_end <= start < end:
            raise ValueError(f"Invalid timing in cue {index}")
        previous_end = end
        header = f"{index}\n{stamp(start)} --> {stamp(end)}\n"
        pinyin, english = LINES[text]
        chinese.append(header + text)
        bilingual.append(header + pinyin + "\n" + english)

    OUTPUT.mkdir(exist_ok=True)
    for name, cues in (("chuang.zh-CN.srt", chinese), ("chuang.pinyin-en.srt", bilingual)):
        (OUTPUT / name).write_text("\n\n".join(cues) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
