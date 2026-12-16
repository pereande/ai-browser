# Instalação do AI-Browser

## Opção 1: Instalação Rápida (Recomendado)

```bash
cd /path/to/ai-browser

# Instalar dependências (usar venv para evitar conflito de versões)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Ou usar o script de inicialização
chmod +x start.sh
./start.sh
```

## Opção 2: Usar Pacotes do Sistema (Ubuntu/Debian/Mint)

Para evitar conflitos de versão entre PyQt6 pip e bibliotecas do sistema:

```bash
sudo apt-get install python3-pyqt6 python3-pyqt6.qtwebengine
```

Depois, execute diretamente:
```bash
python3 main.py
```

## Opção 3: Gerar Executável para Linux Mint

```bash
# Tornar executável
chmod +x package_mint.sh

# Gerar o executável
./package_mint.sh

# O resultado estará em dist/
```

### Usar o executável gerado:

```bash
# Instalar o executável
cd dist
sudo ./install.sh

# Ou copiar manualmente
sudo cp bin/ai-browser /usr/local/bin/
```

## Opção 4: Pacote DEB (Debian/Ubuntu/Mint)

```bash
chmod +x install_deb.sh
./install_deb.sh

# Instalar o .deb gerado
sudo dpkg -i ai-browser_0.1.0_amd64.deb
sudo apt-get install -f  # Corrigir dependências
```

## Opção 5: Instalação como Pacote Python

```bash
pip install .
# Ou
pip install -e .
```

## Verificando a Instalação

```bash
# Verificar se está instalado
which ai-browser

# Ver versão
ai-browser --version

# Iniciar
ai-browser
```

## Dependências Necessárias

### PyQt6/Qt

Para instalação via pip (recomendado usar venv):
```bash
pip install PyQt6 PyQt6-WebEngine
```

Para instalação via apt (Ubuntu/Debian/Mint):
```bash
sudo apt-get install python3-pyqt6 python3-pyqt6.qtwebengine
```

### Sistema (Mint/Ubuntu) - Para desenvolvimento

```bash
sudo apt-get install qt6-base-dev qt6-webengine-dev
```

## Solução de Problemas

### Problema: "No module named PyQt6" ou "undefined symbol"
Isso ocorre quando há conflito entre versão pip e bibliotecas do sistema.

**Solução 1: Use o venv (recomendado)**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./start.sh
```

**Solução 2: Use pacotes do sistema**
```bash
sudo apt-get install python3-pyqt6 python3-pyqt6.qtwebengine
python3 main.py
```

### Problema: Browser não abre
Verifique se tem permissões X11:
```bash
echo $DISPLAY
```

### Problema: Porta 8080 ocupada
Mude a porta em `main.py`:
```python
server = AIAutomationServer(browser_window, port=8081)
```

## Remoção/Desinstalação

### Remoção rápida (pip):
```bash
pip uninstall ai-browser
# Ou manualmente
rm -rf /path/to/ai-browser
```

### Remoção do executável:
```bash
# Parar processo (se estiver rodando)
pkill -f ai-browser

# Remover o executável
sudo rm /usr/local/bin/ai-browser

# Remover desktop entry (se criado)
rm ~/.local/share/applications/ai-browser.desktop
```

### Remoção do pacote DEB:
```bash
sudo dpkg -r ai-browser
# Ou
sudo apt-get remove ai-browser
```

### Remoção do pacote PyInstaller:
```bash
# Remover diretório dist
rm -rf dist/
rm -rf build/

# Remover spec file
rm ai-browser.spec
```

### Limpeza completa:
```bash
# Remover diretório completo
rm -rf /path/to/ai-browser

# Limpar caches Python
pip cache purge
```