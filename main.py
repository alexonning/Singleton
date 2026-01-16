"""
Ponto de entrada principal da aplicação de automação.
"""
import sys
import os
from pathlib import Path

# Adiciona o diretório raiz ao path para permitir imports
sys.path.insert(0, str(Path(__file__).parent))

from src.automation import run_automation


def main():
    """
    Função principal que inicia a aplicação.
    """
    try:
        # Cria diretório de logs se não existir
        logs_dir = Path(__file__).parent / 'logs'
        logs_dir.mkdir(exist_ok=True)
        
        # Executa a automação
        run_automation()
        
        # Retorna código de sucesso
        return 0
        
    except KeyboardInterrupt:
        print("\n⚠ Automação interrompida pelo usuário")
        return 130
        
    except Exception as e:
        print(f"\n✗ Erro fatal: {str(e)}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
