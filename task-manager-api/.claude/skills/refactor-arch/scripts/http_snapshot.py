#!/usr/bin/env python3
"""Grava e compara respostas HTTP de uma API (somente biblioteca padrão).

Uso:
  capture: sobe a aplicação (opcional), executa o cenário e grava as respostas
    python http_snapshot.py capture --scenario cenario.json --out antes.json \
        --base-url http://localhost:5000 [--start "python app.py" --cwd DIR]
  compare: compara duas gravações; sai com código 1 se houver diferença não declarada
    python http_snapshot.py compare --scenario cenario.json antes.json depois.json

Cenário: lista JSON de passos executados em ordem.
  {"name": "...", "method": "GET", "path": "/x", "json": {...}, "headers": {...},
   "expect_change": {"status": 403, "reason": "por que o contrato mudou", "body": {...}}}
`raw` envia um corpo literal no lugar de `json`.
`concurrent: N` dispara N cópias simultâneas da requisição e grava quantas respostas
de cada status vieram; o status do passo vira um resumo como "201x1 409x19".
`expect_change` é opcional e só deve existir para mudanças intencionais. Além do status,
descreva o corpo com um destes campos, ou ele será marcado como não conferido:
  "body": corpo novo completo
  "removed_keys": ["senha"]   o corpo é o antigo sem essas chaves
  "changed_keys": ["token"]   essas chaves continuam presentes, com outro valor
Datas e horas são mascaradas como <timestamp>.
`"unordered": true` ignora a ordem das listas. Use somente depois de comprovar, repetindo
a mesma requisição, que a ordem da aplicação original já variava.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:?\d{2})?")
REQUEST_TIMEOUT = 15


def call(base_url, step):
    copies = step.get("concurrent")
    if not copies:
        return send(base_url, step)
    with ThreadPoolExecutor(copies) as pool:
        responses = list(pool.map(lambda _: send(base_url, step), range(copies)))
    counts = Counter(str(response["status"]) for response in responses)
    return {"status": " ".join(f"{status}x{total}" for status, total in sorted(counts.items())), "body": None}


def send(base_url, step):
    headers = dict(step.get("headers", {}))
    body = None
    if "raw" in step:
        body = step["raw"].encode()
        headers.setdefault("Content-Type", "application/json")
    elif "json" in step:
        body = json.dumps(step["json"]).encode()
        headers.setdefault("Content-Type", "application/json")
    request = urllib.request.Request(
        base_url.rstrip("/") + urllib.parse.quote(step["path"], safe="/?&=%:+,;@!$'()*~"), data=body, headers=headers, method=step.get("method", "GET")
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            status, text = response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        status, text = error.code, error.read().decode("utf-8", "replace")
    except OSError as error:  # conexão recusada/derrubada: o servidor pode ter caído
        return {"status": None, "body": f"SEM RESPOSTA ({type(error).__name__})"}
    text = TIMESTAMP.sub("<timestamp>", text)
    try:
        return {"status": status, "body": json.loads(text)}
    except ValueError:
        return {"status": status, "body": text}


def is_up(base_url):
    try:
        urllib.request.urlopen(base_url, timeout=2)
    except urllib.error.HTTPError:
        return True
    except OSError:
        return False
    return True


def stop(process):
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
    else:
        os.killpg(process.pid, signal.SIGTERM)
    process.wait(timeout=10)


def capture(args):
    steps = load(args.scenario)
    process = None
    if args.start:
        if is_up(args.base_url):
            sys.exit(f"ERRO: já existe um servidor em {args.base_url}")
        process = subprocess.Popen(args.start, shell=True, cwd=args.cwd, start_new_session=os.name != "nt")
    try:
        deadline = time.time() + args.boot_timeout
        while not is_up(args.base_url):
            if time.time() > deadline or (process and process.poll() is not None):
                sys.exit("ERRO: a aplicação não subiu")
            time.sleep(0.3)
        results = [{"name": step["name"], **call(args.base_url, step)} for step in steps]
    finally:
        if process and process.poll() is None:
            stop(process)
    with open(args.out, "w", encoding="utf-8", newline="\n") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(f"{len(results)} respostas gravadas em {args.out}")


def normalized(value):
    """Ordena todas as listas, para comparar respostas sem ordem garantida."""
    if isinstance(value, dict):
        return {key: normalized(item) for key, item in value.items()}
    if isinstance(value, list):
        return sorted((normalized(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True))
    return value


def load(path):
    with open(path, encoding="utf-8-sig") as file:
        return json.load(file)


def without_keys(value, keys):
    if isinstance(value, dict):
        return {key: without_keys(item, keys) for key, item in value.items() if key not in keys}
    if isinstance(value, list):
        return [without_keys(item, keys) for item in value]
    return value


def key_values(value, wanted):
    if isinstance(value, dict):
        return [item for key, item in value.items() if key == wanted] + [
            found for item in value.values() for found in key_values(item, wanted)
        ]
    if isinstance(value, list):
        return [found for item in value for found in key_values(item, wanted)]
    return []


def check_change(change, old, new):
    """Devolve (passou, corpo_conferido) para uma mudança declarada."""
    if new["status"] != change["status"] or old == new:
        return False, True
    removed, changed = change.get("removed_keys", []), change.get("changed_keys", [])
    if "body" in change:
        return new["body"] == change["body"], True
    if removed or changed:
        same_rest = without_keys(old["body"], removed + changed) == without_keys(new["body"], removed + changed)
        gone = not any(key_values(new["body"], key) for key in removed)
        renewed = all(
            key_values(new["body"], key) and key_values(new["body"], key) != key_values(old["body"], key)
            for key in changed
        )
        return same_rest and gone and renewed, True
    return True, new["body"] is None


def compare(args):
    steps, before, after = load(args.scenario), load(args.before), load(args.after)
    names = [step["name"] for step in steps]
    if [r["name"] for r in before] != names or [r["name"] for r in after] != names:
        sys.exit("ERRO: as gravações não correspondem ao cenário")
    equal = expected = failed = unchecked = 0
    for step, old, new in zip(steps, before, after):
        change = step.get("expect_change")
        if step.get("unordered"):
            old, new = normalized(old), normalized(new)
            if change and "body" in change:
                change = {**change, "body": normalized(change["body"])}
        label = f"{step.get('method', 'GET'):6} {step['path']}  [{step['name']}]"
        statuses = f"{old['status']} -> {new['status']}"
        if change:
            passed, body_checked = check_change(change, old, new)
            if passed and new["status"] is not None:
                expected += 1
                unchecked += not body_checked
                note = "" if body_checked else "  [CORPO NÃO CONFERIDO: revise manualmente]"
                print(f"INTENCIONAL  {label}  {statuses}  ({change['reason']}){note}")
                continue
        elif old == new and new["status"] is not None:  # sem resposta nos dois lados não é sucesso
            equal += 1
            print(f"IGUAL        {label}  {new['status']}")
            continue
        failed += 1
        print(f"DIFERENTE    {label}  {statuses}")
        print("   antes : " + json.dumps(old["body"], ensure_ascii=False)[:600])
        print("   depois: " + json.dumps(new["body"], ensure_ascii=False)[:600])
    print(f"\nIguais: {equal} | Mudanças intencionais: {expected} | Diferenças não declaradas: {failed}")
    if unchecked:
        print(f"Atenção: {unchecked} mudança(s) sem corpo declarado em expect_change")
    sys.exit(1 if failed else 0)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    cap = commands.add_parser("capture")
    cap.add_argument("--scenario", required=True)
    cap.add_argument("--out", required=True)
    cap.add_argument("--base-url", required=True)
    cap.add_argument("--start")
    cap.add_argument("--cwd")
    cap.add_argument("--boot-timeout", type=int, default=30)
    cap.set_defaults(run=capture)
    cmp = commands.add_parser("compare")
    cmp.add_argument("--scenario", required=True)
    cmp.add_argument("before")
    cmp.add_argument("after")
    cmp.set_defaults(run=compare)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
