"""
Painel vivo do perfil do GitHub.

Busca dados reais na API do Banco Central (SGS) e no GitHub e desenha
um cartão SVG animado (assets/painel-vivo.svg) no estilo dos meus painéis:
fundo cinza-concreto, cartões brancos, lateral grafite e faixa zebrada amarela.

Roda todo dia pelo GitHub Actions (.github/workflows/painel-vivo.yml).
Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import json
import os
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

USUARIO = "jmarcelogomesparreira-ship-it"
SAIDA = Path(__file__).resolve().parent.parent / "assets" / "painel-vivo.svg"
BRT = timezone(timedelta(hours=-3))

# Séries do SGS (Banco Central)
DOLAR = 1        # Dólar PTAX venda (R$)
SELIC = 432      # Meta Selic (% a.a.)
IPCA_12M = 13522  # IPCA acumulado em 12 meses (%)


def pegar_json(url: str, headers: dict | None = None):
    req = urllib.request.Request(url, headers={"User-Agent": "painel-vivo", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def serie_bc(codigo: int, dias: int) -> list[tuple[str, float]]:
    """Série do SGS por período (o BC não aceita mais bem o formato 'ultimos/N')."""
    fim = datetime.now(BRT)
    ini = fim - timedelta(days=dias)
    url = (f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json"
           f"&dataInicial={ini:%d/%m/%Y}&dataFinal={fim:%d/%m/%Y}")
    ultimo_erro = None
    for _ in range(3):
        try:
            dados = pegar_json(url, {"Accept": "application/json"})
            return [(d["data"], float(d["valor"])) for d in dados if d.get("valor") not in (None, "")]
        except Exception as e:  # o BC às vezes oscila
            ultimo_erro = e
            time.sleep(5)
    raise RuntimeError(f"falhou: {url} -> {ultimo_erro}")


def repos_publicos() -> int | None:
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        return int(pegar_json(f"https://api.github.com/users/{USUARIO}", headers)["public_repos"])
    except Exception:
        return None


def br(v: float, casas: int = 2) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def sparkline(valores: list[float], x: float, y: float, w: float, h: float) -> tuple[str, str, float, float]:
    lo, hi = min(valores), max(valores)
    faixa = (hi - lo) or 1
    pts = []
    for i, v in enumerate(valores):
        px = x + w * i / (len(valores) - 1)
        py = y + h - (v - lo) / faixa * h
        pts.append((px, py))
    linha = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    area = f"{x:.1f},{y + h:.1f} " + linha + f" {x + w:.1f},{y + h:.1f}"
    return linha, area, pts[-1][0], pts[-1][1]


def montar_svg(dolar: list[tuple[str, float]], selic: float, ipca: float, repos: int | None, agora: datetime) -> str:
    vals = [v for _, v in dolar]
    ult, ant = vals[-1], vals[-2]
    var_dia = (ult / ant - 1) * 100
    var_30 = (ult / vals[0] - 1) * 100
    seta = "▲" if var_dia >= 0 else "▼"
    cor_var = "#c0392b" if var_dia >= 0 else "#1e8449"  # dólar subindo = vermelho pra quem importa insumo
    linha, area, lx, ly = sparkline(vals, 222, 98, 360, 82)
    data_ult = dolar[-1][0]
    repos_txt = str(repos) if repos is not None else "—"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="230" viewBox="0 0 840 230" font-family="Segoe UI, Ubuntu, Helvetica, Arial, sans-serif">
  <title>Painel vivo — dólar, Selic e IPCA atualizados todo dia por Python no GitHub Actions</title>
  <defs>
    <pattern id="zebra" width="28" height="28" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="14" height="28" fill="#f5c400"/><rect x="14" width="14" height="28" fill="#16191f"/>
      <animateTransform attributeName="patternTransform" type="translate" from="0 0" to="28 0" dur="3s" repeatCount="indefinite" additive="sum"/>
    </pattern>
    <linearGradient id="area" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f5c400" stop-opacity=".45"/><stop offset="1" stop-color="#f5c400" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="borda"><rect width="840" height="230" rx="14"/></clipPath>
  </defs>
  <style>
    .surge {{ opacity:0; animation: surge .7s ease-out forwards; }}
    .d1 {{ animation-delay:.2s }} .d2 {{ animation-delay:.5s }} .d3 {{ animation-delay:.8s }} .d4 {{ animation-delay:1.1s }} .d5 {{ animation-delay:1.4s }}
    @keyframes surge {{ from {{ opacity:0; transform: translateY(10px) }} to {{ opacity:1; transform: translateY(0) }} }}
    .linha {{ stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: desenha 2.4s .4s ease-out forwards; }}
    @keyframes desenha {{ to {{ stroke-dashoffset: 0 }} }}
    .areaa {{ opacity:0; animation: surge 1s 2s ease-out forwards; }}
    .pulso {{ animation: pulso 1.6s ease-out infinite; transform-origin: center; transform-box: fill-box; }}
    @keyframes pulso {{ 0% {{ transform: scale(1); opacity:.9 }} 100% {{ transform: scale(3.2); opacity:0 }} }}
    .pisca {{ animation: pisca 1.2s steps(1) infinite; }}
    @keyframes pisca {{ 50% {{ opacity:0 }} }}
    .rotulo {{ font-size:11px; fill:#6b7280; letter-spacing:.08em; font-weight:600 }}
    .valor {{ font-size:30px; fill:#16191f; font-weight:700 }}
    .sub {{ font-size:11.5px; fill:#6b7280 }}
  </style>
  <g clip-path="url(#borda)">
    <rect width="840" height="230" fill="#e6e6e1"/>
    <rect width="840" height="10" fill="url(#zebra)"/>
    <!-- lateral grafite -->
    <rect y="10" width="190" height="220" fill="#16191f"/>
    <g class="surge d1">
      <text x="22" y="48" font-size="12" fill="#f5c400" font-weight="700" letter-spacing=".12em">PAINEL VIVO</text>
      <circle cx="28" cy="72" r="5" fill="#2ecc71" class="pulso"/>
      <circle cx="28" cy="72" r="5" fill="#2ecc71"/>
      <text x="42" y="76" font-size="13" fill="#ffffff" font-weight="600">ao vivo</text>
      <text x="22" y="112" font-size="11" fill="#9ca3af">atualizado em</text>
      <text x="22" y="130" font-size="14" fill="#ffffff" font-weight="600">{agora:%d/%m/%Y}</text>
      <text x="22" y="147" font-size="12" fill="#9ca3af">{agora:%H:%M} (Brasília)</text>
      <text x="22" y="186" font-size="10.5" fill="#9ca3af">Python + GitHub Actions</text>
      <text x="22" y="202" font-size="10.5" fill="#9ca3af">fonte: Banco Central (SGS)</text>
      <text x="22" y="218" font-size="10.5" fill="#9ca3af">{repos_txt} repositórios públicos</text>
    </g>

    <!-- cartão do dólar -->
    <g class="surge d2">
      <rect x="204" y="24" width="400" height="192" rx="10" fill="#ffffff" stroke="#d4d4cf"/>
      <text x="222" y="48" class="rotulo">DÓLAR PTAX · VENDA</text>
      <text x="222" y="84" class="valor">R$ {br(ult, 4)}</text>
      <text x="400" y="84" font-size="14" font-weight="700" fill="{cor_var}">{seta} {br(abs(var_dia))}% no dia</text>
      <text x="586" y="48" class="sub" text-anchor="end">{len(vals)} pregões · {br(var_30, 1)}% no período</text>
      <polygon points="{area}" fill="url(#area)" class="areaa"/>
      <polyline points="{linha}" fill="none" stroke="#16191f" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" class="linha"/>
      <circle cx="{lx:.1f}" cy="{ly:.1f}" r="4.5" fill="#f5c400" stroke="#16191f" stroke-width="1.5" class="surge d5"/>
      <text x="222" y="206" class="sub">mín. R$ {br(min(vals), 4)}</text>
      <text x="586" y="206" class="sub" text-anchor="end">máx. R$ {br(max(vals), 4)} · último: {data_ult}</text>
    </g>

    <!-- Selic e IPCA -->
    <g class="surge d3">
      <rect x="618" y="24" width="208" height="90" rx="10" fill="#ffffff" stroke="#d4d4cf"/>
      <rect x="618" y="24" width="5" height="90" rx="2" fill="#f5c400"/>
      <text x="636" y="48" class="rotulo">SELIC · META</text>
      <text x="636" y="86" class="valor">{br(selic)}%</text>
      <text x="636" y="104" class="sub">ao ano</text>
    </g>
    <g class="surge d4">
      <rect x="618" y="126" width="208" height="90" rx="10" fill="#ffffff" stroke="#d4d4cf"/>
      <rect x="618" y="126" width="5" height="90" rx="2" fill="#16191f"/>
      <text x="636" y="150" class="rotulo">IPCA · 12 MESES</text>
      <text x="636" y="188" class="valor">{br(ipca)}%</text>
      <text x="636" y="206" class="sub">inflação acumulada</text>
    </g>
  </g>
</svg>
"""


def main() -> None:
    agora = datetime.now(BRT)
    if os.getenv("PAINEL_EXEMPLO"):  # só para testar o desenho sem internet
        base = 5.40
        dolar = [((agora - timedelta(days=30 - i)).strftime("%d/%m/%Y"), base + 0.08 * ((i * 7) % 11) / 10 + i * 0.004) for i in range(30)]
        selic, ipca = 15.0, 4.5
    else:
        dolar = serie_bc(DOLAR, 50)[-30:]
        selic = serie_bc(SELIC, 60)[-1][1]
        ipca = serie_bc(IPCA_12M, 120)[-1][1]
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(montar_svg(dolar, selic, ipca, repos_publicos(), agora), encoding="utf-8")
    print(f"ok: {SAIDA} · dólar {dolar[-1]}")


if __name__ == "__main__":
    main()
