# Instalação do AI-Browser

## Opção 1: Instalação Rápida (Recomendado)

```bash
cd /path/to/ai-browser

# Instalar dependências
pip install -r requirements.txt

# Ou usar o script de inicialização
chmod +x start.sh
./start.sh
```

## Opção 2: Gerar Executável para Linux Mint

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

## Opção 3: Pacote DEB (Debian/Ubuntu/Mint)

```bash
chmod +x install_deb.sh
./install_deb.sh

# Instalar o .deb gerado
sudo dpkg -i ai-browser_0.1.0_amd64.deb
sudo apt-get install -f  # Corrigir dependências
```

## Opção 4: Instalação como Pacote Python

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

### PyQt5/Qt (via pip)
- PyQt5
- PyQtWebEngine

### Sistema (Mint/Ubuntu)
```bash
sudo apt-get install python3-pyqt5 python3-pyqt5-webengine
```

## Solução de Problemas

### Problema: "No module named PyQt6"
```bash
pip install PyQt6 PyQt6-WebEngine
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