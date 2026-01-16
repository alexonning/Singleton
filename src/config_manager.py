"""
Módulo de gerenciamento de configurações usando padrão Singleton.
"""
import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigManager:
    """
    Classe Singleton para gerenciar as configurações da aplicação.
    Garante que apenas uma instância do gerenciador de configurações exista.
    """
    _instance: Optional['ConfigManager'] = None
    _config: Optional[Dict[str, Any]] = None
    
    def __new__(cls) -> 'ConfigManager':
        """
        Implementação do padrão Singleton.
        Retorna sempre a mesma instância da classe.
        """
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        Inicializa o gerenciador de configurações.
        Carrega o arquivo YAML apenas na primeira instanciação.
        """
        if self._config is None:
            self._load_config()
    
    def _load_config(self) -> None:
        """
        Carrega o arquivo de configuração application.yaml.
        """
        try:
            # Determina o caminho do arquivo de configuração
            config_path = Path(__file__).parent.parent / 'config' / 'application.yaml'
            
            if not config_path.exists():
                raise FileNotFoundError(f"Arquivo de configuração não encontrado: {config_path}")
            
            # Carrega o arquivo YAML
            with open(config_path, 'r', encoding='utf-8') as file:
                self._config = yaml.safe_load(file)
            
            print(f"✓ Configurações carregadas com sucesso de: {config_path}")
            
        except Exception as e:
            raise RuntimeError(f"Erro ao carregar configurações: {str(e)}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Retorna o valor de uma configuração usando notação de ponto.
        
        Args:
            key: Chave da configuração (ex: 'database.host')
            default: Valor padrão caso a chave não exista
            
        Returns:
            Valor da configuração ou default
        """
        if self._config is None:
            return default
        
        # Navega pela estrutura aninhada usando notação de ponto
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            
            if value is None:
                return default
        
        return value
    
    def get_database_config(self) -> Dict[str, Any]:
        """
        Retorna todas as configurações do banco de dados.
        """
        return self.get('database', {})
    
    def get_vault_config(self) -> Dict[str, Any]:
        """
        Retorna todas as configurações do Vault.
        """
        return self.get('vault', {})
    
    def get_rotina_config(self) -> Dict[str, Any]:
        """
        Retorna todas as configurações da rotina.
        """
        return self.get('rotina', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """
        Retorna todas as configurações de logging.
        """
        return self.get('logging', {})
    
    def get_automation_config(self) -> Dict[str, Any]:
        """
        Retorna todas as configurações de automação.
        """
        return self.get('automation', {})
    
    def reload(self) -> None:
        """
        Recarrega as configurações do arquivo YAML.
        """
        self._config = None
        self._load_config()
    
    def __repr__(self) -> str:
        return f"<ConfigManager(loaded={self._config is not None})>"
