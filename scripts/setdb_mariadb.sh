#!/usr/bin/env bash

DB_NAME="zabbix"
DB_NAME_PROXY=${DB_NAME}_proxy

# Note: symbols ".", "-" are not allowed in MySQL. Use "_" instead.

DB_HOST="127.0.0.1"

DB_ROOT_PASSWORD="password"
DB_USER="zabbix"
DB_PASSWORD="password"

ZABBIX_5=false

if [ "$ZABBIX_5" = false ]; then
    charset="utf8mb4"
    collate="utf8mb4_bin"
else
    # may point to to utf8mb3 or utf8mb4 depending on the version of MariaDB
    # charset="utf8"
    # collate="utf8_bin"

    # explicit charset and collation should be set
    charset="utf8mb3"
    collate="utf8mb3_bin"
fi

# drop
sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="drop database if exists ${DB_NAME};"
sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="drop database if exists ${DB_NAME_PROXY};"

sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="create database if not exists $DB_NAME character set ${charset} collate ${collate};"
sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="create user if not exists '$DB_USER'@'%' identified by '$DB_PASSWORD';"
sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="grant all privileges on $DB_NAME.* to $DB_USER@'%';"

make dbschema

cd database/mysql

sudo mysql -h $DB_HOST -u${DB_USER} -p${DB_PASSWORD} $DB_NAME < schema.sql
# stop here if you are creating database for Zabbix proxy
sudo mysql -h $DB_HOST -u${DB_USER} -p${DB_PASSWORD} $DB_NAME < images.sql
sudo mysql -h $DB_HOST -u${DB_USER} -p${DB_PASSWORD} $DB_NAME < data.sql

# proxy
sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="create database if not exists $DB_NAME_PROXY character set ${charset} collate ${collate};"
sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="create user if not exists '$DB_USER'@'%' identified by '$DB_PASSWORD';"
sudo mysql -h $DB_HOST -uroot -p${DB_ROOT_PASSWORD} --execute="grant all privileges on $DB_NAME_PROXY.* to $DB_USER@'%';"
sudo mysql -h $DB_HOST -u${DB_USER} -p${DB_PASSWORD} $DB_NAME_PROXY < schema.sql

