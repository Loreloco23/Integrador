import os
import sys

# 1. Mapeamento de Diretório: Descobre onde o main.py está e avisa o Python para buscar os pacotes lá
raiz_do_projeto = os.path.dirname(os.path.abspath(__file__))
if raiz_do_projeto not in sys.path:
    sys.path.insert(0, raiz_do_projeto)

# 2. Seus imports originais do projeto pronto (agora eles vão funcionar)
from data.data_manager import carregar_dados
from ui.menus import criar_usuario_menu, painel_principal_menu
from ui.utils import exibir_cabecalho

def executar_sistema():
    while True:
        dados = carregar_dados()
        exibir_cabecalho("SISTEMA DE APOIO AO ESTUDANTE - TEA")
        print("1. Entrar com perfil existente")
        print("2. Criar novo perfil do estudante")
        print("3. Encerrar")
        
        opcao = input("\nEscolha uma opção: ").strip()
        
        if opcao == "1":
            if not dados:
                input("\nNenhum perfil salvo. Crie um primeiro! (Enter)")
                continue
            print("\nPerfis:")
            for u in dados: 
                print(f"- {u}")
            nome = input("\nNome do perfil: ").strip()
            if nome in dados:
                painel_principal_menu(dados, nome)
            else:
                input("\nPerfil não encontrado! (Enter)")
        elif opcao == "2":
            criar_usuario_menu(dados)
        elif opcao == "3":
            print("\nAté logo!, bons estudos!")
            break

if __name__ == "__main__":
    executar_sistema()