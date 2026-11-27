"""
把 FOT-MatissePro-M.otf 裁剪成只含页面用字的 woff2 子集。
改了页面文字之后在仓库根目录运行：
    pip install fonttools brotli
    python tools/subset-font.py
"""
import glob, os, re, string
from fontTools import subset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "fonts", "FOT-MatissePro-M.otf")
OUT = os.path.join(ROOT, "src", "fonts", "matisse-subset.woff2")

text = set(string.printable + "「」『』、。・！？ー…　")
for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
    with open(f, encoding="utf-8") as fh:
        html = fh.read()
    html = re.sub(r"<(script|style)[\s\S]*?</\1>", "", html)
    text.update(re.sub(r"<[^>]+>", "", html))

opts = subset.Options()
opts.flavor = "woff2"
opts.layout_features = ["*"]
opts.hinting = False
opts.desubroutinize = True
font = subset.load_font(SRC, opts)
s = subset.Subsetter(opts)
s.populate(text="".join(text))
s.subset(font)
subset.save_font(font, OUT, opts)
print(f"{len(text)} chars -> {OUT} ({os.path.getsize(OUT)//1024} KB)")
