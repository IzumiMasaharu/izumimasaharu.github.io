"""
以根目录 index.html（简体中文）为原文，生成 zh-Hant/、en/、ja/ 三个语言页面。
改了 index.html 之后在仓库根目录运行：
    python tools/build-i18n.py
    python tools/subset-font.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://izumimasaharu.github.io/"

COMMON = {
    "zh-Hant": [
        ("和泉 正治 / Izumi Masaharu，广州库洛游戏图形工程师。实时渲染、引擎与 Shader。",
         "和泉 正治 / Izumi Masaharu，廣州庫洛遊戲圖形工程師。即時渲染、引擎與 Shader。"),
        ('content="图形工程师 · 广州库洛游戏"', 'content="圖形工程師 · 廣州庫洛遊戲"'),
        (">跳到正文<", ">跳至正文<"),
        ('aria-label="回到顶部"', 'aria-label="回到頂部"'),
        ('aria-label="主导航"', 'aria-label="主導覽"'),
        ('aria-label="语言"', 'aria-label="語言"'),
        ('aria-label="播放背景音乐"', 'aria-label="播放背景音樂"'),
        ('data-label-play="播放背景音乐"', 'data-label-play="播放背景音樂"'),
        ('data-label-pause="暂停背景音乐"', 'data-label-pause="暫停背景音樂"'),
        ("图形工程师 · 广州库洛游戏<br>", "圖形工程師 · 廣州庫洛遊戲<br>"),
        ('href="#about">关于我<', 'href="#about">關於我<'),
        ('href="#contact">联系方式<', 'href="#contact">聯絡方式<'),
        ("和泉 正治的 OC：猫耳、黑色连帽衫、挂着相机，手里拿着手柄和平板",
         "和泉 正治的 OC：貓耳、黑色連帽衫、掛著相機，手裡拿著手把和平板"),
        ('section-sub">关于我<', 'section-sub">關於我<'),
        ("在库洛游戏写让画面变好看、跑得更快的代码。", "在庫洛遊戲寫讓畫面變好看、跑得更快的程式碼。"),
        ("日常与 UE5、Shader 和帧时间打交道。", "日常與 UE5、Shader 和影格時間打交道。"),
        ("下班后听 J-POP、打游戏，偶尔背着相机出门。", "下班後聽 J-POP、打遊戲，偶爾背著相機出門。"),
        ("</span>广州</li>", "</span>廣州</li>"),
        ("</span>摄影</li>", "</span>攝影</li>"),
        ("</span>游戏</li>", "</span>遊戲</li>"),
        ('aria-label="技术栈"', 'aria-label="技術棧"'),
        ('section-sub">经历<', 'section-sub">經歷<'),
        ("</span>工作经历</h3>", "</span>工作經歷</h3>"),
        ("<h4>库洛游戏 <small>Kuro Games</small></h4>", "<h4>庫洛遊戲 <small>Kuro Games</small></h4>"),
        ("<p>图形工程师</p>", "<p>圖形工程師</p>"),
        ("<h4>华为 <small>Huawei</small></h4>", "<h4>華為 <small>Huawei</small></h4>"),
        ("<p>图形渲染 · 实习</p>", "<p>圖形渲染 · 實習</p>"),
        ("</span>教育经历</h3>", "</span>教育經歷</h3>"),
        ("<h4>哈尔滨工业大学 <small>HIT</small></h4>", "<h4>哈爾濱工業大學 <small>HIT</small></h4>"),
        ("<p>软件工程 · 本科</p>", "<p>軟體工程 · 學士</p>"),
        ('section-sub">联系方式<', 'section-sub">聯絡方式<'),
        ("</span>联络用<", "</span>聯絡用<"),
        ("</span>社交媒体<", "</span>社群媒體<"),
        ("<strong>百度贴吧</strong>", "<strong>百度貼吧</strong>"),
        ("<strong>米游社</strong>", "<strong>米遊社</strong>"),
        ('alt="祥子在电脑前"', 'alt="祥子在電腦前"'),
    ],
    "en": [
        ("和泉 正治 / Izumi Masaharu，广州库洛游戏图形工程师。实时渲染、引擎与 Shader。",
         "Izumi Masaharu (和泉 正治), graphics engineer at Kuro Games, Guangzhou. Real-time rendering, engines and shaders."),
        ('content="图形工程师 · 广州库洛游戏"', 'content="Graphics Engineer · Kuro Games, Guangzhou"'),
        (">跳到正文<", ">Skip to content<"),
        ('aria-label="回到顶部"', 'aria-label="Back to top"'),
        ('aria-label="主导航"', 'aria-label="Main"'),
        ('aria-label="语言"', 'aria-label="Language"'),
        ('aria-label="播放背景音乐"', 'aria-label="Play music"'),
        ('data-label-play="播放背景音乐"', 'data-label-play="Play music"'),
        ('data-label-pause="暂停背景音乐"', 'data-label-pause="Pause music"'),
        ("图形工程师 · 广州库洛游戏<br>", "Graphics Engineer · Kuro Games, Guangzhou<br>"),
        ('href="#about">关于我<', 'href="#about">About me<'),
        ('href="#contact">联系方式<', 'href="#contact">Contact<'),
        ("和泉 正治的 OC：猫耳、黑色连帽衫、挂着相机，手里拿着手柄和平板",
         "Izumi Masaharu's OC: cat ears, black hoodie, a camera around the neck, holding a controller and a tablet"),
        ('section-sub">关于我<', 'section-sub">Who I am<'),
        ("在库洛游戏写让画面变好看、跑得更快的代码。", "I write code at Kuro Games that makes games look better and run faster."),
        ("日常与 UE5、Shader 和帧时间打交道。", "Day to day: UE5, shaders and frame times."),
        ("下班后听 J-POP、打游戏，偶尔背着相机出门。", "Off the clock: J-POP, games, and the occasional walk with a camera."),
        ("</span>广州</li>", "</span>Guangzhou</li>"),
        ("</span>摄影</li>", "</span>Photography</li>"),
        ("</span>游戏</li>", "</span>Games</li>"),
        ('aria-label="技术栈"', 'aria-label="Tech stack"'),
        ('section-sub">经历<', 'section-sub">Experience<'),
        ("</span>工作经历</h3>", "</span>Work</h3>"),
        ("<h4>库洛游戏 <small>Kuro Games</small></h4>", "<h4>Kuro Games <small>库洛游戏</small></h4>"),
        ("<p>图形工程师</p>", "<p>Graphics Engineer</p>"),
        ("<h4>华为 <small>Huawei</small></h4>", "<h4>Huawei <small>华为</small></h4>"),
        ("<p>图形渲染 · 实习</p>", "<p>Graphics Rendering · Intern</p>"),
        ("</span>教育经历</h3>", "</span>Education</h3>"),
        ("<h4>哈尔滨工业大学 <small>HIT</small></h4>", "<h4>Harbin Institute of Technology <small>HIT</small></h4>"),
        ("<p>软件工程 · 本科</p>", "<p>Software Engineering · B.Eng.</p>"),
        ('section-sub">联系方式<', 'section-sub">Get in touch<'),
        ("</span>联络用<", "</span>Direct<"),
        ("</span>社交媒体<", "</span>Social<"),
        ("</span>其他平台<", "</span>Elsewhere<"),
        ("<strong>百度贴吧</strong>", "<strong>Baidu Tieba</strong>"),
        ("<strong>知乎</strong>", "<strong>Zhihu</strong>"),
        ("<strong>小黑盒</strong>", "<strong>Xiaoheihe</strong>"),
        ("<strong>米游社</strong>", "<strong>Miyoushe</strong>"),
        ('alt="祥子在电脑前"', 'alt="Sakiko at the computer"'),
    ],
    "ja": [
        ("和泉 正治 / Izumi Masaharu，广州库洛游戏图形工程师。实时渲染、引擎与 Shader。",
         "和泉 正治 / Izumi Masaharu。広州・Kuro Games のグラフィックスエンジニア。リアルタイムレンダリング、エンジン、シェーダー。"),
        ('content="图形工程师 · 广州库洛游戏"', 'content="グラフィックスエンジニア · Kuro Games（広州）"'),
        (">跳到正文<", ">本文へスキップ<"),
        ('aria-label="回到顶部"', 'aria-label="トップへ戻る"'),
        ('aria-label="主导航"', 'aria-label="メイン"'),
        ('aria-label="语言"', 'aria-label="言語"'),
        ('aria-label="播放背景音乐"', 'aria-label="BGM を再生"'),
        ('data-label-play="播放背景音乐"', 'data-label-play="BGM を再生"'),
        ('data-label-pause="暂停背景音乐"', 'data-label-pause="BGM を一時停止"'),
        ("图形工程师 · 广州库洛游戏<br>", "グラフィックスエンジニア · Kuro Games（広州）<br>"),
        ('href="#about">关于我<', 'href="#about">プロフィール<'),
        ('href="#contact">联系方式<', 'href="#contact">連絡先<'),
        ("和泉 正治的 OC：猫耳、黑色连帽衫、挂着相机，手里拿着手柄和平板",
         "和泉 正治のOC：猫耳に黒いパーカー、首にカメラ、手にはコントローラーとタブレット"),
        ('section-sub">关于我<', 'section-sub">自己紹介<'),
        ("在库洛游戏写让画面变好看、跑得更快的代码。", "Kuro Games で、画面をより美しく、より速く動かすコードを書いています。"),
        ("日常与 UE5、Shader 和帧时间打交道。", "普段は UE5、シェーダー、フレームタイムと向き合っています。"),
        ("下班后听 J-POP、打游戏，偶尔背着相机出门。", "仕事のあとは J-POP を聴いたりゲームをしたり、たまにカメラを持って出かけます。"),
        ("</span>广州</li>", "</span>広州</li>"),
        ("</span>摄影</li>", "</span>写真</li>"),
        ("</span>游戏</li>", "</span>ゲーム</li>"),
        ('aria-label="技术栈"', 'aria-label="技術スタック"'),
        ('section-sub">经历<', 'section-sub">経歴<'),
        ("</span>工作经历</h3>", "</span>職歴</h3>"),
        ("<h4>库洛游戏 <small>Kuro Games</small></h4>", "<h4>Kuro Games <small>库洛游戏</small></h4>"),
        ("<p>图形工程师</p>", "<p>グラフィックスエンジニア</p>"),
        ("<h4>华为 <small>Huawei</small></h4>", "<h4>ファーウェイ <small>Huawei</small></h4>"),
        ("<p>图形渲染 · 实习</p>", "<p>グラフィックスレンダリング · インターン</p>"),
        ("</span>教育经历</h3>", "</span>学歴</h3>"),
        ("<h4>哈尔滨工业大学 <small>HIT</small></h4>", "<h4>ハルビン工業大学 <small>HIT</small></h4>"),
        ("<p>软件工程 · 本科</p>", "<p>ソフトウェア工学 · 学士</p>"),
        ('section-sub">联系方式<', 'section-sub">連絡先<'),
        ("</span>联络用<", "</span>連絡用<"),
        ("</span>社交媒体<", "</span>SNS<"),
        ("</span>其他平台<span", "</span>その他<span"),
        ("<strong>百度贴吧</strong>", "<strong>百度貼吧</strong>"),
        ('alt="祥子在电脑前"', 'alt="パソコンに向かう祥子"'),
    ],
}

META = {
    "zh-Hant": ("zh_TW", "zh-Hant/"),
    "en": ("en_US", "en/"),
    "ja": ("ja_JP", "ja/"),
}


def sub_once(html, old, new, lang):
    n = html.count(old)
    if n == 0:
        raise SystemExit(f"[{lang}] 原文中找不到：{old}")
    return html.replace(old, new)


def build(src, lang):
    locale, path = META[lang]
    html = src
    for old, new in COMMON[lang]:
        html = sub_once(html, old, new, lang)

    html = sub_once(html, '<html lang="zh-Hans"', f'<html lang="{lang}"', lang)
    html = sub_once(html, '<meta property="og:url" content="' + SITE + '">',
                    '<meta property="og:url" content="' + SITE + path + '">', lang)
    html = sub_once(html, '<meta property="og:locale" content="zh_CN">',
                    f'<meta property="og:locale" content="{locale}">', lang)
    html = sub_once(html, '<link rel="canonical" href="' + SITE + '">',
                    '<link rel="canonical" href="' + SITE + path + '">', lang)

    # 语言切换：当前页
    html = sub_once(html, ' aria-current="page">简<', '>简<', lang)
    html = sub_once(html, f'hreflang="{lang}">', f'hreflang="{lang}" aria-current="page">', lang)

    # 资源路径上移一级
    html = re.sub(r'(href|src)="\./', r'\1="../', html)
    return html


def main():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        src = f.read()
    for lang in COMMON:
        out_dir = os.path.join(ROOT, lang)
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "index.html")
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(build(src, lang))
        print("->", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
