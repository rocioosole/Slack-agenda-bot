CREATE DATABASE IF NOT EXISTS slack_agenda;
USE slack_agenda;

CREATE TABLE IF NOT EXISTS eventos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    materia VARCHAR(100),
    tipo ENUM('Parcial', 'TP', 'Final'),
    fecha_hora DATETIME,
    usuario_id VARCHAR(50),
    avisado_48h BOOLEAN DEFAULT FALSE,
    avisado_24h BOOLEAN DEFAULT FALSE
);

