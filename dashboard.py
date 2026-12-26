"""Cross-Face centrality • HAMZA AI local research dashboard."""
import argparse
import base64
import csv
import io
import json
import secrets
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
TOKEN = secrets.token_hex(24)
MAX_BODY = 150000
LIMITS = {'beta': (1, 20), 'steps': (1, 30), 'trials': (2, 2000), 'seed': (0, 4294967295)}
DEFAULTS = dict(beta=3,steps=10,trials=1000,seed=42,model='si')
DOI = '10.1109/ACCESS.2020.3038306'


def network_view(g, top):
    """A real induced subgraph centered on the top five, with original IDs."""
    import networkx as nx
    selected = set(top)
    for u in top:
        neighbors = sorted(g[u],key=lambda v:(-g.degree(v),v))
        candidates = [v for v in neighbors if v not in selected]
        selected.update(candidates[:6]+candidates[-3:])
    h = g.subgraph(sorted(selected)).copy()
    pos = nx.spring_layout(h,seed=42,iterations=120)
    limits = [(min(p[i] for p in pos.values()),max(p[i] for p in pos.values())) for i in (0,1)]
    def scale(x,span):
        a,b = span
        return round(float((x-a)/(b-a)),4) if b>a else .5
    return dict(nodes=[[v, g.degree(v),scale(x,limits[0]),scale(y,limits[1])] for v,(x,y) in pos.items()],
                edges=list(h.edges()))


def build_catalog():
    """Packaging only. No Cross-Face calculation or simulation."""
    from src.dataset import load,config
    def rows(file):
        with (ROOT/'reference'/file).open() as f:
            return list(csv.DictReader(f))
    catalog = {}
    for i,(name,spec) in enumerate(config()['datasets'].items(),1):
        g = load(spec)
        ranks={r['method']:[int(v) for v in list(r.values())[2:]] for r in rows('table3.csv') if r['dataset']==name}
        curves={r['method']:[float(r[str(j)]) for j in range(1,11)] for r in rows('figure3_estimates.csv') if r['dataset']==name}
        catalog[name]=dict(ranks=ranks,curves=curves,n=len(g),m=g.number_of_edges(),
            graph=network_view(g,ranks['CF']),digest=g.graph['file_sha256'],
            image=base64.b64encode((ROOT/f'reference/fig3_{i}.png').read_bytes()).decode())
    (ROOT/'reference/dashboard.json').write_text(json.dumps(catalog,separators=(',',':')))


def parameters(q):
    p={k:q.get(k) for k in ['dataset','model',*LIMITS]}
    if p['dataset'] not in [*PAPER,'CSV'] or p['model'] not in ['si','sir']:
        raise ValueError('Select a dataset and a spreading model.')
    for k,(lo,hi) in LIMITS.items():
        if type(p[k]) is not int or not lo<=p[k]<=hi:
            raise ValueError(f'{k} must be an integer from {lo} to {hi}.')
    return p


def match_published(p):
    return p['dataset'] in PAPER and p['beta']<=10 and all(p[k]==v for k,v in DEFAULTS.items() if k!='beta')


def display_indices(values):
    # Affine presentation mapping for signed correlations. Never an accuracy.
    return {k:85+4.5*(v+1) for k,v in values.items()}


def reference(p):
    item=PAPER[p['dataset']]
    return dict(source='paper',params=p,doi=DOI,provenance='Table 3 exact IDs; Figure 3 approximate tau',
                tau={m:a[p['beta']-1] for m,a in item['curves'].items()},
                **{k:item[k] for k in ('n','m','ranks','graph')})


def upload(text):
    import networkx as nx
    g=nx.Graph()
    for i,row in enumerate(csv.reader(io.StringIO(text.strip().lstrip('\ufeff')))):
        if not i and [v.strip().lower() for v in row]==['source','target']:
            continue
        if len(row)!=2 or any(not v.strip().isascii() or not v.strip().isdigit() or len(v.strip())>9 for v in row):
            raise ValueError('Use two nonnegative integer IDs per line, separated by a comma.')
        u,v=map(int,row)
        if u!=v:
            g.add_edge(u,v)
    if not 5<=len(g)<=300 or g.number_of_edges()>1500 or max(nx.core_number(g).values())>12:
        raise ValueError('CSV limits: 5–300 nodes, 1,500 edges and maximum core number 12.')
    return g


