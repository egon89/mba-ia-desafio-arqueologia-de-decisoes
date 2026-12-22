#!/usr/bin/env python3
"""Confere os critérios mecânicos do desafio. Não julga conteúdo.

Uso: validar.py [--repo DIR] [--bloco base|adrs|indice|hld|c4|readme]
Sai com 1 se houver ERRO. AVISO pede leitura humana.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "683762ff17c93179b597bb06c703a80d82d82d06"
JAR = RAIZ / "execucao/ferramentas/plantuml.jar"
STATUS = {"Proposed", "Accepted", "Rejected", "Deprecated", "Superseded"}
INVERSO = {"supersedes": "superseded by", "superseded by": "supersedes",
           "amends": "amended by", "amended by": "amends"}
TERMOS = r"superseded by|supersedes|amended by|amends|depends on|relates to"
NOME = re.compile(r"ADR-(\d{3})-[a-z0-9]+(?:-[a-z0-9]+)*\.md")
EXTINTOS = r"minio|meilisearch|scout|mailhog|search_path|tenants:migrate|graphql|\bVPS\b|X-Clinica|smtp"
FONTES = ["contexto", "docs/ARQUITETURA.md", "docs/postmortems"]
falhas = 0
COMMITS = []


def diz(nivel, msg):
    global falhas
    falhas += nivel == "ERRO"
    print(f"  {nivel:5} {msg}")


def confere(ok, msg, nivel="ERRO"):
    diz("ok" if ok else nivel, msg)
    return ok


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)


def ler(p):
    return p.read_text(encoding="utf-8") if p.exists() else None


def hashes(texto):
    # exige ao menos um dígito para não confundir com palavras; links do GitHub também contam
    return {h for h in re.findall(r"\b[0-9a-f]{7,40}\b", texto) if re.search(r"\d", h)
            and not h.isdigit()}


def estado_hash(h):
    """Data do commit na main; None se existe só fora dela; False se não existe."""
    if not COMMITS:
        for l in git("log", "main", "--format=%H %ad", "--date=short").stdout.splitlines():
            COMMITS.append(l.split())
    datas = [d for c, d in COMMITS if c.startswith(h)]
    if len(datas) == 1:
        return datas[0]
    return None if git("cat-file", "-e", h + "^{commit}").returncode == 0 else False


def carregar_adrs():
    adrs = {}
    for p in sorted((REPO / "docs/adrs").glob("ADR-*.md")):
        m = NOME.fullmatch(p.name)
        if not m:
            continue
        texto = p.read_text(encoding="utf-8")
        topo = re.split(r"^## ", texto, maxsplit=1, flags=re.M)[0]
        status = re.search(r"Status\W+(\w+)", topo)
        data = re.search(r"(?:Data|Date)\W+(\d{4}-\d{2}-\d{2})\b", topo)
        rels = set()
        partes = re.split(rf"\b({TERMOS})\b", topo, flags=re.I)
        for termo, resto in zip(partes[1::2], partes[2::2]):
            for alvo in re.findall(r"\]\((?:\./)?(ADR-\d{3}[^)#]*\.md)", resto):
                rels.add((termo.lower(), alvo))
        adrs[p.name] = dict(n=int(m[1]), texto=texto, topo=topo, rels=rels,
                            status=status and status[1], data=data and data[1])
    return adrs


def bloco_base():
    confere(git("merge-base", "--is-ancestor", BASE, "main").returncode == 0,
            "base é ancestral da main")
    fora = [".", ":!docs/adrs", ":!docs/HLD.md", ":!docs/c4", ":!README.md"]
    r = git("diff", "--name-only", BASE, "main", "--", *fora)
    confere(r.returncode == 0 and not r.stdout.strip(),
            f"nada mudou fora do permitido {r.stdout.split()[:5] or ''}")
    s = git("status", "--porcelain", "--", *fora).stdout.strip()
    confere(not s, f"sem sobras locais fora do permitido {s.splitlines()[:5] or ''}")


def bloco_adrs():
    adrs = carregar_adrs()
    todos = [p.name for p in (REPO / "docs/adrs").glob("ADR-*")]
    confere(not set(todos) - set(adrs), f"nomes no padrão {sorted(set(todos) - set(adrs)) or ''}")
    confere(8 <= len(adrs) <= 16, f"quantidade entre 8 e 16 (tem {len(adrs)})")
    confere([a["n"] for a in adrs.values()] == list(range(1, len(adrs) + 1)), "numeração contínua")
    datas = [a["data"] for a in adrs.values() if a["data"]]
    confere(datas == sorted(datas), "numeração segue a ordem das datas")

    historico = set(git("log", "main", "-m", "--name-only", "--pretty=format:").stdout.split("\n"))
    pastas = {str(q) for c in historico for q in Path(c).parents}
    topos = {c.split("/")[0] for c in historico if "/" in c}
    for nome, a in adrs.items():
        erros, avisos, t = [], [], a["texto"]
        if a["status"] not in STATUS:
            erros.append(f"status inválido: {a['status']}")
        if not a["data"]:
            erros.append("sem data AAAA-MM-DD")
        titulos = " | ".join(re.findall(r"^#{2,3} (.+)$", t, re.M)).lower()
        for rotulo, rx in [("contexto", "contexto|context"), ("opções", r"op[çc][õo]es|options"),
                           ("decisão", "decis"), ("consequências", "consequ"),
                           ("positivas", "positiv"), ("negativas", "negativ")]:
            if not re.search(rx, titulos) and not (
                    rotulo in ("positivas", "negativas") and re.search(rx, t, re.I)):
                erros.append(f"falta seção: {rotulo}")

        for rotulo, rx in [("fatores de decisão", "fatores"), ("prós e contras", "pr[óo]s e contras")]:
            if not re.search(rx, titulos):
                avisos.append(f"falta seção do modelo do curso: {rotulo}")

        citadas = set()
        hs = hashes(t)
        if not hs:
            erros.append("nenhum hash citado")
        for h in hs:
            data = estado_hash(h)
            if data:
                citadas.add(data)
            else:
                erros.append(f"hash {'inexistente' if data is False else 'fora da main'}: {h}")

        validos = 0
        for bruto in set(re.findall(r"`([^`\n]+)`", t)) | set(re.findall(r"\]\((?:\.\./)+([^)#\s]+)", t)):
            c = re.sub(r":\d+(-\d+)?$", "", bruto).strip("/")
            if not c or bruto.startswith("/") or re.search(r"[\s:*<>$(){}]", c):
                continue
            c = c[2:] if c.startswith("./") else c
            if c in historico or c in pastas or (c.startswith(("adrs/", "c4/")) or c == "HLD.md"):
                validos += c in historico
                fonte = REPO / c
                if fonte.is_file() and any(c.startswith(f) for f in FONTES):
                    citadas |= set(re.findall(r"\d{4}-\d{2}-\d{2}", fonte.name + fonte.read_text()))
            elif "/" in c and c.split("/")[0] in topos:
                erros.append(f"caminho inexistente: {c}")
            elif "/" in c or re.search(r"\.(php|md|yml|json|sh|sql|conf|ini|example)$", c):
                avisos.append(f"parece caminho, mas não existe: {c}")
        if not validos:
            erros.append("nenhum caminho válido citado")
        if a["data"] and a["data"] not in citadas:
            erros.append(f"data {a['data']} não bate com commit ou rastro citado")

        if re.search(r"`\.env`", t):
            erros.append("`.env` nunca esteve no git; o versionado é .env.example")
        for link in set(re.findall(r"\]\(([^)#\s]+)", t)) - {alvo for _, alvo in a["rels"]}:
            if link.startswith("file:"):
                erros.append(f"link local: {link}")
            elif not re.match(r"https?:", link) and not (REPO / "docs/adrs" / link).exists():
                erros.append(f"link quebrado: {link}")

        for termo, alvo in a["rels"]:
            if alvo not in adrs:
                erros.append(f"relação aponta para arquivo inexistente: {alvo}")
            elif termo in INVERSO and (INVERSO[termo], nome) not in adrs[alvo]["rels"]:
                erros.append(f"falta '{INVERSO[termo]}' em {alvo}")
        if (a["status"] == "Superseded") != any(r == "superseded by" for r, _ in a["rels"]):
            erros.append("status Superseded e 'superseded by' não combinam")
        if "needs input" not in t.lower():
            avisos.append("sem Needs Input: confirme que as fontes respondem tudo")
        for e in erros:
            diz("ERRO", f"{nome[:7]} {e}")
        for w in avisos:
            diz("AVISO", f"{nome[:7]} {w}")
        if not erros:
            diz("ok", nome)


def bloco_indice():
    t = ler(REPO / "docs/adrs/README.md")
    if not confere(t is not None, "docs/adrs/README.md existe"):
        return
    adrs = carregar_adrs()
    linhas = [l for l in t.splitlines() if l.lstrip().startswith("|")]
    posicoes = []
    for nome, a in adrs.items():
        achou = [i for i, l in enumerate(linhas) if nome in l and str(a["data"]) in l and str(a["status"]) in l]
        if achou:
            posicoes.append(achou[0])
        else:
            diz("ERRO", f"{nome[:7]} sem linha com link, status e data iguais aos metadados")
    confere(len(posicoes) == len(adrs) and posicoes == sorted(posicoes), "tabela completa e em ordem")

    mermaid = re.findall(r"```mermaid\n(.*?)```", t, re.S)
    setas = set()
    for bloco in mermaid:
        for l in bloco.splitlines():
            l = re.sub(r'\[[^\]]*\]|\("[^"]*"\)|:::\w+', "", l)
            m = re.match(r"\s*[A-Za-z_-]*(\d{1,3})\s*(<?[-=.]{2,}.*?)\s*[A-Za-z_-]*(\d{1,3})\s*;?\s*$", l)
            if m:
                setas.add(frozenset((int(m[1]), int(m[3]))))
    pares = {frozenset((a["n"], adrs[alvo]["n"])) for a in adrs.values() for _, alvo in a["rels"] if alvo in adrs}
    fmt = lambda s: sorted("-".join(f"{n:03}" for n in sorted(p)) for p in s) or ""
    confere(bool(mermaid), "tem diagrama Mermaid")
    confere(not pares - setas, f"toda relação está no diagrama {fmt(pares - setas)}")
    confere(not setas - pares, f"nenhuma seta sobra no diagrama {fmt(setas - pares)}")

    m = re.search(r"^#+ .*(?:candidat|descart|n[ãa]o viraram|fora).*$", t, re.M | re.I)
    corpo = t[m.end():] if m else ""
    itens = [l for l in corpo.splitlines() if re.match(r"\s*(\||[-*]|#{3,}|\d+\.)", l)
             and (hashes(l) or "contexto/" in l or "docs/" in l)]
    confere(len(itens) >= 4, f"ao menos 4 descartados com evidência (achei {len(itens)})")
    confere(bool(re.search(r"estrutural", corpo, re.I) and re.search(r"est[áa]vel", corpo, re.I)
                 and re.search(r"evidente", corpo, re.I)), "descartados citam os 3 Es", "AVISO")
    for h in hashes(t):
        if estado_hash(h) is False:
            diz("ERRO", f"hash inexistente no índice: {h}")


def extintos(nome, texto):
    for i, l in enumerate(texto.splitlines(), 1):
        for x in sorted(set(re.findall(EXTINTOS, l, re.I))):
            diz("AVISO", f"{nome}:{i} cita '{x}': não pode aparecer como atual")


def bloco_hld():
    t = ler(REPO / "docs/HLD.md")
    if not confere(t is not None, "docs/HLD.md existe"):
        return
    titulos = " | ".join(re.findall(r"^#{2,3} (.+)$", t, re.M)).lower()
    for rotulo, rx in [("objetivo técnico", "objetivo"), ("arquitetura geral", "arquitetura"),
                       ("componentes", "componente"), ("fluxo de requisição", "fluxo"),
                       ("modelo de dados", "dados"), ("interfaces públicas", "interface"),
                       ("escalabilidade", "escalab"), ("segurança", "seguran"),
                       ("observabilidade", "observab"), ("riscos", "risco")]:
        confere(re.search(rx, titulos), f"seção {rotulo}")
    adrs = carregar_adrs()
    links = set(re.findall(r"adrs/(ADR-\d{3}[^)#\s]*\.md)", t))
    confere(links and links <= set(adrs), f"links para ADRs existem {sorted(links - set(adrs)) or ''}")
    for nome, a in adrs.items():
        if nome in links and a["status"] == "Superseded":
            diz("AVISO", f"linka ADR substituída: {nome[:7]}")
        if nome not in links and a["status"] == "Accepted":
            diz("AVISO", f"ADR vigente sem link no HLD: {nome[:7]}")
    extintos("HLD", t)


def argumentos(s):
    return [x.strip() for x in re.findall(r'(?:"[^"]*"|[^,"])+', s)]


def bloco_c4():
    for n in (1, 2, 3):
        achados = list((REPO / "docs/c4").glob(f"*[cC]{n}*.puml"))
        if not confere(len(achados) == 1, f"um arquivo para o C{n}"):
            continue
        t = achados[0].read_text(encoding="utf-8")
        confere("@startuml" in t and "@enduml" in t, f"C{n} tem @startuml e @enduml")
        confere(re.search(r"!include\s+\S*C4", t), f"C{n} inclui a biblioteca C4")
        if n == 2:
            for corpo in re.findall(r"^\s*(?:Bi)?Rel\w*\((.*)\)\s*$", t, re.M):
                args = argumentos(corpo)
                posicional = len(args) > 3 and not args[3].startswith("$") and args[3].strip('" ')
                if not posicional and "$techn" not in corpo:
                    diz("ERRO", f"C2 relação sem tecnologia: Rel({corpo[:70]})")
        extintos(f"C{n}", t)
    if not JAR.exists():
        diz("ERRO", f"falta {JAR}")
        return
    r = subprocess.run(["java", "-Djava.awt.headless=true", "-jar", str(JAR), "-checkonly", "docs/c4/*.puml"],
                       cwd=REPO, capture_output=True, text=True)
    confere(r.returncode == 0, f"plantuml -checkonly {(r.stdout + r.stderr).strip()[:300]}")


def bloco_readme():
    t = ler(REPO / "README.md") or ""
    confere(t.strip() and t != git("show", f"{BASE}:README.md").stdout, "README da raiz foi substituído")
    confere(len(re.findall(r"^```", t, re.M)) >= 4, "ao menos 2 blocos de código (prompts)")
    for rotulo, rx in [("ferramentas", "ferramenta"), ("prompts", "prompt"), ("erros da IA", r"\berr"),
                       ("navegação", "leitura|naveg|onde est")]:
        confere(re.search(rx, t, re.I), f"fala de {rotulo}", "AVISO")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(RAIZ / "mba-ia-desafio-arqueologia-de-decisoes"))
    blocos = ["base", "adrs", "indice", "hld", "c4", "readme"]
    ap.add_argument("--bloco", choices=blocos)
    op = ap.parse_args()
    REPO = Path(op.repo).resolve()
    for b in ([op.bloco] if op.bloco else blocos):
        print(f"\n[{b}]")
        globals()[f"bloco_{b}"]()
    print(f"\n{falhas} erro(s)")
    sys.exit(bool(falhas))
