    /// Review probe 2: without exact room, a mix of view asks, repeated and distinct in-range exact asks and out-of-range
    /// asks leaves at most `ASKS_AHEAD` plus the exact file's entries in hand; with room back the exact asks come in order.
    #[test]
    fn review_mixed_asks_without_exact_room_stay_bounded() {
        let mut plan = Planner::new(16).exact_from(Some(8));
        let mut arriving = (0..10_000u32).map(|i| match i % 4 {
            0 => Command::Frame(8 + (i / 4) % 8),
            1 => Command::Frame(16 + i),
            2 => Command::Frame(i % 8),
            _ => Command::Frame(15 - (i / 4) % 8),
        });
        let mut most = 0;
        for _ in 0..20_000 {
            let _ = plan.next(false, || arriving.next());
            most = most.max(plan.in_hand_len());
        }
        assert!(most <= ASKS_AHEAD + 8, "{most} asks held");
        let mut served = vec![];
        while let Ok(Step::Serve { frame, .. }) = plan.next(true, || None) {
            served.push(frame);
        }
        assert_eq!(served, vec![8, 15, 9, 14, 10, 13, 11, 12], "exact asks out of order");
    }
