"""生成 tabBar 图标：python tools/make_icons.py

输出 8 张 81x81 的 png 到 miniprogram/images/：
today / exams / stats / mine 各一张灰色（未选中）和一张蓝色（选中）。
纯代码画，不需要设计工具；改颜色或形状直接改这里。
"""

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "miniprogram" / "images"
SIZE = 81
GRAY = (156, 142, 121)  # 未选中：暖棕灰
BLUE = (94, 109, 58)  # 选中：橄榄绿
W = 4  # 线宽


def draw_icon(kind: str, color, size: int = SIZE) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if kind == "today":  # 日历：方框 + 横线 + 两个挂钩
        d.rounded_rectangle([14, 18, 67, 68], radius=8, outline=color, width=W)
        d.line([14, 32, 67, 32], fill=color, width=W)
        d.line([28, 12, 28, 24], fill=color, width=W)
        d.line([53, 12, 53, 24], fill=color, width=W)

    elif kind == "exams":  # 清单：三个圆点 + 三条横线
        for y in (22, 41, 60):
            d.ellipse([14, y - 4, 22, y + 4], fill=color)
            d.line([30, y, 68, y], fill=color, width=W)

    elif kind == "stats":  # 柱状图：三根柱子 + 底线
        d.line([12, 68, 70, 68], fill=color, width=W)
        d.rectangle([18, 44, 30, 68], outline=color, width=W)
        d.rectangle([35, 30, 47, 68], outline=color, width=W)
        d.rectangle([52, 20, 64, 68], outline=color, width=W)

    elif kind == "mine":  # 个人：头 + 肩
        d.ellipse([28, 14, 53, 39], outline=color, width=W)
        d.arc([22, 44, 59, 86], start=180, end=360, fill=color, width=W)

    else:
        raise ValueError(f"未知图标类型: {kind}")

    return img


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for kind in ("today", "exams", "stats", "mine"):
        draw_icon(kind, GRAY).save(OUT / f"{kind}.png")
        draw_icon(kind, BLUE).save(OUT / f"{kind}-active.png")
    print(f"生成完毕：{OUT}")


if __name__ == "__main__":
    main()
