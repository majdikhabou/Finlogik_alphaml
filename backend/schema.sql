-- ============================================================
-- BASE DE DONNÉES ALPHAML - XAMPP / PHPMYADMIN / MYSQL
-- ============================================================

CREATE DATABASE IF NOT EXISTS `alphaml` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `alphaml`;

-- 1. TABLE USERS
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(100) NOT NULL UNIQUE,
    `email` VARCHAR(255) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_users_username` (`username`),
    INDEX `idx_users_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. TABLE PREDICTIONS
CREATE TABLE IF NOT EXISTS `predictions` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `ticker` VARCHAR(20) NOT NULL,
    `prediction` VARCHAR(20) NOT NULL,
    `confidence` FLOAT NOT NULL,
    `price` FLOAT NOT NULL,
    `horizon` INT NOT NULL DEFAULT 5,
    `model_name` VARCHAR(50) NOT NULL DEFAULT 'LightGBM',
    `prediction_date` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_predictions_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
    INDEX `idx_predictions_user_created` (`user_id`, `created_at`),
    INDEX `idx_predictions_ticker` (`ticker`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. TABLE COMPARAISONS
CREATE TABLE IF NOT EXISTS `comparisons` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `stocks` JSON NOT NULL,
    `comparison_result` JSON NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_comparisons_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
    INDEX `idx_comparisons_user_created` (`user_id`, `created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
