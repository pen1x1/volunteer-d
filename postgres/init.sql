CREATE USER fastapi2_user WITH ENCRYPTED PASSWORD 'change_me_fastapi2';
CREATE DATABASE volunteer_db OWNER fastapi2_user;
GRANT ALL PRIVILEGES ON DATABASE volunteer_db TO fastapi2_user;
