DROP TABLE IF EXISTS users;

CREATE TABLE users (
    student_id SERIAL PRIMARY KEY,
    roll_no CHAR(8) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    age INT CHECK (age >= 18 AND age <= 100),
    date_of_birth DATE NOT NULL,
    enrollment_year INT NOT NULL,
    stream VARCHAR(50) NOT NULL
);

-- INSERT INTO users (roll_no, first_name, last_name, email, age, date_of_birth, enrollment_year, stream)
-- SELECT 
--     TO_CHAR(24075000 + n, 'FM00000000') AS roll_no,
--     'Student' || n AS first_name,
--     'User' || n AS last_name,
--     'student' || n || '@itbhu.ac.in' AS email,
--     FLOOR(18 + (RANDOM() * 7))::INT AS age,
--     CURRENT_DATE - (FLOOR(18 + (RANDOM() * 7)) * 365 || ' days')::INTERVAL AS date_of_birth,
--     FLOOR(2022 + (RANDOM() * 4))::INT AS enrollment_year,
--     (ARRAY[
--         'Computer Science and Engineering', 
--         'Electrical Engineering',
--         'Electronics Engineering',
--         'Mechanical Engineering', 
--         'Civil Engineering',
--         'Chemical Engineering',
--         'Material Science and Engineering',
--         'Pharmaceutical Engineering'
--     ])[FLOOR(1 + RANDOM() * 8)] AS stream
-- FROM generate_series(1, 1000) AS n;