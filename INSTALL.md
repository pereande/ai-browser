# Instalação do AI-Browser

## Requisitos

- Linux com X11 ou Wayland
- Python 3.8 ou superior
- Uma sessão gráfica disponível para a janela Qt

## Instalação recomendada

O projeto instala dependências em um ambiente virtual local. Não precisa de `sudo`.

```bash
git clone https://github.com/pereande/ai-browser.git
cd ai-browser

# Gere um token aleatório local; mantenha-o em segredo.
export AI_BROWSER_API_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"

# Cria .venv, instala o aplicativo e inicia o navegador.
bash start.sh
```

O token é obrigatório e deve ter pelo menos 32 caracteres. Para iniciar depois, gere ou carregue um token seguro no ambiente do terminal e execute `bash start.sh`. Para instalar sem iniciar o navegador:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e .
```

Para instalar também as dependências de desenvolvimento:

```bash
.venv/bin/python -m pip install -e '.[dev]'
```

## Usar a API

A API escuta somente em `127.0.0.1:8080`. Todas as rotas exigem o cabeçalho `Authorization: Bearer <token>`. Não exponha a API por proxy, túnel ou interface de rede. `/evaluate` executa JavaScript na página atual; `/snapshot` pode conter conteúdo privado.

Exemplo, em um shell com `AI_BROWSER_API_TOKEN` definido:

```bash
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

As rotas suportadas são `GET /`, `GET /snapshot` e `POST /navigate`, `/click`, `/fill` e `/evaluate`. A navegação aceita apenas URLs HTTP(S). IDs de elementos, no formato `el-N`, são gerados no snapshot; gere outro snapshot depois de cada navegação ou alteração da página.

## Verificação

```bash
.venv/bin/python -m pytest -q \
  tests/test_main_syntax.py \
  tests/test_main_import.py \
  tests/test_main.py \
  tests/test_accessibility.py
```

`python_bridge.py` executa código Python com as permissões do usuário. Ele não é exposto pela API HTTP; não o use com código não confiável.

## Remoção

Feche a janela do navegador ou interrompa o processo no terminal. Em seguida, a partir do diretório do projeto:

```bash
.venv/bin/python -m pip uninstall ai-browser
rm -rf .venv
unset AI_BROWSER_API_TOKEN
```

Se quiser remover também os arquivos clonados, apague apenas o diretório específico onde o repositório foi clonado. A remoção do ambiente virtual não apaga o token de outros lugares onde você possa tê-lo configurado.

## Pacotes Debian e executáveis

`package_mint.sh` e `install_deb.sh` são scripts legados e não fazem parte do caminho de instalação recomendado. Eles podem remover diretórios de build e usar `sudo` para instalar dependências ou pacotes. Não os execute sem revisar e aprovar cada efeito no seu sistema.

## Solução de problemas

- **`AI_BROWSER_API_TOKEN` ausente ou curto:** gere um novo com `python3 -c 'import secrets; print(secrets.token_urlsafe(32))'` e exporte-o no terminal.
- **PyQt6 não encontrado:** execute `bash start.sh`; o script instala as dependências no `.venv`.
- **A janela não abre:** confirme que a sessão X11/Wayland está disponível e que `DISPLAY` ou `WAYLAND_DISPLAY` está definido.
- **Porta 8080 ocupada:** encerre a outra aplicação local ou altere `port` na criação de `AIAutomationServer` em `main.py`.
