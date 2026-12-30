#!/bin/bash

if [ -d "/home/frappe/frappe-bench/apps/frappe" ]; then
    echo "Bench already exists, skipping init"
    cd frappe-bench
    bench start
    exit
else
    echo "Creating new bench..."
fi

# Downloads can fail on a weak network: try 3 times, then stop
retry() {
    for attempt in 1 2 3; do
        "$@" && return 0
        echo "Attempt $attempt failed: $*"
        sleep 10
    done
    echo "Giving up: $*"
    exit 1
}

# A failed init leaves a broken folder, so remove it before each try
retry bash -c 'rm -rf /home/frappe/frappe-bench && bench init --skip-redis-config-generation frappe-bench --version version-15'

cd frappe-bench

# Use containers instead of localhost
bench set-mariadb-host mariadb
bench set-redis-cache-host redis://redis:6379
bench set-redis-queue-host redis://redis:6379
bench set-redis-socketio-host redis://redis:6379

# Remove redis, watch from Procfile
sed -i '/redis/d' ./Procfile
sed -i '/watch/d' ./Procfile

retry bench get-app --overwrite telephony
retry bench get-app --overwrite helpdesk --branch main

printf '[client]\nskip-ssl\n' > /home/frappe/.my.cnf
bench new-site helpdesk.localhost \
--force \
--mariadb-root-password 123 \
--admin-password admin \
--no-mariadb-socket

bench --site helpdesk.localhost install-app telephony
bench --site helpdesk.localhost install-app helpdesk
bench --site helpdesk.localhost set-config developer_mode 1
bench --site helpdesk.localhost set-config mute_emails 1
bench set-config -g server_script_enabled 1
bench --site helpdesk.localhost clear-cache
bench use helpdesk.localhost

bench start