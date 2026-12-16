# AI-First Browser for Linux

A browser designed for AI-powered web automation without visual screenshots. Uses accessibility APIs for DOM interaction instead of visual navigation.

## Features

- **Visual-free navigation**: No screenshots needed - uses ARIA tree and DOM structure
- **Programmatic click**: Click elements by accessibility ID or attributes
- **Full web access**: Navigate to any URL
- **Python execution**: Run Python code in the browser context
- **HTTP API**: Control via REST endpoints
- **WebSocket support**: Real-time interaction
- **🎨 Configurações visuais**: Interface gráfica para gerenciar token da API

## Quick Start

```bash
# Install dependencies
pip install PyQt6 PyQt6-WebEngine aiohttp beautifulsoup4

# Run the browser
python main.py
```

Or use the launcher script:
```bash
chmod +x start.sh
./start.sh
```

### Configurações Gráficas

Clique no ícone **⚙️** na barra de ferramentas para:
- **Gerar um novo token de API** com um clique
- **Copiar o token para a área de transferência**
- **Visualizar informações de uso**

Para usar o token:
```bash
export AI_BROWSER_API_TOKEN="seu-token-aqui"
./start.sh
```

> 💡 O token é opcional! Sem token, o browser funciona normalmente.

### Modo API Headless (para testes e CI)

Para ambientes sem interface gráfica, um servidor API headless está disponível:

```bash
# Iniciar servidor API (não requer Qt WebEngine)
source .venv/bin/activate
python3 api_server.py
```

Ou usar o launcher:
```bash
python3 /tmp/api_server_test.py
```

## API Endpoints

The browser exposes a REST API on `http://localhost:8080`:

### GET /
HTML documentation page

### GET /snapshot
Get current page accessibility tree

```bash
curl http://localhost:8080/snapshot
```

Returns:
```json
{
  "title": "Page Title",
  "url": "https://example.com",
  "elements": { ... }
}
```

### POST /navigate
Navigate to a URL

```bash
curl -X POST http://localhost:8080/navigate \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### POST /click
Click an element by ID

```bash
curl -X POST http://localhost:8080/click \
  -H "Content-Type: application/json" \
  -d '{"elementId": "el-123"}'
```

### POST /fill
Fill a form field

```bash
curl -X POST http://localhost:8080/fill \
  -H "Content-Type: application/json" \
  -d '{"elementId": "el-456", "value": "Hello World"}'
```

### POST /evaluate
Execute JavaScript

```bash
curl -X POST http://localhost:8080/evaluate \
  -H "Content-Type: application/json" \
  -d '{"script": "document.title"}'
```

## Using with Claude

Example interaction:

1. **Get page snapshot:**
   ```
   GET /snapshot
   ```

2. **Read the tree** - Find element you want to click (e.g., link with id "el-15")

3. **Click the element:**
   ```
   POST /click {"elementId": "el-15"}
   ```

4. **Verify change:**
   ```
   GET /snapshot
   ```

## Architecture

```
┌──────────────────────────────────────────┐
│  Claude AI (via HTTP API)                │
├──────────────────────────────────────────┤
│  aiohttp Web Server (port 8080)          │
├──────────────────────────────────────────┤
│  Accessibility Tree Extraction             │
├──────────────────────────────────────────┤
│  PyQt6 WebEngine Browser (Qt)            │
├──────────────────────────────────────────┤
│  Python Execution Bridge                   │
└──────────────────────────────────────────┘
```

## Files

- `main.py` - Main browser with Qt WebEngine and HTTP server
- `ai_browser/accessibility.py` - DOM accessibility tree extraction
- `ai_browser/python_bridge.py` - Python execution integration
- `ai_browser/__init__.py` - Package initialization
- `requirements.txt` - Python dependencies
- `start.sh` - Launch script with venv support
- `tests/` - Unit tests for all modules

## Requirements

- Linux with X11 or Wayland
- Python 3.8+
- Qt 6.4+ (installed via pip)

## Installation

See [INSTALL.md](INSTALL.md) for detailed installation instructions.

## Removal/Uninstall

```bash
# Remove installed package
pip uninstall ai-browser

# Remove executable (if installed via package_mint.sh)
sudo rm /usr/local/bin/ai-browser

# Remove desktop entry
rm ~/.local/share/applications/ai-browser.desktop
```

## Development

```bash
# Clone and setup
git clone https://github.com/pereande/ai-browser.git
cd ai-browser
pip install -r requirements.txt

# Run tests
pytest -v

# Run
python run.py
```

## License

MIT License

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md)