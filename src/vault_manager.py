"""
Módulo de integração com HashiCorp Vault para gerenciamento de credenciais.
"""
import hvac
from typing import Optional, Dict, Any
from src.config_manager import ConfigManager


class VaultManager:
    """
    Classe Singleton para gerenciar a integração com o Vault.
    """
    _instance: Optional['VaultManager'] = None
    _client: Optional[hvac.Client] = None
    
    def __new__(cls) -> 'VaultManager':
        """
        Implementação do padrão Singleton.
        """
        if cls._instance is None:
            cls._instance = super(VaultManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        Inicializa o gerenciador do Vault.
        """
        if self._client is None:
            self._initialize_client()
    
    def _initialize_client(self) -> None:
        """
        Inicializa o cliente do Vault com as configurações.
        """
        config = ConfigManager()
        vault_config = config.get_vault_config()
        
        vault_url = vault_config.get('url')
        
        if not vault_url:
            raise ValueError("URL do Vault não configurada")
        
        # Inicializa o cliente
        self._client = hvac.Client(url=vault_url)
        
        # Autentica com o token
        # Em produção, o token deve vir de uma variável de ambiente
        # ou ser obtido de forma mais segura
        token = self._get_vault_token(vault_config)
        
        if token:
            self._client.token = token
            
            if self._client.is_authenticated():
                print("✓ Conectado ao Vault com sucesso")
            else:
                raise ConnectionError("Falha na autenticação com o Vault")
        else:
            print("⚠ Vault inicializado sem autenticação. Configure o token.")
    
    def _get_vault_token(self, vault_config: Dict[str, Any]) -> Optional[str]:
        """
        Obtém o token do Vault de uma variável de ambiente.
        
        Args:
            vault_config: Configurações do Vault
            
        Returns:
            Token do Vault ou None
        """
        import os
        
        # Tenta obter o token da variável de ambiente
        token = os.getenv('VAULT_TOKEN')
        
        if not token:
            print("⚠ Variável de ambiente VAULT_TOKEN não encontrada")
        
        return token
    
    def get_secret(self, secret_name: str) -> Optional[str]:
        """
        Obtém um secret do Vault pelo nome.
        
        Args:
            secret_name: Nome do secret no Vault
            
        Returns:
            Valor do secret ou None
        """
        if not self._client or not self._client.is_authenticated():
            raise ConnectionError("Cliente do Vault não autenticado")
        
        try:
            config = ConfigManager()
            secrets_path = config.get('vault.secrets_path', 'secret/data/automacao')
            
            # Lê o secret do Vault
            response = self._client.secrets.kv.v2.read_secret_version(
                path=f"{secrets_path}/{secret_name}"
            )
            
            # Extrai o valor do secret
            if response and 'data' in response and 'data' in response['data']:
                return response['data']['data'].get('value')
            
            return None
            
        except Exception as e:
            print(f"✗ Erro ao obter secret '{secret_name}': {str(e)}")
            return None
    
    def get_database_credentials(self) -> Dict[str, Optional[str]]:
        """
        Obtém as credenciais do banco de dados do Vault.
        
        Returns:
            Dicionário com username e password
        """
        config = ConfigManager()
        db_config = config.get_database_config()
        
        username_key = db_config.get('username_vault_key')
        password_key = db_config.get('password_vault_key')
        
        return {
            'username': self.get_secret(username_key) if username_key else None,
            'password': self.get_secret(password_key) if password_key else None
        }
    
    def __repr__(self) -> str:
        authenticated = self._client.is_authenticated() if self._client else False
        return f"<VaultManager(authenticated={authenticated})>"
