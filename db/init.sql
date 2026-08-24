-- BlackBox Corp seed data. Passwords stored as unsalted MD5 on purpose,
-- so John/hashcat crack them quickly in the lab (that's the training point).
USE blackbox;

CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(64),
  password CHAR(32),          -- MD5 hex
  role VARCHAR(16) DEFAULT 'user',
  email VARCHAR(128),
  secret_note VARCHAR(256)
);

-- md5 values precomputed:
--   Bl4ckB0x2024 -> 6c448f95161641f3804a7df4dead3686   (admin)
--   password123  -> 482c811da5d5b4bc6d497ffa98491e38
--   Winter2024!  -> e185aee3477b7e777944ea1644a0b646   (reused on internal SSH box)
--   summer2023   -> 21ca4318f03e978629157d88ef647031
--   letmein      -> 0d107d09f5bbe40cade3de5c71e9e9b7
INSERT INTO users (username,password,role,email,secret_note) VALUES
 ('admin','6c448f95161641f3804a7df4dead3686','admin','admin@blackbox.local',
   'FLAG-07: BLACKBOX{id0r_let_me_read_your_profile}'),
 ('alice','482c811da5d5b4bc6d497ffa98491e38','user','alice@blackbox.local','n/a'),
 ('jdoe','e185aee3477b7e777944ea1644a0b646','user','jdoe@blackbox.local',
   'I reuse this password on the internal jump host. I know, I know.'),
 ('sara','21ca4318f03e978629157d88ef647031','user','sara@blackbox.local','n/a'),
 ('svc_report','0d107d09f5bbe40cade3de5c71e9e9b7','user','svc@blackbox.local','n/a');

CREATE TABLE products (id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(128), price DECIMAL(8,2));
INSERT INTO products (name,price) VALUES
 ('BlackBox Firewall',999.00),('BlackBox VPN',49.00),
 ('BlackBox SIEM',2500.00),('BlackBox Endpoint',120.00);

-- UNION-SQLi target: reachable from /search or /login with UNION SELECT.
CREATE TABLE secret_flags (id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(64), flag VARCHAR(128));
INSERT INTO secret_flags (name,flag) VALUES
 ('sqli','FLAG-04: BLACKBOX{un10n_based_sql1_dump_complete}');

CREATE TABLE feedback (id INT PRIMARY KEY AUTO_INCREMENT, body TEXT);
INSERT INTO feedback (body) VALUES ('Great product, very secure!');
