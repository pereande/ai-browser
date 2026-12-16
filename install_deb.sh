#!/bin/bash
# Script de instalação alternativo para Linux Mint/Ubuntu
# Cria um .deb básico

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="/tmp/ai-browser-build"

echo "=========================================="
echo "AI-Browser - Debian/Ubuntu Package Builder"
echo "=========================================="

# Verificar dependências
if ! command -v dpkg-deb &> /dev/null; then
    echo "Instalando ferramentas de build..."
    sudo apt-get update
    sudo apt-get install -y dpkg-dev debhelper python3-pyinstaller 2>/dev/null || true
fi

# Limpar build anterior
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}/ai-browser_0.1.0/usr/bin"
mkdir -p "${BUILD_DIR}/ai-browser_0.1.0/usr/share/applications"
mkdir -p "${BUILD_DIR}/ai-browser_0.1.0/usr/share/ai-browser"
mkdir -p "${BUILD_DIR}/ai-browser_0.1.0/DEBIAN"

# Copiar arquivos
echo "Preparando arquivos..."

# Criar script de launch
cat > "${BUILD_DIR}/ai-browser_0.1.0/usr/bin/ai-browser" << 'WRAPPER'
#!/bin/bash
SCRIPT_DIR="/usr/share/ai-browser"

# Criar wrapper para o binário PyInstaller
if [ -f "${SCRIPT_DIR}/run" ]; then
    exec "${SCRIPT_DIR}/run" "$@"
else
    # Fallback para instalação via pip
    exec python3 "${SCRIPT_DIR}/main.py" "$@"
fi
WRAPPER

chmod +x "${BUILD_DIR}/ai-browser_0.1.0/usr/bin/ai-browser"

# Copiar código Python (fallback)
cp -r "${SCRIPT_DIR}"/*.py "${BUILD_DIR}/ai-browser_0.1.0/usr/share/ai-browser/"
cp -r "${SCRIPT_DIR}/ai_browser" "${BUILD_DIR}/ai-browser_0.1.0/usr/share/ai-browser/"

# Criar desktop entry
cat > "${BUILD_DIR}/ai-browser_0.1.0/usr/share/applications/ai-browser.desktop" << 'DESKTOP'
[Desktop Entry]
Name=AI-Browser
Comment=Navegador AI-First para automação por IA
GenericName=Web Browser
Exec=ai-browser %u
Icon=applications-internet
Terminal=false
Type=Application
Categories=Network;WebBrowser;
StartupNotify=true
Keywords=web;browser;ai;automation;accessibility;no-screenshot;
MIMEType=text/html;application/xhtml+xml;application/vnd.mozilla.xul+xml;x-scheme-handler/http;x-scheme-handler/https;
DESKTOP

# Criar controle do pacote
cat > "${BUILD_DIR}/ai-browser_0.1.0/DEBIAN/control" << 'CONTROL'
Package: ai-browser
Version: 0.1.0
Section: web
Priority: optional
Architecture: all
Depends: python3, python3-pyqt6, python3-pyqt6.qtwebengine, python3-aiohttp, python3-bs4
Maintainer: AI-Browser Team
Description: AI-First Web Browser
 AI-First Web Browser for Linux, designed for AI automation without screenshots.
 Uses accessibility APIs for DOM interaction instead of visual navigation.
CONTROL

# Criar diretório de logs
mkdir -p "${BUILD_DIR}/ai-browser_0.1.0/var/log/ai-browser"

# Build .deb
echo "Criando pacote .deb..."
dpkg-deb --build "${BUILD_DIR}/ai-browser_0.1.0" "${SCRIPT_DIR}/ai-browser_0.1.0_amd64.deb"

echo ""
echo "=========================================="
echo "Pacote criado: ${SCRIPT_DIR}/ai-browser_0.1.0_amd64.deb"
echo ""
echo "Para instalar:"
echo "  sudo dpkg -i ai-browser_0.1.0_amd64.deb"
echo "  sudo apt-get install -f  # Corrigir dependências"
echo "=========================================="