"""server/dev-server.py for the browser's arm, its policy also connecting to the series' server and to the collector.

  python3 -I page.py ROOT ADDR COLLECT_PORT DEV_SERVER_ARGS...
"""
import importlib.util
import sys

root, addr, collect, *args = sys.argv[1:]
spec = importlib.util.spec_from_file_location("dev_server", f"{root}/server/dev-server.py")
dev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dev)
served = dev.policy
dev.policy = lambda host: served(host).replace("connect-src 'self'", f"connect-src 'self' https://{addr}:* http://{addr}:{collect}")
sys.argv = [spec.origin, *args]
dev.main()
