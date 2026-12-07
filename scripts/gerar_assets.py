"""Gera os ícones PNG do menu e o logotipo (requer Pillow; uso opcional de desenvolvimento)."""
from pathlib import Path

from PIL import Image, ImageDraw

SAIDA = Path(__file__).resolve().parent.parent / "frontend" / "assets"
ESC = 8  # super-amostragem
BRANCO = (255, 255, 255, 255)


def tela(tam=24):
    img = Image.new("RGBA", (tam * ESC, tam * ESC), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img), tam * ESC / 24


def fim(img, tam=24):
    return img.resize((tam, tam), Image.LANCZOS)


def dashboard(d, k):
    for x, y in ((3, 3), (13, 3), (3, 13), (13, 13)):
        d.rounded_rectangle([x * k, y * k, (x + 8) * k, (y + 8) * k], radius=2 * k, fill=BRANCO)


def companhia(d, k):
    d.rectangle([4 * k, 3 * k, 14 * k, 21 * k], fill=BRANCO)
    d.rectangle([14 * k, 9 * k, 20 * k, 21 * k], fill=BRANCO)
    for y in (6, 10, 14):
        d.rectangle([6.5 * k, y * k, 8.5 * k, (y + 2) * k], fill=(15, 23, 42, 255))
        d.rectangle([10 * k, y * k, 12 * k, (y + 2) * k], fill=(15, 23, 42, 255))


def pessoa(d, k, dx=0, esc=1.0):
    r = 4 * esc
    cx = 12 + dx
    d.ellipse([(cx - r) * k, 4 * k, (cx + r) * k, (4 + 2 * r) * k], fill=BRANCO)
    d.pieslice([(cx - 7 * esc) * k, 13 * k, (cx + 7 * esc) * k, 27 * k], 180, 360, fill=BRANCO)


def passageiros(d, k):
    pessoa(d, k)


def funcionarios(d, k):
    pessoa(d, k, -4, 0.8)
    pessoa(d, k, 5, 0.8)


def onibus(d, k):
    d.rounded_rectangle([3 * k, 4 * k, 21 * k, 18 * k], radius=3 * k, fill=BRANCO)
    d.rectangle([5 * k, 6 * k, 19 * k, 11 * k], fill=(15, 23, 42, 255))
    d.line([12 * k, 6 * k, 12 * k, 11 * k], fill=BRANCO, width=int(k))
    for x in (7, 17):
        d.ellipse([(x - 2) * k, 16 * k, (x + 2) * k, 20.5 * k], fill=BRANCO)


def viagens(d, k):
    d.ellipse([3 * k, 15 * k, 8 * k, 20 * k], fill=BRANCO)
    d.line([6 * k, 15 * k, 6 * k, 9 * k, 16 * k, 9 * k], fill=BRANCO, width=int(2 * k))
    d.polygon([(15 * k, 4 * k), (22 * k, 9 * k), (15 * k, 14 * k)], fill=BRANCO)


def passagens(d, k):
    d.rounded_rectangle([2 * k, 6 * k, 22 * k, 18 * k], radius=2 * k, fill=BRANCO)
    d.ellipse([0 * k, 10 * k, 4 * k, 14 * k], fill=(0, 0, 0, 0))
    d.ellipse([20 * k, 10 * k, 24 * k, 14 * k], fill=(0, 0, 0, 0))
    d.line([9 * k, 8 * k, 9 * k, 16 * k], fill=(15, 23, 42, 255), width=int(k))


def main():
    (SAIDA / "icons").mkdir(parents=True, exist_ok=True)
    for nome, fn in {"dashboard": dashboard, "companhia": companhia, "passageiros": passageiros,
                     "funcionarios": funcionarios, "onibus": onibus, "viagens": viagens,
                     "passagens": passagens}.items():
        img, d, k = tela()
        fn(d, k)
        fim(img).save(SAIDA / "icons" / f"{nome}.png")
    # logotipo 48x48
    img = Image.new("RGBA", (48 * ESC, 48 * ESC), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, 48 * ESC - 1, 48 * ESC - 1], radius=12 * ESC, fill=(37, 99, 235, 255))
    sub = Image.new("RGBA", (24 * ESC, 24 * ESC), (0, 0, 0, 0))
    onibus(ImageDraw.Draw(sub), ESC)
    sub = sub.resize((30 * ESC, 30 * ESC), Image.LANCZOS)
    img.alpha_composite(sub, (9 * ESC, 9 * ESC))
    fim(img, 48).save(SAIDA / "logo.png")


if __name__ == "__main__":
    main()
