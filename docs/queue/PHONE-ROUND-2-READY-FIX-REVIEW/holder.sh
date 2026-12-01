GSI=(); command -v gnome-session-inhibit >/dev/null && GSI=(gnome-session-inhibit --inhibit suspend:idle --reason "phone round 2")
systemd-inhibit --list --no-pager | grep -q wt-pacs-round2 || setsid -f "${GSI[@]}" systemd-inhibit --what=sleep:idle:handle-lid-switch \
  --who=wt-pacs-round2 --why="phone round 2" sleep 5h < /dev/null > target/round2/awake.log 2>&1
sleep 2; systemd-inhibit --list --no-pager | grep wt-pacs-round2; gnome-session-inhibit --list 2>/dev/null | grep 'phone round 2'
