#!/bin/sh
# Show the desk clock's page full screen (started by labwc's autostart: ~/.config/labwc/autostart).
# At boot Chromium could come up white (its network service crashed; the clock jumps when it syncs, no RTC):
# wait for the app and the clock, then check the page really loaded and restart Chromium if not.
# ROT turns the page (the screen's mounting); the compositor stays untransformed so touches need no remapping.
ROT=90                               # the screen is turned a quarter for its USB-C (2026-12-08)
until curl -s -o /dev/null http://localhost:8080/state; do sleep 1; done
for i in $(seq 60); do [ "$(timedatectl show -p NTPSynchronized --value)" = yes ] && break; sleep 1; done
while true; do
  pkill -x chromium; sleep 1
  chromium --ozone-platform=wayland --kiosk --noerrdialogs --disable-infobars --no-first-run \
    --disable-session-crashed-bubble --overscroll-history-navigation=0 --disable-pinch --password-store=basic \
    --remote-debugging-port=9222 "http://localhost:8080/screen?rot=$ROT" &
  sleep 40
  curl -s localhost:9222/json | grep -q '"Desk clock"' && break
  echo "page not loaded: restarting chromium"
done
wait
