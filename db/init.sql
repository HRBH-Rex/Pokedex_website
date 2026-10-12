CREATE DATABASE User_Details;
USE User_Details;

CREATE TABLE Users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    Username VARCHAR(20) NOT NULL,
    Email VARCHAR(50) NOT NULL,
    Password VARCHAR(50) NOT NULL,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO Users(Username, Email, Password)
VALUES ("Hannibal_Bates", "Hannibalb8s@Gmail.com", "password123");


CREATE TABLE Profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    User_id INT(255),
    Nickname VARCHAR(50),
    Games_Library VARCHAR(255),
    Dark_Mode BOOL,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO Profiles(User_id, Nickname, Games_Library, Dark_Mode)
VALUES ("1", "Hannibal8s", "monster_hunter, elden_ring, Minecraft", "1");