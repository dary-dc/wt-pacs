    /// Review probe 3 (behaviour read, not a claim of the brief): a fill, then an ask out of range past `exact_from`.
    #[test]
    fn review_out_of_range_ask_past_exact_from_and_the_fill() {
        let mut plan = Planner::new(16).exact_from(Some(8));
        plan.push(Command::Fill { from: 0, to: 5 });
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 0, .. }));
        plan.push(Command::Frame(16));
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Refuse { frame: 16, .. }));
        let after = plan.next(true, || None).unwrap();
        println!("REVIEW after the refusal: {after:?}");
    }
