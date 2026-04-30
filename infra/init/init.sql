SELECT 'CREATE DATABASE user_db'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'user_db')
\gexec

SELECT 'CREATE DATABASE project_db'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'project_db')
\gexec

SELECT 'CREATE DATABASE notification_db'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'notification_db')
\gexec