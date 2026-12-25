"""server/dev-server.py with its policy also connecting to WT_HOST, where the emulator's Chrome reaches the runner's server.

  python3 -I page_host.py ROOT WT_HOST DEV_SERVER_ARGS...
"""
import importlib.util
import sys

root, wt_host, *args = sys.argv[1:]
spec = importlib.util.spec_from_file_location("dev_server", f"{root}/server/dev-server.py")
dev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dev)
served = dev.policy
dev.policy = lambda host: served(host).replace("connect-src 'self'", f"connect-src 'self' https://{wt_host}:*")
sys.argv = [spec.origin, *args]
dev.main()
