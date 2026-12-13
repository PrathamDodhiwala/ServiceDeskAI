CREATE TABLE employees (id text PRIMARY KEY, leave_days integer NOT NULL CHECK (leave_days >= 0));
INSERT INTO employees VALUES ('E102',12),('E103',8);
