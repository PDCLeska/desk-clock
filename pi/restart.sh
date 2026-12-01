#!/bin/sh
# restart the page server (after copying new files)
pkill -f "python3 -u clockapp.py"
sleep 1
cd /home/leskamir/clock && setsid nohup python3 -u clockapp.py > clockapp.log 2>&1 &
