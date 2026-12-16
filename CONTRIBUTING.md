# Contribuindo com AI-Browser

## Desenvolvimento Local

```bash
# Clone o repositório
git clone https://github.com/pereande/ai-browser.git
cd ai-browser

# Criar ambiente virtual
python3 -m venv .venv

# Instalar dependências de desenvolvimento
.venv/bin/python -m pip install -e '.[dev]'

# Executar testes
.venv/bin/python -m pytest -v

# Iniciar o navegador (requer uma sessão gráfica)
bash start.sh
```

Na primeira execução, o aplicativo cria e armazena um token local automaticamente. `AI_BROWSER_API_TOKEN` só é necessário se você quiser migrar um token existente antes de criar a configuração.

## Estrutura de Arquivos

```
ai-browser/
├── tests/                  # Testes unitários
├── examples/               # Exemplos de uso
├── main.py                 # Entry point principal
├── ai_browser/             # Módulos Python do pacote
│   ├── accessibility.py    # Acessibilidade DOM
│   └── python_bridge.py    # Bridge Python
├── token_store.py          # Armazenamento local do token
├── requirements.txt        # Dependências
├── pyproject.toml          # Metadados e dependências do projeto
└── package_mint.sh         # Build para Mint
```

## Padrões de Código

- Siga o padrão PEP 8
- Use f-strings para formatação
- Adicione type hints
- Escreva docstrings para funções públicas
- Mantenha funções pequenas e focadas

## Fluxo de Pull Request

1. Crie uma branch (`git checkout -b feature/nome-da-feature`)
2. Faça commits com mensagens claras
3. Execute os testes (`pytest`)
4. Abra um Pull Request

## Reportar Issues

Use a aba Issues do GitHub para reportar:
- Bugs
- Recursos novos
- Problemas de instalação