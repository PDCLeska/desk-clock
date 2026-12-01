#!/bin/sh
# Run on the Pi from ~/clock after copying this folder there (scp -r pi/* leskamir@<pi>:clock/).
# Switches the Pi from the wave machine to the desk clock (no sudo needed); the wave machine's files in ~ stay.
# Backups: ~/crontab.wave, ~/.config/labwc/autostart.wave
cd "$(dirname "$0")"
chmod +x clockapp.py kiosk.sh
[ -f ~/crontab.wave ] || crontab -l > ~/crontab.wave 2>/dev/null
[ -f ~/.config/labwc/autostart.wave ] || cp ~/.config/labwc/autostart ~/.config/labwc/autostart.wave
# the page server at boot (as the wave app was), in place of the motor app
{ crontab -l 2>/dev/null | grep -v -e waveapp.py -e clockapp.py
  echo '@reboot sleep 5; cd /home/leskamir/clock && python3 -u clockapp.py > clockapp.log 2>&1'; } | crontab -
pkill -f waveapp.py
pgrep -f clockapp.py > /dev/null || (cd ~/clock && nohup python3 -u clockapp.py > clockapp.log 2>&1 &)
# the kiosk: labwc's autostart runs the clock's kiosk.sh instead of the wave machine's
sed -i 's#/home/leskamir/kiosk.sh#/home/leskamir/clock/kiosk.sh#' ~/.config/labwc/autostart
echo "installed: reboot to start the kiosk (pigpiod stays: 'sudo systemctl disable --now pigpiod' to drop it)"
