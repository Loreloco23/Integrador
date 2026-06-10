import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def obter_conexao():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "integrador")
    )

def salvar_dados(dados):
    conexao = obter_conexao()
    cursor = conexao.cursor()

    try:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        cursor.execute("TRUNCATE TABLE passos;")
        cursor.execute("TRUNCATE TABLE tarefas;")
        cursor.execute("TRUNCATE TABLE usuarios;")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

        for nome, info in dados.items():
            estilo = info["preferencias"]["estilo_instrucao"]
            telefone = info["preferencias"].get("telefone", "")

            cursor.execute("""
                INSERT INTO usuarios (nome, estilo_instrucao, telefone) 
                VALUES (%s, %s, %s)
            """, (nome, estilo, telefone))
            
            usuario_id = cursor.lastrowid

            # Salva as tarefas diárias
            for t in info["tarefas_diarias"]:
                cursor.execute("""
                    INSERT INTO tarefas (usuario_id, tipo, titulo, concluida, dificuldade) 
                    VALUES (%s, 'tarefas_diarias', %s, %s, %s)
                """, (usuario_id, t["titulo"], 1 if t["concluida"] else 0, t.get("dificuldade", "facil")))
                
                # Se for difícil e tiver passos salvos
                t_id = cursor.lastrowid
                for p in t.get("passos", []):
                    cursor.execute("INSERT INTO passos (usuario_id, descricao) VALUES (%s, %s)", (usuario_id, p["texto"]))

            # Salva as tarefas educacionais
            for t in info["tarefas_educacionais"]:
                cursor.execute("""
                    INSERT INTO tarefas (usuario_id, tipo, titulo, concluida, dificuldade) 
                    VALUES (%s, 'tarefas_educacionais', %s, %s, %s)
                """, (usuario_id, t["titulo"], 1 if t["concluida"] else 0, t.get("dificuldade", "facil")))
                
                t_id = cursor.lastrowid
                for p in t.get("passos", []):
                    cursor.execute("INSERT INTO passos (usuario_id, descricao) VALUES (%s, %s)", (usuario_id, p["texto"]))

        conexao.commit()
    except Exception as e:
        print(f"Erro ao salvar dados no MySQL: {e}")
    finally:
        cursor.close()
        conexao.close()

def carregar_dados():
    dados = {}
    conexao = obter_conexao()
    cursor = conexao.cursor(dictionary=True)

    try:
        cursor.execute("SELECT id, nome, estilo_instrucao, telefone FROM usuarios")
        usuarios = cursor.fetchall()

        for usu in usuarios:
            nome = usu["nome"]
            dados[nome] = {
                "preferencias": {
                    "estilo_instrucao": usu["estilo_instrucao"],
                    "telefone": usu.get("telefone", "") or ""
                },
                "tarefas_diarias": [],
                "tarefas_educacionais": []
            }

            cursor.execute("SELECT id, titulo, concluida, tipo, dificuldade FROM tarefas WHERE usuario_id = %s", (usu["id"],))
            tarefas = cursor.fetchall()

            for t in tarefas:
                # Busca subtarefas/passos se houver
                passos_lista = []
                cursor.execute("SELECT descricao FROM passos WHERE usuario_id = %s", (usu["id"],))
                passos_bd = cursor.fetchall()
                for p in passos_bd:
                    passos_lista.append({"texto": p["descricao"]})

                item = {
                    "titulo": t["titulo"], 
                    "concluida": bool(t["concluida"]), 
                    "dificuldade": t["dificuldade"],
                    "passos": passos_lista
                }
                
                if t["tipo"] == 'tarefas_diarias':
                    dados[nome]["tarefas_diarias"].append(item)
                else:
                    dados[nome]["tarefas_educacionais"].append(item)
    except Exception as e:
        print(f"Erro ao carregar dados do MySQL: {e}")
    finally:
        cursor.close()
        conexao.close()

    return dados