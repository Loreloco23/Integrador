CREATE TABLE passos (
 id INT AUTO_INCREMENT PRIMARY KEY,
 tarefa_id INT NOT NULL,
 texto TEXT NOT NULL,
 concluido BOOLEAN NOT NULL DEFAULT FALSE,
 ordem INT NOT NULL DEFAULT 1,
 CONSTRAINT fk_passos_tarefa
 FOREIGN KEY (tarefa_id)
 REFERENCES tarefas(id)
Roteiro completo de programação - SENAC
Jovem Programador | Projeto Integrador com Python + MySQL | Página 9
 ON DELETE CASCADE
);