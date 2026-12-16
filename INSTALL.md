# Instalação do AI-Browser

## Requisitos

- Linux com X11 ou Wayland
- Python 3.8 ou superior
- Uma sessão gráfica disponível para a janela Qt

## Instalação recomendada

```bash
git clone https://github.com/pereande/ai-browser.git
cd ai-browser
bash start.sh
```

O script cria `.venv`, instala o aplicativo e suas dependências sem `sudo`, e inicia o navegador. Na primeira execução, o aplicativo gera um token aleatório e o salva em `~/.config/ai-browser/api-token` com permissão `0600` (ou em `$XDG_CONFIG_HOME/ai-browser/api-token`). A pasta do aplicativo usa permissão `0700`.

Para instalar sem iniciar o navegador:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e .
```

Para instalar também as dependências de desenvolvimento:

```bash
.venv/bin/python -m pip install -e '.[dev]'
```

## Usar a API

A API escuta somente em `127.0.0.1:8080` e exige `Authorization: Bearer <token>` em todas as rotas. Copie o token nas configurações do navegador e defina-o no terminal que fará as chamadas:

```bash
export AI_BROWSER_API_TOKEN='cole-o-token-copiado-aqui'
curl --fail-with-body \
  -H "Authorization: Bearer $AI_BROWSER_API_TOKEN" \
  http://127.0.0.1:8080/snapshot
```

Para navegar:

```bash
curl --fail-with-body \
  -H "Authorization: Bearer $AI_BROWSER_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}' \
  http://127.0.0.1:8080/navigate
```

Rotas suportadas: `GET /`, `GET /snapshot` e `POST /navigate`, `/click`, `/fill` e `/evaluate`. A navegação aceita apenas URLs HTTP(S). IDs de elementos, no formato `el-N`, são gerados no snapshot; solicite um novo após cada navegação ou alteração da página.

Não exponha a API por proxy, túnel ou interface de rede. `/evaluate` executa JavaScript na página atual e `/snapshot` pode conter conteúdo privado.

## Verificação

```bash
.venv/bin/python -m pytest -q
```

`python_bridge.py` executa código Python com as permissões do usuário. Ele não é exposto pela API HTTP; não o use com código não confiável.

## Remoção

Feche o navegador e, a partir do diretório do projeto:

```bash
.venv/bin/python -m pip uninstall ai-browser
rm -rf .venv
```

O token é mantido para uma reinstalação. Para apagá-lo também, remova especificamente `~/.config/ai-browser/api-token` (ou o arquivo sob `$XDG_CONFIG_HOME`).

`package_mint.sh` e `install_deb.sh` são scripts legados e não fazem parte do caminho recomendado; podem usar `sudo` e remover diretórios de build. Não os execute sem revisar seus efeitos.

## Solução de problemas

- **Token não aceito:** copie novamente o token atual nas configurações; uma rotação invalida o token anterior.
- **PyQt6 não encontrado:** execute `bash start.sh`; o script instala as dependências no `.venv`.
- **A janela não abre:** confirme que a sessão X11/Wayland está disponível e que `DISPLAY` ou `WAYLAND_DISPLAY` está definido.
- **Porta 8080 ocupada:** encerre a outra aplicação local ou altere `port` na criação de `AIAutomationServer` em `main.py`.
