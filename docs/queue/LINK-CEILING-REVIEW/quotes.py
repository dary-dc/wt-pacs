import re,sys
def norm(s): return re.sub(r'\s+',' ',s.replace('’',"'")).strip()
src={k:norm(open(f).read()) for k,f in [('9002','rfc9002.txt'),('9001','rfc9001.txt'),('5681','rfc5681.txt'),('6928','rfc6928.txt'),('9293','rfc9293.txt'),('wt14','wt14.txt')]}
Q=[('9002',"QUIC begins every connection in slow start with the congestion window set to an initial value. Endpoints SHOULD use an initial congestion window of ten times the maximum datagram size (max_datagram_size), while limiting the window to the larger of 14,720 bytes or twice the maximum datagram size."),
('9002',"While a sender is in slow start, the congestion window increases by the number of bytes acknowledged when each acknowledgment is processed. This results in exponential growth of the congestion window."),
('6928',"min (10*MSS, max (2*MSS, 14600))"),
('9001',"A full 1-RTT handshake, in which the client is able to send application data after one round trip"),
('wt14',"The client MAY optimistically open unidirectional and bidirectional streams, as well as send datagrams, on a session for which it has sent the CONNECT request, even if it has not yet received the server's response to the request."),
('9293',"three-way handshake"),
('9002',"The RECOMMENDED initial value for the packet reordering threshold (kPacketThreshold) is 3"),
('5681',"When TCP has not received a segment for more than one retransmission timeout, cwnd is reduced to the value of the restart window (RW) before transmission begins. For the purposes of this standard, we define RW = min(IW,cwnd)."),
('9002',"A sender MAY implement alternative mechanisms to update its congestion window after periods of underutilization"),
]
for k,q in Q:
    print(k, norm(q) in src[k], q[:60])