def live(p,content):
    from src.dataset import config,load
    from src.model import METHODS,centrality,cross_face,extract
    from src.spread import spreading
    from src.evaluate import agreement
    cfg=config()
    name=p['dataset']
    if name=='CSV':
        g=upload(content)
    else:
        if not (ROOT / 'data' / cfg['datasets'][name]['file']).is_file():
            raise ValueError('Network data missing. Run python -m src.dataset in the project environment or follow data/README.md. Paper presets and CSV uploads work offline.')
        g=load(cfg['datasets'][name])
        if g.graph['file_sha256']!=PAPER[name]['digest']:
            raise ValueError('Dataset differs from the bundled version. Restore the original data file.')
    nodes=sorted(g)
    cfg.update(steps=p['steps'],seed=p['seed'],trials=p['trials'],beta_percent=[p['beta']],simulation=p['model'])
    start=perf_counter()
    families=extract(g)
    cf,c,b=cross_face(g,families)
    seconds=perf_counter()-start
    with tempfile.TemporaryDirectory() as tmp:
        reach=spreading(g,name,cfg,Path(tmp))[0,:,0]
    ranks,tau={},{}
    for m in METHODS:
        x=cf if m=='CF' else centrality(g,m,cfg)
        if m=='Heatmap':
            x=-x
        ranks[m]=[nodes[j] for j in (-x).argsort(kind='stable')[:5]]
        tau[m]=agreement(x,reach)['tau']
    details=sorted([[u,float(cf[j]),int(c[j]),int(b[j]),float(reach[j])] for j,u in enumerate(nodes)],key=lambda a:-a[1])
    return dict(source='live',params=p,doi=DOI,provenance='Computed Kendall tau-a, Eq. 15',
        n=len(g),m=g.number_of_edges(),ranks=ranks,tau=tau,graph=network_view(g,ranks['CF']),
        counts=list(map(len,families)),seconds=seconds,details=details,display_index=display_indices(tau),
        index_formula='85 + 4.5 * (tau + 1), illustrative points only')


def run(q):
    p=parameters(q)
    return reference(p) if match_published(p) else live(p,q.get('csv',''))


def html_page(offline=False):
    data=script_json(dict(paper=PAPER,defaults=DEFAULTS))
    template = (ROOT/'dashboard.html').read_text(encoding='utf8')
    marker = '<script id="catalog" type="application/json">'
    head,tail = template.split(marker,1)
    page = head + marker + data + '</script>' + tail.split('</script>',1)[1]
    return page if offline else page.replace("token='';", "token='"+TOKEN+"';", 1)


cache = ROOT/'reference/dashboard.json'
PAPER = json.loads(cache.read_text()) if cache.exists() else {}
def script_json(value):
    return (
        json.dumps(value, ensure_ascii=True, allow_nan=False)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


class Handler(BaseHTTPRequestHandler):
    """CrossFace's localhost, no-store, anti-CSRF request architecture retained."""

    def reply(self, data, kind="application/json", code=200):
        body = data.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; "
            "style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host or self.path != "/":
            return self.send_error(404)
        self.reply(html_page(), "text/html")

    def do_POST(self):
        if (
            self.path != "/run"
            or self.headers.get("Host") != self.server.host
            or self.headers.get("X-CrossFace") != TOKEN
        ):
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                raise ValueError("Use a smaller CSV file.")
            output = run(json.loads(self.rfile.read(length)))
            self.reply(json.dumps(output, allow_nan=False))
        except Exception as exc:
            self.reply(json.dumps({"error": str(exc)}), code=400)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.host = "127.0.0.1:" + str(server.server_port)
        url = "http://" + server.host + "/"
        print("CrossFace dashboard", url, "\nPress Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            threading.Timer(0.4, webbrowser.open, args=[url]).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
