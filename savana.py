"""Três etapas para produzir um rascunho rastreável a partir de um catálogo local."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


def tokens(text):
    return set(re.findall(r"[^\W_]{3,}", text.casefold()))


def catalogo(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("o catálogo deve ser uma lista não vazia")
    fontes = {}
    for row in data:
        if not isinstance(row, dict):
            raise ValueError("cada fonte precisa ser um objeto")
        sid, title, url, excerpt = (row.get(k) for k in ("id", "titulo", "url", "trecho"))
        if not all(isinstance(v, str) and v and v.strip() == v and v.splitlines() == [v]
                   for v in (sid, title, url, excerpt)):
            raise ValueError("id, titulo, url e trecho precisam ser textos de uma linha")
        if not re.fullmatch(r"[a-z0-9-]+", sid) or sid in fontes:
            raise ValueError("ID inválido ou duplicado")
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username
                or parsed.password or any(c.isspace() or c in "<>" for c in url)):
            raise ValueError("use uma URL HTTPS pública, sem credenciais")
        fontes[sid] = row
    return fontes


def pesquisar(tema, fontes, limite=3):
    termos = tokens(tema)
    pontuadas = [
        (len(termos & tokens(f"{f['titulo']} {f['trecho']}")), sid)
        for sid, f in fontes.items()
    ]
    return [sid for score, sid in sorted(pontuadas, key=lambda x: (-x[0], x[1]))
            if score > 0][:limite]


def linha(sid, fonte):
    return f"- [{sid}] {fonte['titulo']} | {fonte['trecho']} | {fonte['url']}"


def redigir(tema, ids, fontes):
    return "\n".join([
        f"# Rascunho de pesquisa: {tema}",
        "",
        "Trechos do catálogo para revisão humana. Não é uma conclusão.",
        "",
        *(linha(sid, fontes[sid]) for sid in ids),
    ]) + "\n"


def verificar(texto, fontes):
    linhas = texto.splitlines()
    if (len(linhas) < 5 or not linhas[0].startswith("# Rascunho de pesquisa: ")
            or linhas[1:4] != ["", "Trechos do catálogo para revisão humana. Não é uma conclusão.", ""]):
        raise ValueError("o rascunho não contém o cabeçalho esperado e pelo menos uma evidência")
    vistos = set()
    for escrito in linhas[4:]:
        m = re.match(r"- \[([a-z0-9-]+)\] ", escrito)
        sid = m[1] if m else None
        if sid not in fontes or sid in vistos or escrito != linha(sid, fontes[sid]):
            raise ValueError(f"evidência alterada, desconhecida ou repetida: {sid or 'sem ID'}")
        vistos.add(sid)
    return len(vistos)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogo", type=Path)
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--tema")
    modo.add_argument("--verificar", type=Path, metavar="RASCUNHO")
    args = parser.parse_args(argv)
    try:
        fontes = catalogo(args.catalogo)
        if args.verificar is not None:
            n = verificar(args.verificar.read_text(encoding="utf-8"), fontes)
            print(f"Rastreabilidade verificada: {n} evidência(s).")
        else:
            tema = " ".join(args.tema.split())
            ids = pesquisar(tema, fontes)
            if not ids:
                raise ValueError("nenhuma fonte corresponde ao tema; amplie o catálogo")
            rascunho = redigir(tema, ids, fontes)
            verificar(rascunho, fontes)
            print(rascunho, end="")
    except (ValueError, OSError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
