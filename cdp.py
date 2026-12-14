"""Controle de um Chrome aberto com --remote-debugging-port (porta em CDP_PORT, padrão 9222).
python cdp.py abas
python cdp.py nav <trecho_url_aba|primeira> <url>
python cdp.py js <trecho_url_aba|primeira> <arquivo.js ou código>
"""
import json, sys, os, time, urllib.request, websocket

PORTA = os.environ.get("CDP_PORT", "9222")

def abas():
    return [t for t in json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORTA}/json")) if t["type"] == "page"]

def aba(trecho):
    a = abas()
    if trecho == "primeira": return a[0]
    for t in a:
        if trecho == t["id"] or trecho in t["url"]: return t
    sys.exit("ERRO: nenhuma aba com " + trecho)

class Tab:
    def __init__(self, t):
        self.ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=400); self.n = 0
        try: self.c("Emulation.setFocusEmulationEnabled", enabled=True)  # com a janela sem foco, execCommand/insertText falhavam
        except Exception: pass
    def c(self, m, **p):
        self.n += 1; self.ws.send(json.dumps({"id": self.n, "method": m, "params": p}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == self.n:
                if "error" in r: raise RuntimeError(r["error"])
                return r.get("result", {})
    def js(self, code):
        r = self.c("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r: return "EXCEÇÃO: " + json.dumps(r["exceptionDetails"].get("exception", {}).get("description", r["exceptionDetails"]))[:500]
        return r["result"].get("value")

if __name__ == "__main__":
    op = sys.argv[1]
    if op == "abas":
        for t in abas(): print(t["id"], t["url"][:120])
    elif op == "nav":
        T = Tab(aba(sys.argv[2])); T.c("Page.navigate", url=sys.argv[3]); time.sleep(float(os.environ.get("ESPERA", "6"))); print("ok")
    elif op == "js":
        code = sys.argv[3]
        if os.path.exists(code): code = open(code, encoding="utf-8").read()
        v = Tab(aba(sys.argv[2])).js(code)
        print(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
