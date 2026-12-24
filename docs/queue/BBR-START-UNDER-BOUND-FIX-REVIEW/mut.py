import sys
src=open(sys.argv[1]).read(); n=sys.argv[2]
M={
"a_no_floor":("if sent >= start && self.round_delivered >= self.floor() =>","if sent >= start =>"),
"b_floor_1pkt":("        MIN_PACKETS * u64::from(self.mtu)\n    }\n\n    fn cap","        u64::from(self.mtu)\n    }\n\n    fn cap"),
"c_never_cleared":("std::mem::take(&mut self.round_ends)","self.round_ends"),
"d_judge_before_inflight":("        self.in_flight = in_flight;\n        if let (true, Some(start)) = (std::mem::take(&mut self.round_ends), self.round_start) {\n            self.end_round(now, start);\n        }\n","        if let (true, Some(start)) = (std::mem::take(&mut self.round_ends), self.round_start) {\n            self.end_round(now, start);\n        }\n        self.in_flight = in_flight;\n"),
"e_strict_floor":("self.round_delivered >= self.floor()","self.round_delivered > 2 * self.floor()"),
}
a,b=M[n]; assert src.count(a)==1,n; open(sys.argv[1],'w').write(src.replace(a,b))
