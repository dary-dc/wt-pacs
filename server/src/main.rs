use clap::Parser;
use series_server::{run_server, ServeConfig};
use tracing_subscriber::EnvFilter;

#[derive(Parser)]
#[command(name = "series-server")]
struct Args {
    #[command(flatten)]
    serve: ServeConfig,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    tracing_subscriber::fmt()
        .with_env_filter(EnvFilter::from_default_env().add_directive("series_server=info".parse()?))
        .init();

    rustls::crypto::ring::default_provider()
        .install_default()
        .map_err(|_| anyhow::anyhow!("rustls crypto provider already installed"))?;

    let stop = async {
        shutdown_signal().await;
        tracing::info!("shutdown signal received");
    };
    run_server(Args::parse().serve, stop).await?;
    // Lab builds: write the telemetry report before the process goes away. The harvest
    // sends SIGTERM between runs; without this the drain thread dies with its rows.
    #[cfg(feature = "telemetry")]
    series_server::record::flush_on_exit();
    Ok(())
}

/// Resolves on SIGINT or SIGTERM.
async fn shutdown_signal() {
    use tokio::signal::unix::{signal, SignalKind};
    let mut term = match signal(SignalKind::terminate()) {
        Ok(stream) => stream,
        Err(err) => {
            tracing::warn!(%err, "SIGTERM handler unavailable; SIGINT only");
            let _ = tokio::signal::ctrl_c().await;
            return;
        }
    };
    tokio::select! {
        _ = tokio::signal::ctrl_c() => {}
        _ = term.recv() => {}
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use series_server::{Congestion, TransportTuning};

    fn parse(flags: &[&str]) -> ServeConfig {
        Args::try_parse_from([&["series-server", "--series", "s.sbnd"], flags].concat()).expect("parses").serve
    }

    /// BBR is the default controller; the restart after a silence stays a flag. docs/adr/stream-shape.md §Adopted.
    #[test]
    fn the_default_controller_is_bbr() {
        assert_eq!(parse(&[]).tuning.congestion, Congestion::Bbr);
        assert_eq!(parse(&["--congestion", "cubic-restart"]).tuning.congestion, Congestion::CubicRestart);
        assert_eq!(parse(&["--congestion", "cubic"]).tuning.congestion, Congestion::Cubic);
        assert_eq!(parse(&["--congestion", "bbr-bound"]).tuning.congestion, Congestion::BbrBound);
    }

    /// `cubic-classify` is the lab's: a build without `lab-classify` refuses the flag.
    #[cfg(not(feature = "lab-classify"))]
    #[test]
    fn the_default_build_has_no_cubic_classify() {
        assert!(Args::try_parse_from(["series-server", "--series", "s.sbnd", "--congestion", "cubic-classify"]).is_err());
    }

    /// Under `lab-classify` the flag names the lab's controller.
    #[cfg(feature = "lab-classify")]
    #[test]
    fn cubic_classify_parses_under_its_feature() {
        assert_eq!(parse(&["--congestion", "cubic-classify"]).tuning.congestion, Congestion::CubicClassify);
    }

    /// A server serves `--series` or `--root`, never both and never neither; `--root` takes no
    /// flag that sizes itself to one series.
    #[test]
    fn root_and_series_are_exclusive_and_one_is_required() {
        let args = |flags: &[&str]| Args::try_parse_from([&["series-server"], flags].concat());
        assert_eq!(args(&["--root", "r"]).expect("parses").serve.root.as_deref(), Some(std::path::Path::new("r")));
        assert!(args(&["--series", "s.sbnd", "--root", "r"]).is_err(), "both parsed");
        assert!(args(&[]).is_err(), "neither parsed");
        assert!(args(&["--root", "r", "--force-pool-reads"]).is_err(), "a per-series flag parsed under --root");
    }

    /// The opening ask is on unless turned off, and the bare flag the lab scripts pass still parses.
    #[test]
    fn the_opening_ask_is_on_by_default_with_a_way_off() {
        assert!(parse(&[]).opening_ask);
        assert!(parse(&["--opening-ask"]).opening_ask);
        assert!(!parse(&["--opening-ask", "false"]).opening_ask);
    }

    /// `TransportTuning::default()` is what the server runs with when no transport flag is given.
    #[test]
    fn no_transport_flag_parses_to_the_default_tuning() {
        assert_eq!(parse(&[]).tuning, TransportTuning::default());
        assert_eq!(parse(&[]).tuning.initial_window, None);
    }

    /// Every transport flag `lab/` passes still parses, under its old name, into its field.
    #[test]
    fn every_transport_flag_the_lab_passes_parses() {
        let flags = [
            "--send-window-bytes", "1",
            "--max-idle-timeout-ms", "2",
            "--keep-alive-interval-ms", "3",
            "--congestion", "bbr",
            "--initial-window-bytes", "4",
            "--initial-rtt-ms", "5",
        ];
        let tuning = TransportTuning {
            send_window: Some(1),
            max_idle_timeout_ms: Some(2),
            keep_alive_interval_ms: Some(3),
            congestion: Congestion::Bbr,
            initial_window: Some(4),
            initial_rtt_ms: Some(5),
            reply_repeated_initial: false,
            segmentation_offload: true,
        };
        assert_eq!(parse(&flags).tuning, tuning);
    }

    /// A build without `lab-get` refuses its flags.
    #[cfg(not(feature = "lab-get"))]
    #[test]
    fn the_default_build_has_no_get_path() {
        assert!(Args::try_parse_from(["series-server", "--series", "s.sbnd", "--lab-get-port", "1", "--lab-get-file", "f"]).is_err());
    }

    /// Under `lab-get` the port parses with a file or a root, and the port, a file, a root, the pace or the rows alone do not.
    #[cfg(feature = "lab-get")]
    #[test]
    fn the_get_path_takes_its_port_with_a_file_or_a_root() {
        let args = |flags: &[&str]| Args::try_parse_from([&["series-server", "--series", "s.sbnd"], flags].concat());
        let get = args(&["--lab-get-port", "7", "--lab-get-file", "f"]).expect("parses").serve.lab_get;
        assert_eq!((get.port, get.file.as_deref()), (Some(7), Some(std::path::Path::new("f"))));
        let get = args(&["--lab-get-port", "7", "--lab-get-root", "d", "--lab-get-pace-ms", "500", "--lab-get-rows", "r"])
            .expect("parses")
            .serve
            .lab_get;
        assert_eq!((get.root.as_deref(), get.pace_ms), (Some(std::path::Path::new("d")), Some(500)));
        assert!(args(&["--lab-get-port", "7"]).is_err(), "a port without a file or a root parsed");
        for alone in [&["--lab-get-file", "f"], &["--lab-get-root", "d"], &["--lab-get-pace-ms", "5"], &["--lab-get-rows", "r"]] {
            assert!(args(alone).is_err(), "{alone:?} without a port parsed");
        }
    }

    /// A build without `lab-levers` refuses each of its flags.
    #[cfg(not(feature = "lab-levers"))]
    #[test]
    fn the_default_build_refuses_every_lab_lever() {
        let flags = [
            &["--force-pool-reads"][..], &["--hold-sessions"], &["--stall-after-bytes", "1"], &["--segmentation-offload", "false"],
            &["--send-window-follows-cwnd"], &["--reply-repeated-initial"],
            &["--advise-tile-names"], &["--fill-resumes-after-asks"],
        ];
        for flag in flags {
            assert!(Args::try_parse_from([&["series-server", "--series", "s.sbnd"], flag].concat()).is_err(), "{flag:?} parsed");
        }
    }

    /// The flags lab/host/arms.sh switches parse under `--root`, the lab host's deploy, on a `lab-levers` build.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn lab_lever_arms_parse_under_root() {
        let flags = ["--send-window-follows-cwnd", "--congestion", "bbr", "--initial-window-bytes", "38400"];
        let serve = Args::try_parse_from([&["series-server", "--root", "r"][..], &flags].concat()).expect("parses").serve;
        assert!(serve.lab.send_window_follows_cwnd);
        assert_eq!((serve.tuning.congestion, serve.tuning.initial_window), (Congestion::Bbr, Some(38400)));
    }

    /// Under `lab-levers` every lever the lab passes parses into its field.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn every_lab_lever_parses_under_its_feature() {
        use series_server::LabLevers;
        assert_eq!(parse(&[]).lab, LabLevers::default());
        let flags = [
            "--force-pool-reads", "--hold-sessions", "--stall-after-bytes", "7", "--segmentation-offload", "false",
            "--send-window-follows-cwnd", "--reply-repeated-initial",
            "--advise-tile-names", "--fill-resumes-after-asks",
        ];
        let lab = LabLevers {
            force_pool_reads: true,
            hold_sessions: true,
            stall_after_bytes: Some(7),
            segmentation_offload: false,
            send_window_follows_cwnd: true,
            reply_repeated_initial: true,
            advise_tile_names: true,
            fill_resumes_after_asks: true,
        };
        let args = parse(&flags);
        assert_eq!(args.lab, lab);
    }
}
