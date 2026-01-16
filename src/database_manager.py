"""
Módulo de gerenciamento de banco de dados.
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Optional, Dict, Any, List
from src.config_manager import ConfigManager
from src.vault_manager import VaultManager


class DatabaseManager:
    """
    Classe Singleton para gerenciar conexões e operações no banco de dados.
    """
    _instance: Optional['DatabaseManager'] = None
    _connection: Optional[Any] = None
    
    def __new__(cls) -> 'DatabaseManager':
        """
        Implementação do padrão Singleton.
        """
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        Inicializa o gerenciador do banco de dados.
        """
        pass
    
    def connect(self) -> None:
        """
        Estabelece conexão com o banco de dados usando credenciais do Vault.
        """
        if self._connection is not None and not self._connection.closed:
            print("✓ Conexão com banco de dados já estabelecida")
            return
        
        try:
            config = ConfigManager()
            vault = VaultManager()
            
            # Obtém configurações do banco
            db_config = config.get_database_config()
            
            # Obtém credenciais do Vault
            credentials = vault.get_database_credentials()
            
            # Cria conexão
            self._connection = psycopg2.connect(
                host=db_config.get('host'),
                port=db_config.get('port'),
                database=db_config.get('database_name'),
                user=credentials.get('username'),
                password=credentials.get('password'),
                cursor_factory=RealDictCursor
            )
            
            print("✓ Conectado ao banco de dados com sucesso")
            
        except Exception as e:
            raise ConnectionError(f"Erro ao conectar ao banco de dados: {str(e)}")
    
    def disconnect(self) -> None:
        """
        Fecha a conexão com o banco de dados.
        """
        if self._connection and not self._connection.closed:
            self._connection.close()
            print("✓ Desconectado do banco de dados")
    
    def get_rotina(self) -> Optional[Dict[str, Any]]:
        """
        Busca o registro da rotina configurada no application.yaml.
        
        Returns:
            Dicionário com os dados da rotina ou None
        """
        config = ConfigManager()
        rotina_config = config.get_rotina_config()
        
        rotina_id = rotina_config.get('rotina_id')
        tabela = rotina_config.get('tabela', 'rotinas')
        
        if not rotina_id:
            raise ValueError("ID da rotina não configurado")
        
        try:
            self.connect()
            
            with self._connection.cursor() as cursor:
                query = f"SELECT * FROM {tabela} WHERE id = %s"
                cursor.execute(query, (rotina_id,))
                rotina = cursor.fetchone()
                
                if rotina:
                    print(f"✓ Rotina ID {rotina_id} carregada com sucesso")
                    return dict(rotina)
                else:
                    print(f"⚠ Rotina ID {rotina_id} não encontrada")
                    return None
                    
        except Exception as e:
            raise RuntimeError(f"Erro ao buscar rotina: {str(e)}")
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """
        Executa uma query SELECT e retorna os resultados.
        
        Args:
            query: Query SQL a ser executada
            params: Parâmetros da query
            
        Returns:
            Lista de dicionários com os resultados
        """
        try:
            self.connect()
            
            with self._connection.cursor() as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
                
        except Exception as e:
            raise RuntimeError(f"Erro ao executar query: {str(e)}")
    
    def execute_command(self, command: str, params: tuple = None) -> int:
        """
        Executa um comando SQL (INSERT, UPDATE, DELETE) e retorna o número de linhas afetadas.
        
        Args:
            command: Comando SQL a ser executado
            params: Parâmetros do comando
            
        Returns:
            Número de linhas afetadas
        """
        try:
            self.connect()
            
            with self._connection.cursor() as cursor:
                cursor.execute(command, params)
                self._connection.commit()
                return cursor.rowcount
                
        except Exception as e:
            self._connection.rollback()
            raise RuntimeError(f"Erro ao executar comando: {str(e)}")
    
    def __repr__(self) -> str:
        connected = self._connection is not None and not self._connection.closed
        return f"<DatabaseManager(connected={connected})>"
    
    def __del__(self):
        """
        Garante que a conexão seja fechada ao destruir o objeto.
        """
        self.disconnect()
