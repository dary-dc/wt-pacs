cd /home/user/rig
export ADB=/home/user/rig/lab/devices/fake_adb.sh CHROME=/opt/pw-browsers/chromium CHROME_FLAGS="--headless=new --no-sandbox --enable-unsafe-swiftshader --window-size=1280,800" PROFILE=/tmp/claude-0/dry/PROF
date -u
python3 lab/devices/survival.py phone /tmp/claude-0/dry/OUT --series /tmp/claude-0/g1024.sbnd --cells O --runs 2
echo "exit $?"
date -u
python3 lab/devices/survival.py phone /tmp/claude-0/dry/OUT --series /tmp/claude-0/g1024.sbnd --cells O --runs 2
echo "exit $?"
