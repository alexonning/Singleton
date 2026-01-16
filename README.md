# Projeto de Automação - Padrão Singleton

Projeto principal de automação desenvolvido em Python utilizando o padrão de design Singleton para gerenciamento de configurações, banco de dados e integração com Vault.

## 📋 Estrutura do Projeto

```
Singleton/
│
├── config/
│   └── application.yaml          # Configurações da aplicação
│
├── src/
│   ├── __init__.py
│   ├── config_manager.py          # Gerenciador de configurações (Singleton)
│   ├── vault_manager.py           # Gerenciador do Vault (Singleton)
│   ├── database_manager.py        # Gerenciador de banco de dados (Singleton)
│   └── automation.py              # Arquivo principal de automação
│
├── logs/                          # Logs da aplicação (criado automaticamente)
│
├── main.py                        # Ponto de entrada da aplicação
├── requirements.txt               # Dependências do projeto
├── .env.example                   # Exemplo de variáveis de ambiente
└── README.md                      # Este arquivo
```

## 🚀 Configuração Inicial

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar Variáveis de Ambiente

Copie o arquivo `.env.example` para `.env` e configure suas variáveis:

```bash
cp .env.example .env
```

Edite o arquivo `.env` e adicione seu token do Vault:

```
VAULT_TOKEN=seu_token_do_vault_aqui
```

### 3. Configurar application.yaml

Edite o arquivo `config/application.yaml` e ajuste as configurações conforme seu ambiente:

- **database**: Configure host, porta, nome do banco e chaves do Vault para credenciais
- **vault**: Configure URL do Vault e caminho dos secrets
- **rotina**: Configure o ID da rotina que será executada
- **logging**: Configure nível e formato dos logs

### 4. Preparar o Banco de Dados

Crie a tabela de rotinas no seu banco de dados PostgreSQL:

```sql
CREATE TABLE rotinas (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    descricao TEXT,
    ativo BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Exemplo de inserção
INSERT INTO rotinas (nome, descricao) 
VALUES ('Rotina de Teste', 'Descrição da rotina de teste');
```

### 5. Configurar Secrets no Vault

Armazene as credenciais do banco de dados no Vault:

```bash
# Exemplo usando CLI do Vault
vault kv put secret/automacao/db_username value="seu_usuario"
vault kv put secret/automacao/db_password value="sua_senha"
```

## 🎯 Como Usar

### Executar a Automação

```bash
python main.py
```

### Desenvolver a Automação

A lógica da automação deve ser implementada no arquivo `src/automation.py`, dentro do método `execute()` da classe `AutomationRunner`.

#### Exemplo de Implementação:

```python
def execute(self) -> None:
    """
    Executa a automação principal.
    """
    try:
        # Acessar dados da rotina
        nome_rotina = self.rotina.get('nome')
        self.logger.info(f"Executando rotina: {nome_rotina}")
        
        # Acessar configurações
        timeout = self.config.get('automation.timeout_seconds')
        
        # Executar query no banco
        dados = self.database.execute_query(
            "SELECT * FROM tabela WHERE ativo = %s", 
            (True,)
        )
        
        # Obter secret do Vault
        api_key = self.vault.get_secret('api_key')
        
        # Sua lógica de automação aqui
        for item in dados:
            self.logger.info(f"Processando: {item}")
            # Processar item...
        
        self.logger.info("✓ Automação concluída")
        
    except Exception as e:
        self.logger.error(f"Erro: {str(e)}")
        raise
```

## 🏗️ Arquitetura - Padrão Singleton

O projeto utiliza o padrão Singleton em três componentes principais:

### ConfigManager
- Garante uma única instância para gerenciar configurações
- Carrega `application.yaml` apenas uma vez
- Fornece acesso centralizado às configurações

### VaultManager
- Gerencia conexão única com o Vault
- Autentica uma vez e reutiliza a conexão
- Fornece métodos para obter secrets

### DatabaseManager
- Mantém uma única conexão com o banco de dados
- Fornece métodos para queries e comandos SQL
- Gerencia transações de forma centralizada

## 📝 Funcionalidades

- ✅ Gerenciamento de configurações via YAML
- ✅ Integração com HashiCorp Vault para credenciais
- ✅ Conexão com PostgreSQL
- ✅ Busca automática de rotinas do banco
- ✅ Sistema de logging configurável
- ✅ Padrão Singleton para componentes principais
- ✅ Estrutura pronta para desenvolvimento de automações

## 🔒 Segurança

- Credenciais nunca são armazenadas em código
- Nomes das credenciais ficam no `application.yaml`
- Valores reais são obtidos do Vault em tempo de execução
- Token do Vault via variável de ambiente

## 📚 Recursos Disponíveis

### ConfigManager
```python
config = ConfigManager()
valor = config.get('chave.aninhada')
db_config = config.get_database_config()
```

### VaultManager
```python
vault = VaultManager()
senha = vault.get_secret('nome_do_secret')
credentials = vault.get_database_credentials()
```

### DatabaseManager
```python
db = DatabaseManager()
rotina = db.get_rotina()
resultados = db.execute_query("SELECT * FROM tabela")
linhas_afetadas = db.execute_command("UPDATE tabela SET campo = %s", (valor,))
```

## 🤝 Contribuindo

Para adicionar novas funcionalidades à automação:

1. Edite o método `execute()` em `src/automation.py`
2. Use os gerenciadores Singleton disponíveis (config, vault, database)
3. Adicione logs apropriados usando `self.logger`
4. Teste sua automação executando `python main.py`

## 📄 Licença

Este projeto é um template para automações internas.
