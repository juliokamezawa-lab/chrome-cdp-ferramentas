"""Envia arquivo de qualquer tamanho num <input type=file> de um Chrome com depuração remota (porta em CDP_PORT, padrão 9222).
Uso: python cdp_upload.py <trecho_da_url_da_aba> <caminho_do_arquivo> [seletor_css]
Ex.: python cdp_upload.py exemplo.com C:\\videos\\video.mp4
Também: python cdp_upload.py --abas   (lista as abas)
"""
import json, os, sys, urllib.request, websocket

PORTA = os.environ.get("CDP_PORT", "9222")

def abas():
    return json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORTA}/json"))

def main():
    if sys.argv[1] == "--abas":
        for t in abas():
            if t["type"] == "page": print(t["id"], t["url"][:120])
        return
    trecho, arq = sys.argv[1], sys.argv[2]
    sel = sys.argv[3] if len(sys.argv) > 3 else 'input[type="file"]'
    alvo = next((t for t in abas() if t["type"] == "page" and (trecho == t["id"] or trecho in t["url"])), None)
    if not alvo: sys.exit("ERRO: nenhuma aba com " + trecho)
    ws = websocket.create_connection(alvo["webSocketDebuggerUrl"], timeout=30)
    n = [0]
    def cmd(m, **p):
        n[0] += 1; ws.send(json.dumps({"id": n[0], "method": m, "params": p}))
        while True:
            r = json.loads(ws.recv())
            if r.get("id") == n[0]:
                if "error" in r: sys.exit("ERRO CDP: " + json.dumps(r["error"]))
                return r.get("result", {})
    root = cmd("DOM.getDocument", depth=-1, pierce=True)["root"]["nodeId"]
    ids = cmd("DOM.querySelectorAll", nodeId=root, selector=sel)["nodeIds"]
    if not ids:  # input dentro de shadow DOM: procurar via JS
        obj = cmd("Runtime.evaluate", expression=
            "(function f(r){for(const e of r.querySelectorAll('*')){if(e.matches('%s'))return e;if(e.shadowRoot){const x=f(e.shadowRoot);if(x)return x}}return null})(document)" % sel.replace("'", "\\'"))["result"]
        if obj.get("subtype") == "null" or "objectId" not in obj: sys.exit("ERRO: input de arquivo não encontrado")
        cmd("DOM.setFileInputFiles", files=[arq], objectId=obj["objectId"])
    else:
        cmd("DOM.setFileInputFiles", files=[arq], nodeId=ids[0])
    print("OK arquivo enviado ao input:", arq)

if __name__ == "__main__":
    main()
