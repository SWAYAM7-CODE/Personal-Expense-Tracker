CREATE DATABASE IF NOT EXISTS expense_tracker CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE expense_tracker;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL
);
CREATE TABLE categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(60) NOT NULL UNIQUE,
  transaction_type VARCHAR(10) NOT NULL
);
CREATE TABLE transactions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  category VARCHAR(60) NOT NULL,
  description VARCHAR(255) NOT NULL DEFAULT '',
  date DATE NOT NULL,
  transaction_type VARCHAR(10) NOT NULL,
  INDEX idx_transactions_user_date (user_id, date),
  CONSTRAINT fk_transaction_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

INSERT IGNORE INTO categories (name, transaction_type) VALUES
('Salary','income'), ('Freelancing','income'), ('Business','income'), ('Investments','income'), ('Other income','income'),
('Food','expense'), ('Transportation','expense'), ('Shopping','expense'), ('Education','expense'), ('Entertainment','expense'),
('Healthcare','expense'), ('Bills','expense'), ('Others','expense');
