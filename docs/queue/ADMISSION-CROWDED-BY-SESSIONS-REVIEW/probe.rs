
    /// **An established place is given back however its session ends**: with eight places and two an address,
    /// two sessions refused for their origin and two closed by the reader leave nothing counted, so three
    /// sessions from one address are then admitted (four counted forever would refuse the third).
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_established_place_is_given_back_however_its_session_ends() {
        let fx = Fixture::new(1);
        let limits = AdmissionLimits { max_sessions: 8, max_sessions_per_address: 2 };
        let (port, server) = serving(ServeConfig { admission: limits, ..fx.config() }).await;
        against(server, async {
            for _ in 0..2 {
                assert!(dial_from(port, fx.cert_hash, "https://evil.example").await.is_err(), "a refused origin was served");
            }
            for _ in 0..2 {
                dial(port, fx.cert_hash, "").await.close(VarInt::from_u32(0), b"");
            }
            tokio::time::sleep(Duration::from_millis(500)).await;
            let mut held = Vec::new();
            for k in 0..3 {
                let endpoint = client(pinned(fx.cert_hash));
                let opened = tokio::time::timeout(Duration::from_secs(5), endpoint.connect(format!("https://127.0.0.1:{port}/"))).await.expect("no answer");
                assert!(opened.is_ok(), "session {k} from one address was refused after four ended: {:?}", opened.err());
                held.push((endpoint, opened));
            }
        })
        .await;
    }
