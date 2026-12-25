// A test added to quinn-proto 0.11.19 as scripts/patch_crate.sh patches it, inside `mod tests` of src/connection/streams/state.rs.
// Passes with the requeue-on-priority patch; with its requeue taken out, the first and third assertions fail.
    /// The newest want's stream goes first whether its rank is set before or after its 2 B head (wtransport's order is
    /// after), and a stream already begun under a low rank goes first once raised: `set_priority` moves a queued stream.
    #[test]
    fn fix_header_before_priority_and_raise() {
        fn first_from(head_first: bool, raise_begun: bool) -> &'static str {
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
            if raise_begun {
                new.set_priority(1).unwrap();
                new.write(&[1u8; 5000]).unwrap();
                new.set_priority(10).unwrap();
            } else {
                if !head_first { new.set_priority(10).unwrap(); }
                new.write(b"HD").unwrap();
                if head_first { new.set_priority(10).unwrap(); }
                new.write(&[1u8; 5000]).unwrap();
            }
            let mut buf = Vec::with_capacity(1200);
            let meta = server.write_stream_frames(&mut buf, 1200, true);
            if meta[0].id == id_new { "new" } else { "old" }
        }
        assert_eq!(first_from(true, false), "new", "head written before set_priority (wtransport's order)");
        assert_eq!(first_from(false, false), "new", "set_priority before the head");
        assert_eq!(first_from(false, true), "new", "a begun stream raised above the old");
    }
