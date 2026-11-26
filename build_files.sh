#!/bin/bash

echo "=== MIGRATE ==="
python manage.py migrate --noinput

echo "=== COLLECTSTATIC ==="
python manage.py collectstatic --noinput

echo "=== DONE ==="