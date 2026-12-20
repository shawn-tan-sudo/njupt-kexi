CREATE DATABASE IF NOT EXISTS njupt_kexi CHARACTER SET utf8mb4;
USE njupt_kexi;

CREATE TABLE building (
    id TINYINT UNSIGNED PRIMARY KEY,
    name VARCHAR(20) NOT NULL UNIQUE,
    zone ENUM('教学楼','学科楼','图书馆') NOT NULL
) ENGINE=InnoDB;

CREATE TABLE walk (
    a TINYINT UNSIGNED NOT NULL,
    b TINYINT UNSIGNED NOT NULL,
    mins TINYINT UNSIGNED NOT NULL,
    PRIMARY KEY (a,b),
    CHECK ((a=b AND mins=0) OR (a<b AND mins>0)),
    FOREIGN KEY (a) REFERENCES building(id),
    FOREIGN KEY (b) REFERENCES building(id)
) ENGINE=InnoDB;

CREATE TABLE room (
    id SMALLINT UNSIGNED PRIMARY KEY,
    building_id TINYINT UNSIGNED NOT NULL,
    area VARCHAR(30) NOT NULL DEFAULT '',
    extra TINYINT UNSIGNED NOT NULL,
    power BOOLEAN NOT NULL CHECK (power IN (0,1)),
    tip VARCHAR(50) NOT NULL,
    UNIQUE (building_id,area),
    FOREIGN KEY (building_id) REFERENCES building(id)
) ENGINE=InnoDB;

CREATE TABLE report (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    room_id SMALLINT UNSIGNED NOT NULL,
    owner CHAR(32) NOT NULL,
    seats TINYINT NOT NULL CHECK (seats BETWEEN 0 AND 2),
    note VARCHAR(40) NOT NULL DEFAULT '',
    seen DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    UNIQUE (room_id, owner),
    INDEX recent (room_id, seen, id),
    FOREIGN KEY (room_id) REFERENCES room(id)
) ENGINE=InnoDB;

CREATE VIEW spot AS
SELECT r.*, b.zone, IF(r.area='',b.name,r.area) AS name
FROM room r JOIN building b ON r.building_id=b.id;
