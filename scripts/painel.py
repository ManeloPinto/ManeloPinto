"""Gera os painéis SVG do perfil do Manelo Pinto, em estilo de notebook de dados.

  assets/perfil.svg         In [1]: manelo.perfil()  -> retrato em gráfico de dispersão + dados
  assets/contribuicoes.svg  In [2]: contribuições do último ano, cartões e barras por mês

No GitHub Actions lê as contribuições reais pela API GraphQL (GITHUB_TOKEN).
Localmente aceita --dias ficheiro.json com {"AAAA-MM-DD": n}, ou --vazio.
"""
import datetime as dt, json, os, random, sys, urllib.request
from html import escape

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, '..', 'assets')
LOGIN = os.environ.get('PERFIL_LOGIN', 'ManeloPinto')
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SERIF = "'Instrument Serif',Georgia,'Times New Roman',serif"
C = dict(fundo='#121110', jan='#171614', borda='#2b2824', txt='#f1ede5', fraco='#a29d93', apagado='#625d55',
         acc='#ff6a3d', acc2='#ffb08f', ok='#3ecf8e', cel='#1c1a17')
ESCALA = ['#221f1b', '#5a2a17', '#a63b16', '#ff6a3d', '#ffb08f']
MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']


def caderno(w, h, titulo, corpo, estilo=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(titulo)}">
<style>
text{{font-family:{MONO};fill:{C['txt']}}}
.f{{fill:{C['fraco']}}} .a{{fill:{C['acc']}}} .a2{{fill:{C['acc2']}}} .ok{{fill:{C['ok']}}} .ap{{fill:{C['apagado']}}}
.s{{font-family:{SERIF};font-style:italic}}
.ent{{opacity:0;animation:ent .5s ease forwards}} @keyframes ent{{to{{opacity:1}}}}
.cur{{animation:pisca 1s steps(1) infinite}} @keyframes pisca{{50%{{opacity:0}}}}
{estilo}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{C['jan']}" stroke="{C['borda']}"/>
<circle cx="22" cy="20" r="5" fill="#ff5f57"/><circle cx="39" cy="20" r="5" fill="#febc2e"/><circle cx="56" cy="20" r="5" fill="#28c840"/>
<text x="76" y="24" font-size="11.5" class="f">{escape(titulo)}</text>
<circle cx="{w-148}" cy="20" r="4" fill="{C['ok']}"/><text x="{w-138}" y="24" font-size="11" class="f">Python 3 · pronto</text>
<line x1="0" y1="40" x2="{w}" y2="40" stroke="{C['borda']}"/>
{corpo}
</svg>'''


def celula(n, y, codigo, atraso=0.0):
    """Célula 'In [n]:' com o código a ser escrito."""
    largura = len(codigo) * 7.85
    cid = 'in' + str(n)
    passos = ';'.join(str(round(largura * i / len(codigo) + .5, 1)) for i in range(len(codigo) + 1))
    return (f'<rect x="78" y="{y-17}" width="{760}" height="26" rx="6" fill="{C["cel"]}" stroke="{C["borda"]}"/>'
            f'<text x="22" y="{y}" font-size="12" class="a">In [{n}]:</text>'
            f'<clipPath id="{cid}"><rect x="90" y="{y-14}" width="0" height="20"><animate attributeName="width" from="0" to="{largura+4}" begin="{atraso}s" dur=".9s" fill="freeze" calcMode="discrete" values="{passos}"/></rect></clipPath>'
            f'<text x="90" y="{y}" font-size="13" clip-path="url(#{cid})">{escape(codigo)}</text>')


def saida(n, y, atraso):
    return f'<text x="22" y="{y}" font-size="12" class="ap ent" style="animation-delay:{atraso:.2f}s">Out[{n}]:</text>'


def perfil():
    pts = json.load(open(os.path.join(AQUI, 'pontos.json')))
    W, H = 880, 520
    gx, gy, gw, gh = 118, 96, 330, 302   # área do gráfico
    sx, sy = gw / pts['w'], gh / pts['h']
    rnd = random.Random(11)
    eixos = [f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy+gh}" stroke="{C["fraco"]}" stroke-opacity=".6"/>',
             f'<line x1="{gx}" y1="{gy+gh}" x2="{gx+gw}" y2="{gy+gh}" stroke="{C["fraco"]}" stroke-opacity=".6"/>']
    for i in range(6):
        yy = gy + gh - gh * i / 5
        xx = gx + gw * i / 5
        eixos.append(f'<line x1="{gx}" y1="{yy:.1f}" x2="{gx+gw}" y2="{yy:.1f}" stroke="{C["borda"]}"/>')
        eixos.append(f'<text x="{gx-8}" y="{yy+3.5:.1f}" font-size="9.5" text-anchor="end" class="ap">{i*20}</text>')
        eixos.append(f'<text x="{xx:.1f}" y="{gy+gh+15}" font-size="9.5" text-anchor="middle" class="ap">{i*20}</text>')
    eixos.append(f'<text x="{gx+gw}" y="{gy+gh+31}" font-size="10" text-anchor="end" class="f">design →</text>')
    eixos.append(f'<text x="{gx-34}" y="{gy-8}" font-size="10" class="f">↑ código</text>')
    # linha de tendência (aparece antes dos pontos se organizarem)
    eixos.append(f'<line x1="{gx}" y1="{gy+gh*.9:.1f}" x2="{gx+gw}" y2="{gy+gh*.08:.1f}" stroke="{C["acc"]}" stroke-width="1.4" stroke-dasharray="5 5" opacity="0">'
                 f'<animate attributeName="opacity" values="0;.9;.9;0" keyTimes="0;.2;.6;1" begin=".9s" dur="2.6s" fill="freeze"/></line>')
    circ = []
    t0 = 1.6
    for i, (x, y, s) in enumerate(pts['p']):
        tx, ty = gx + x * sx, gy + y * sy
        u = rnd.random()
        cx = gx + u * gw
        cy = gy + gh - min(1, max(0, u * .82 + .1 + (rnd.random() - .5) * .36)) * gh
        d = ((tx - (gx + gw * .5)) ** 2 + (ty - (gy + gh * .45)) ** 2) ** .5 / 260
        b = t0 + d * .9
        circ.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{max(1.2, s*.95):.2f}" fill="{C["txt"]}" opacity=".9">'
                    f'<animate attributeName="cx" to="{tx:.1f}" begin="{b:.2f}s" dur="1.1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".6 0 .2 1"/>'
                    f'<animate attributeName="cy" to="{ty:.1f}" begin="{b:.2f}s" dur="1.1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".6 0 .2 1"/></circle>')
    info = [('nome', "'Manelo Pinto'", 'txt'), ('funções', "['full-stack', 'front-end',", 'txt'), ('', " 'design', 'dados']", 'txt'),
            ('local', "'Maputo, Moçambique'", 'txt'), ('curso', "'Informática, Economia", 'txt'), ('', " e Gestão · 4.º ano'", 'txt'),
            ('stack', "['Python', 'React',", 'txt'), ('', " 'MongoDB', 'PHP', 'SQL']", 'txt'),
            ('trabalho', "'CG Business'", 'txt'), ('', "# programador · ERP e site", 'ap'),
            ('estado', "'disponível'", 'ok'), ('', "# freelance e emprego", 'ap')]
    ix, iy = 498, 112
    linhas = [f'<text x="{ix}" y="{iy-22}" font-size="13" class="f ent" style="animation-delay:1.5s">{{</text>']
    for i, (k, v, cls) in enumerate(info):
        y = iy + i * 21
        dl = f'style="animation-delay:{1.6+i*.09:.2f}s"'
        chave = f'<tspan class="a2">\'{escape(k)}\'</tspan><tspan class="f">:</tspan>' if k else ''
        cor = {'txt': '', 'ap': 'class="ap"', 'ok': 'class="ok"'}[cls]
        linhas.append(f'<text x="{ix+14}" y="{y}" font-size="12.5" class="ent" {dl}>{chave}<tspan x="{ix+118}" {cor}>{escape(v)}</tspan></text>')
    linhas.append(f'<text x="{ix}" y="{iy+len(info)*21}" font-size="13" class="f ent" style="animation-delay:{1.6+len(info)*.09:.2f}s">}}</text>')
    nome = (f'<text x="{ix}" y="{iy+len(info)*21+58}" font-size="42" class="s ent" style="animation-delay:2.9s">Manelo <tspan class="a">Pinto</tspan></text>')
    corpo = (celula(1, 70, 'manelo.perfil()') + saida(1, 112, 1.2) + ''.join(eixos) + ''.join(circ) + ''.join(linhas) + nome +
             f'<text x="{gx}" y="{H-22}" font-size="10" class="ap ent" style="animation-delay:3.2s">n = {len(pts["p"])} pontos · cada ponto é um pixel do retrato</text>')
    return caderno(W, H, 'manelo.ipynb', corpo)


def contribuicoes_api():
    tok = os.environ.get('GITHUB_TOKEN')
    if not tok:
        return None
    q = json.dumps({'query': 'query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}', 'variables': {'l': LOGIN}})
    req = urllib.request.Request('https://api.github.com/graphql', data=q.encode(), headers={'Authorization': 'bearer ' + tok, 'Content-Type': 'application/json', 'User-Agent': 'perfil-painel'})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    semanas = data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return {d['date']: d['contributionCount'] for s in semanas for d in s['contributionDays']}


def contribuicoes(dias, hoje=None):
    fim = hoje or dt.date.today()
    ini = fim - dt.timedelta(days=364)
    ini -= dt.timedelta(days=(ini.weekday() + 1) % 7)
    todos = [ini + dt.timedelta(days=i) for i in range((fim - ini).days + 1)]
    cont = [dias.get(d.isoformat(), 0) for d in todos]
    ano = [(d, c) for d, c in zip(todos, cont) if d > fim - dt.timedelta(days=365)]
    total = sum(c for _, c in ano)
    ativos = sum(1 for _, c in ano if c)
    melhor = max(ano, key=lambda x: x[1]) if ano else (fim, 0)
    maior = seq = 0
    for _, c in ano:
        seq = seq + 1 if c else 0
        maior = max(maior, seq)
    atual = 0
    for d, c in reversed(ano):
        if c: atual += 1
        elif d == fim: continue
        else: break
    media = total / ativos if ativos else 0
    mx = max(cont) or 1
    nivel = lambda c: 0 if c == 0 else 1 if c <= mx * .25 else 2 if c <= mx * .5 else 3 if c <= mx * .75 else 4
    W, H = 880, 498
    x0, y0, cel, gap = 118, 112, 11, 3
    rects, rotulos, ult = [], [], None
    for i, (d, c) in enumerate(zip(todos, cont)):
        col, lin = i // 7, (d.weekday() + 1) % 7
        x, y = x0 + col * (cel + gap), y0 + lin * (cel + gap)
        rects.append(f'<rect x="{x}" y="{y}" width="{cel}" height="{cel}" rx="2.5" fill="{ESCALA[nivel(c)]}" class="ent" style="animation-delay:{1+col*.026:.3f}s"><title>{c} em {d.isoformat()}</title></rect>')
        if lin == 0 and d.month != ult and d.day <= 7:
            ult = d.month
            rotulos.append(f'<text x="{x}" y="{y0-9}" font-size="10" class="f">{MESES[d.month-1]}</text>')
    dsem = ''.join(f'<text x="{x0-30}" y="{y0+lin*(cel+gap)+9}" font-size="9.5" class="ap">{t}</text>' for lin, t in [(1, 'seg'), (3, 'qua'), (5, 'sex')])
    yl = y0 + 7 * (cel + gap) + 18
    resumo = (f'<text x="{x0}" y="{yl}" font-size="12" class="ent" style="animation-delay:2.3s"><tspan font-weight="700">{total}</tspan><tspan class="f"> contribuições no último ano</tspan></text>'
              f'<text x="{W-188}" y="{yl}" font-size="9.5" class="ap">menos</text>' +
              ''.join(f'<rect x="{W-150+i*15}" y="{yl-10}" width="{cel}" height="{cel}" rx="2.5" fill="{c}"/>' for i, c in enumerate(ESCALA)) +
              f'<text x="{W-70}" y="{yl}" font-size="9.5" class="ap">mais</text>')
    cart = [('sequência atual', atual, 'dias'), ('maior sequência', maior, 'dias'), ('contribuições', total, 'último ano'),
            ('dias ativos', ativos, 'de 365'), ('melhor dia', melhor[1], melhor[0].strftime('%d/%m/%Y') if melhor[1] else '—'), ('média', f'{media:.1f}', 'por dia ativo')]
    yc = yl + 20
    cw = (W - 78 - 22 - 5 * 10) / 6
    cards = []
    for i, (k, v, s) in enumerate(cart):
        x = 78 + i * (cw + 10)
        cards.append(f'<g class="ent" style="animation-delay:{2.5+i*.1:.2f}s"><rect x="{x:.1f}" y="{yc}" width="{cw:.1f}" height="68" rx="9" fill="{C["fundo"]}" stroke="{C["borda"]}"/>'
                     f'<text x="{x+12:.1f}" y="{yc+19}" font-size="9.5" class="f">{escape(k)}</text>'
                     f'<text x="{x+12:.1f}" y="{yc+46}" font-size="24" class="s{" a" if i in (0, 2) else ""}">{v}</text>'
                     f'<text x="{x+12:.1f}" y="{yc+60}" font-size="9" class="ap">{escape(s)}</text></g>')
    meses = []
    m = dt.date(fim.year, fim.month, 1)
    for _ in range(12):
        meses.append(m); m = (m - dt.timedelta(days=1)).replace(day=1)
    meses.reverse()
    soma = [sum(c for d, c in ano if d.year == mm.year and d.month == mm.month) for mm in meses]
    smx = max(soma) or 1
    yb, hb = yc + 204, 44
    bw = (W - 78 - 22 - 11 * 8) / 12
    barras = []
    for i, (mm, s_) in enumerate(zip(meses, soma)):
        x = 78 + i * (bw + 8); h = max(3, hb * s_ / smx)
        barras.append(f'<rect x="{x:.1f}" y="{yb-h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="3" fill="{C["acc"] if s_ else ESCALA[0]}" style="transform-origin:{x+bw/2:.1f}px {yb}px;transform:scaleY(0);animation:cresce .8s cubic-bezier(.2,.8,.2,1) {3.1+i*.06:.2f}s forwards"/>'
                      f'<text x="{x+bw/2:.1f}" y="{yb+14}" font-size="9.5" text-anchor="middle" class="ap">{MESES[mm.month-1]}</text>'
                      + (f'<text x="{x+bw/2:.1f}" y="{yb-h-5:.1f}" font-size="9.5" text-anchor="middle" class="a2 ent" style="animation-delay:{3.5+i*.06:.2f}s">{s_}</text>' if s_ else ''))
    corpo = (celula(2, 70, 'contribuicoes.plot(ultimo_ano=True)') + saida(2, 112, .9) + ''.join(rotulos) + dsem + ''.join(rects) + resumo + ''.join(cards) +
             celula(3, yc + 102, 'atividade.mensal().plot.bar()', 2.9) + saida(3, yc + 146, 3.0) + ''.join(barras))
    return caderno(W, H, 'contribuicoes.ipynb', corpo, '@keyframes cresce{to{transform:scaleY(1)}}')


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    dias = None
    if '--dias' in sys.argv:
        dias = json.load(open(sys.argv[sys.argv.index('--dias') + 1]))
    elif '--vazio' in sys.argv:
        dias = {}
    if dias is None:
        dias = contribuicoes_api()
    if dias is None:
        sys.exit('Sem dados: defina GITHUB_TOKEN, use --dias ficheiro.json ou --vazio')
    open(os.path.join(SAIDA, 'perfil.svg'), 'w', encoding='utf-8').write(perfil())
    open(os.path.join(SAIDA, 'contribuicoes.svg'), 'w', encoding='utf-8').write(contribuicoes(dias))
    print('painéis gerados:', sum(dias.values()), 'contribuições')
