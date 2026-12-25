    #[test]
    fn review_header_before_priority() {
        for priority_first in [false, true] {
            let mut server = make(Side::Server);
            server.set_params(&TransportParameters {
                initial_max_streams_bidi: 3u32.into(),
                initial_max_data: 100_000u32.into(),
                initial_max_stream_data_bidi_remote: 100_000u32.into(),
                ..TransportParameters::default()
            });
            let (mut pending, state) = (Retransmits::default(), ConnState::Established);
            let mut streams = Streams { state: &mut server, conn_state: &state };
            let id_old = streams.open(Dir::Bi).unwrap();
            let id_new = streams.open(Dir::Bi).unwrap();
            let mut old = SendStream { id: id_old, state: &mut server, pending: &mut pending, conn_state: &state };
            old.set_priority(5).unwrap();
            old.write(&[0u8; 5000]).unwrap();
            let mut new = SendStream { id: id_new, state: &mut server, pending: &mut pending, conn_state: &state };
            if priority_first { new.set_priority(10).unwrap(); }
            new.write(b"HD").unwrap();
            if !priority_first { new.set_priority(10).unwrap(); }
            new.write(&[1u8; 5000]).unwrap();
            let mut buf = Vec::with_capacity(1200);
            let meta = server.write_stream_frames(&mut buf, 1200, true);
            eprintln!("priority_first={priority_first}: first STREAM frame from {}", if meta[0].id == id_new { "new (10)" } else { "old (5)" });
        }
    }

