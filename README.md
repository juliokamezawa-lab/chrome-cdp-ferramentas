# Ferramentas de automação do Chrome via CDP (Python)

Dois scripts pequenos que uso para automatizar um Chrome real pelo **Chrome DevTools Protocol**, sem Selenium nem Playwright: só `websocket-client` e a biblioteca padrão.

- `cdp.py`: lista abas, navega e executa JavaScript numa aba (escolhida por trecho da URL ou id). Também serve de módulo (`from cdp import Tab, aba`) para outros scripts.
- `cdp_upload.py`: coloca um arquivo de qualquer tamanho num `<input type="file">` com `DOM.setFileInputFiles`. Procura o input dentro de **shadow DOM** quando o seletor normal não acha.

## Como usar

```bash
pip install websocket-client
# abra o Chrome com depuração remota num perfil separado
chrome --remote-debugging-port=9222 --user-data-dir=C:\ChromeAutomacao

python cdp.py abas
python cdp.py nav primeira https://example.com
python cdp.py js example.com "document.title"
python cdp_upload.py example.com C:\caminho\arquivo.pdf "input[type=file]"
```

A porta pode ser trocada com a variável `CDP_PORT`.

## Decisões e o que aprendi

- Falar direto com o CDP pelo WebSocket deixou os scripts pequenos e permite automatizar um navegador onde a pessoa já está logada.
- `Emulation.setFocusEmulationEnabled`: sem isso, `execCommand`/`insertText` falham quando a janela não está em foco.
- `Runtime.evaluate` com `awaitPromise` e `returnByValue` permite rodar `async` no navegador e receber o resultado como JSON.

**Segurança:** a porta de depuração dá controle total do navegador. Use só em `127.0.0.1` e com um perfil separado.
