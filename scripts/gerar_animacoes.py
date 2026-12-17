"""
Gera as animações do perfil (sem depender de site de fora):
  assets/banner-animado.svg  -> banner.jpg com faixa zebrada andando, luzes piscando,
                                fumaça nas chaminés, barra do SIGMA correndo e brilho passando
  assets/digitando.svg       -> frases sendo digitadas, uma depois da outra

Para trocar o banner: substitua banner.jpg e rode  python scripts/gerar_animacoes.py
"""
import base64
import io
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"

FRASES = [
    "Painéis que falam a língua da operação",
    "Power BI + SAP MM + Python",
    "Dados públicos atualizados por robôs",
    "Do chão de fábrica à decisão",
]


def banner() -> str:
    im = Image.open(RAIZ / "banner.jpg").convert("RGB").resize((2000, 800), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    # coordenadas no tamanho original (3200 x 1280)
    fumaca = ""
    for cx, cy in [(1362, 805), (1436, 850)]:
        for i in range(4):
            fumaca += (f'<circle cx="{cx}" cy="{cy}" r="14" fill="url(#fum)" class="fumaca" '
                       f'style="animation-delay:{i * 1.1:.1f}s"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 3200 1280" width="1600" height="640">
  <title>Marcelo J. G. Parreira — dados, processos e indústria</title>
  <defs>
    <pattern id="zebra" width="64" height="64" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
      <rect width="32" height="64" fill="#f5c400"/><rect x="32" width="32" height="64" fill="#16191f"/>
      <animateTransform attributeName="patternTransform" type="translate" from="0 0" to="64 0" dur="2s" repeatCount="indefinite" additive="sum"/>
    </pattern>
    <pattern id="listra" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
      <rect width="20" height="40" fill="#f5c400"/><rect x="20" width="20" height="40" fill="#c99f00"/>
      <animateTransform attributeName="patternTransform" type="translate" from="0 0" to="40 0" dur="0.8s" repeatCount="indefinite" additive="sum"/>
    </pattern>
    <linearGradient id="brilho" x1="0" x2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset=".5" stop-color="#fff" stop-opacity=".10"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="varredura" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f5c400" stop-opacity="0"/>
      <stop offset=".5" stop-color="#f5c400" stop-opacity=".10"/>
      <stop offset="1" stop-color="#f5c400" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="fum"><stop offset="0" stop-color="#b8c2d0" stop-opacity=".55"/><stop offset="1" stop-color="#b8c2d0" stop-opacity="0"/></radialGradient>
    <clipPath id="barra"><rect x="1851" y="808" width="510" height="18" rx="9"/></clipPath>
    <clipPath id="cena"><rect width="3200" height="1150"/></clipPath>
  </defs>
  <style>
    .pulso {{ transform-box: fill-box; transform-origin: center; animation: pulso 1.8s ease-out infinite; }}
    @keyframes pulso {{ 0% {{ transform: scale(1); opacity: .8 }} 100% {{ transform: scale(3.4); opacity: 0 }} }}
    .pisca {{ animation: pisca 1s steps(1) infinite; }}
    @keyframes pisca {{ 50% {{ opacity: 0 }} }}
    .fumaca {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: fumaca 4.4s ease-out infinite; }}
    @keyframes fumaca {{ 0% {{ opacity: 0; transform: translate(0,0) scale(.6) }} 20% {{ opacity: .6 }}
                        100% {{ opacity: 0; transform: translate(35px,-130px) scale(2.6) }} }}
    .brilho {{ animation: brilho 6s ease-in-out infinite; }}
    @keyframes brilho {{ 0% {{ transform: translateX(-900px) }} 60%,100% {{ transform: translateX(3400px) }} }}
    .varre {{ animation: varre 7s linear infinite; }}
    @keyframes varre {{ 0% {{ transform: translateY(-200px) }} 100% {{ transform: translateY(1200px) }} }}
    .destaque {{ animation: destaque 2.6s ease-in-out infinite; }}
    @keyframes destaque {{ 0%,100% {{ opacity: 0 }} 50% {{ opacity: .9 }} }}
    .barras rect {{ transform-box: fill-box; transform-origin: bottom; animation: barra 2.4s ease-in-out infinite; fill: #fff; opacity: 0; }}
    @keyframes barra {{ 0%,100% {{ opacity: 0 }} 50% {{ opacity: .22 }} }}
  </style>
  <image width="3200" height="1280" xlink:href="data:image/jpeg;base64,{b64}"/>

  <!-- faixa zebrada andando -->
  <rect width="3200" height="17" fill="url(#zebra)"/>

  <!-- varredura e brilho -->
  <g clip-path="url(#cena)">
    <rect width="3200" height="180" fill="url(#varredura)" class="varre"/>
    <rect width="700" height="1280" fill="url(#brilho)" class="brilho"/>
  </g>

  <!-- luzes verdes "ao vivo" -->
  <circle cx="154" cy="127" r="13" fill="#2ecc71" class="pulso"/>
  <circle cx="2155" cy="1007" r="12" fill="#2ecc71" class="pulso"/>

  <!-- cursor dos robôs -->
  <rect x="2940" y="988" width="16" height="36" fill="#e5e7eb" class="pisca"/>

  <!-- borda brilhando em "painéis que decidem" -->
  <rect x="971" y="526" width="528" height="64" rx="12" fill="none" stroke="#fff3b0" stroke-width="5" class="destaque"/>

  <!-- barra do SIGMA correndo -->
  <rect x="1851" y="808" width="484" height="18" fill="url(#listra)" clip-path="url(#barra)"/>

  <!-- barras do crédito rural acendendo em sequência -->
  <g class="barras">
    <rect x="2513" y="701" width="57" height="47" rx="5" style="animation-delay:0s"/>
    <rect x="2590" y="686" width="57" height="62" rx="5" style="animation-delay:.25s"/>
    <rect x="2665" y="671" width="57" height="77" rx="5" style="animation-delay:.5s"/>
    <rect x="2740" y="686" width="57" height="62" rx="5" style="animation-delay:.75s"/>
    <rect x="2815" y="653" width="57" height="95" rx="5" style="animation-delay:1s"/>
    <rect x="2890" y="638" width="57" height="110" rx="5" style="animation-delay:1.25s"/>
    <rect x="2965" y="675" width="57" height="73" rx="5" style="animation-delay:1.5s"/>
  </g>

  <!-- fumaça nas chaminés -->
  {fumaca}
</svg>
"""


def digitando() -> str:
    fs, cw = 24, 14.4          # tamanho da fonte e largura de cada letra
    larg = 760
    slot = 4.0                 # segundos por frase
    total = slot * len(FRASES)
    css, corpo = [], []
    for i, f in enumerate(FRASES):
        n = len(f)
        w = n * cw
        a, b = i / len(FRASES) * 100, (i + 1) / len(FRASES) * 100
        dig = a + (b - a) * 0.45
        css.append(f"""
    .f{i} {{ animation: v{i} {total}s infinite; opacity: 0 }}
    @keyframes v{i} {{ 0%, {a:.3f}% {{ opacity: 0 }} {a + .01:.3f}% {{ opacity: 1 }} {b - .5:.3f}% {{ opacity: 1 }} {b - .49:.3f}%, 100% {{ opacity: 0 }} }}
    .c{i} {{ animation: m{i} {total}s infinite; }}
    @keyframes m{i} {{ 0%, {a:.3f}% {{ transform: translateX(0); animation-timing-function: steps({n}, end) }}
                       {dig:.3f}%, 100% {{ transform: translateX({w:.1f}px) }} }}""")
        corpo.append(f"""
  <g class="f{i}">
    <text x="58" y="45" font-size="{fs}" textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs">{f}</text>
    <g class="c{i}">
      <rect x="58" y="14" width="{w + 30:.1f}" height="44" fill="#16191f"/>
      <rect x="60" y="22" width="3" height="30" fill="#f5c400" class="pisca"/>
    </g>
  </g>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {larg} 72" width="{larg}" height="72">
  <title>{" · ".join(FRASES)}</title>
  <style>
    text {{ font-family: 'Fira Code', Consolas, 'DejaVu Sans Mono', monospace; font-weight: 600; fill: #f5c400; }}
    .pisca {{ animation: pisca .9s steps(1) infinite; }}
    @keyframes pisca {{ 50% {{ opacity: 0 }} }}
    {"".join(css)}
  </style>
  <rect x="2" y="6" width="{larg - 4}" height="60" rx="12" fill="#16191f" stroke="#f5c400" stroke-opacity=".35"/>
  <text x="24" y="45" font-size="{fs}" style="fill:#2ecc71">&gt;</text>
  {"".join(corpo)}
</svg>
"""


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "banner-animado.svg").write_text(banner(), encoding="utf-8")
    (ASSETS / "digitando.svg").write_text(digitando(), encoding="utf-8")
    for n in ("banner-animado.svg", "digitando.svg"):
        print(n, round((ASSETS / n).stat().st_size / 1024), "KB")
