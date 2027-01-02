import socket
L=socket.socket(); L.setsockopt(socket.IPPROTO_TCP,25,131072); L.bind(('127.0.0.1',0)); L.listen(1)
c=socket.create_connection(L.getsockname()); a,_=L.accept()
print('listener',L.getsockopt(socket.IPPROTO_TCP,25),'accepted',a.getsockopt(socket.IPPROTO_TCP,25),'client',c.getsockopt(socket.IPPROTO_TCP,25))
