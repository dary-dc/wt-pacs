
    /// Probe (review only): an ask landing whole while a fill is mid-envelope; which reaches the page first.
    #[test]
    fn probe_ask_during_fill() {
        let (first, second) = (envelope(0, 200_000), envelope(1, 50_000));
        let (a, b) = (first.clone(), second.clone());
        let received = through_the_relay(
            |connection, _first_seen| async move {
                let mut one = connection.open_uni().await.unwrap();
                one.write_all(&a[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                tokio::time::sleep(Duration::from_millis(100)).await;
                let mut two = connection.open_uni().await.unwrap();
                two.write_all(&b).await.unwrap();
                two.finish().unwrap();
                tokio::time::sleep(Duration::from_millis(1000)).await;
                one.write_all(&a[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                one.finish().unwrap();
            },
            first.len() + second.len(),
        );
        let order = if received == [second.clone(), first.clone()].concat() { "ask first" }
            else if received == [first, second].concat() { "fill first" } else { "interleaved" };
        println!("PROBE order: {order}");
    }
