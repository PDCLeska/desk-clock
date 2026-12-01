#!/bin/sh
# One time, with sudo: lets the setup hotspot open the setup page by itself on the phone (a "captive portal",
# as hotel Wi-Fi does): on the hotspot every name points to the clock, and the clock may answer on port 80.
#   sudo sh ~/clock/seaclock-portal.sh
set -e
mkdir -p /etc/NetworkManager/dnsmasq-shared.d
echo 'address=/#/10.42.0.1' > /etc/NetworkManager/dnsmasq-shared.d/seaclock.conf   # hotspot clients only
echo 'net.ipv4.ip_unprivileged_port_start=80' > /etc/sysctl.d/50-seaclock.conf
sysctl -q -p /etc/sysctl.d/50-seaclock.conf
echo "done: the setup page now opens by itself when a phone joins the Sea Clock hotspot"
