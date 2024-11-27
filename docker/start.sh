#!/bin/bash

# Start Flask app in the background
gunicorn -b 0.0.0.0:5000 app:app &

# Start Nginx in the foreground
nginx -g "daemon off;"

