# Contribuindo com AI-Browser

## Desenvolvimento Local

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/ai-browser.git
cd ai-browser

# Criar ambiente virtual
python3 -m venv .venv
source .venv/bin/activate

# Instalar dependências de desenvolvimento
pip install -r requirements.txt
pip install pytest pytest-asyncio

# Executar testes
pytest -v

# Executar o browser
python run.py
```

## Estrutura de Arquivos

```
ai-browser/
├── src/                    # Código fonte (se usar src layout)
├── tests/                  # Testes unitários
├── examples/               # Exemplos de uso
├── docs/                   # Documentação adicional
├── main.py                 # Entry point principal
├── accessibility.py        # Acessibilidade DOM
├── python_bridge.py        # Bridge Python
├── requirements.txt        # Dependências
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