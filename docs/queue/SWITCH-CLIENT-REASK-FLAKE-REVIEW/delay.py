import sys
p=sys.argv[1]; s=open(p).read()
old="tokio::spawn(series_server::run_server(config, std::future::pending()));"
new="tokio::spawn(async move { tokio::time::sleep(Duration::from_millis(50)).await; series_server::run_server(config, std::future::pending()).await });"
assert s.count(old)==1; open(p,'w').write(s.replace(old,new))
