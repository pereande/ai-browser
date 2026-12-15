#!/bin/bash
# Script para gerar executável para Linux Mint
# Requer: PyInstaller

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIST_DIR="${SCRIPT_DIR}/dist"

echo "=========================================="
echo "AI-Browser - Linux Mint Executable Builder"
echo "=========================================="

# Verificar dependências
if ! command -v pyinstaller &> /dev/null; then
    echo "Instalando PyInstaller..."
    pip install pyinstaller
fi

# Verificar se há um diretório virtual
if [ ! -d "${SCRIPT_DIR}/.venv" ]; then
    echo "Criando ambiente virtual..."
    python3 -m venv "${SCRIPT_DIR}/.venv"
fi

source "${SCRIPT_DIR}/.venv/bin/activate"

# Instalar dependências
pip install -q -r "${SCRIPT_DIR}/requirements.txt"
pip install -q pyinstaller

# Limpar builds anteriores
rm -rf "${SCRIPT_DIR}/build"
rm -rf "${DIST_DIR}"
rm -f "${SCRIPT_DIR}/ai-browser.spec"

# Gerar spec file personalizado
cat > "${SCRIPT_DIR}/ai-browser.spec" << 'SPECEOF'
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['run.py'],
    pathex=['/home/user/ai-browser'],
    binaries=[],
    datas=[
        ('accessibility.py', '.'),
        ('python_bridge.py', '.'),
    ],
    hiddenimports=[
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtWidgets',
        'PyQt6.QtWebEngineWidgets',
        'PyQt6.QtWebEngineCore',
        'PyQt6.QtNetwork',
        'aiohttp',
        'bs4',
        'lxml',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'unittest',
        'email',
        'http',
        'urllib',
        'xml',
        'pydoc_data',
        'test',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.datas,
    [],
    name='ai-browser',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
SPECEOF

# Build
echo "Gerando executável..."
pyinstaller --noconfirm --name ai-browser run.py

# Criar script de lançamento no sistema
echo "Configurando integração com sistema..."

# Criar diretório de binários
BIN_DIR="${DIST_DIR}/ai-browser/bin"
mkdir -p "${BIN_DIR}"

# Copiar executável
if [ -f "${DIST_DIR}/ai-browser" ]; then
    cp "${DIST_DIR}/ai-browser" "${BIN_DIR}/"
    chmod +x "${BIN_DIR}/ai-browser"
fi

# Criar ícone e desktop entry
DESKTOP_FILE="${DIST_DIR}/ai-browser.desktop"
cat > "${DESKTOP_FILE}" << 'DESKTOPEOF'
[Desktop Entry]
Name=AI-Browser
Comment=Navegador AI-First para automação sem screenshots
Exec=/usr/local/bin/ai-browser
Icon=applications-internet
Terminal=false
Type=Application
Categories=Network;WebBrowser;
StartupNotify=true
Keywords=web;browser;ai;automation;accessibility;
DESKTOPEOF

# Criar script de instalação simples
INSTALL_SCRIPT="${DIST_DIR}/install.sh"
cat > "${INSTALL_SCRIPT}" << 'INSTALLEOF'
#!/bin/bash
# Script de instalação rápida
sudo cp bin/ai-browser /usr/local/bin/
sudo chmod +x /usr/local/bin/ai-browser
cp ai-browser.desktop ~/.local/share/applications/ 2>/dev/null || true
echo "Instalação concluída! Execute 'ai-browser' no terminal."
INSTALLEOF

chmod +x "${INSTALL_SCRIPT}"

echo ""
echo "=========================================="
echo "Build concluído!"
echo "Arquivos em: ${DIST_DIR}"
echo ""
echo "Para instalar:"
echo "  cd ${DIST_DIR}"
echo "  sudo ./install.sh"
echo "=========================================="