//! QUIC transport knobs. Cubic with nothing else set is quinn's stock configuration byte for byte.

use crate::transport::loss_bound::LossBoundConfig;
use crate::transport::restart::SlowStartRestartConfig;
use anyhow::{anyhow, Result};
use std::sync::Arc;
use std::time::Duration;
use wtransport::quinn::congestion::{BbrConfig, ControllerFactory, CubicConfig};
use wtransport::quinn::{IdleTimeout, TransportConfig};

/// Congestion controller. quinn's BBR is a port of quiche's BBRv1, not BBRv3.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Default, clap::ValueEnum)]
pub enum Congestion {
    Cubic,
    /// The default, with ranked streams. `docs/adr/stream-shape.md` §Adopted.
    #[default]
    Bbr,
    /// Cubic that restarts slow start after a silence instead of halving. `restart.rs`.
    CubicRestart,
    /// BBR under BBRv3's loss bound. `loss_bound.rs`.
    BbrBound,
    /// Lab only: `cubic-restart` that skips the cut on a loss that met no queue. lab/cc-classify.
    #[cfg(feature = "lab-classify")]
    CubicClassify,
}

impl Congestion {
    fn factory(self, initial_window: Option<u64>, bbr_every_sample: bool, bbr_delivery_rate: bool, bbr_start_rounds: (u64, u64)) -> Arc<dyn ControllerFactory + Send + Sync> {
        let (mut cubic, mut bbr) = (CubicConfig::default(), BbrConfig::default());
        if let Some(v) = initial_window {
            cubic.initial_window(v);
            bbr.initial_window(v);
        }
        bbr.every_sample(bbr_every_sample).delivery_rate(bbr_delivery_rate).upstream_sample_rounds(bbr_start_rounds.0).nominal_start_rounds(bbr_start_rounds.1);
        let (cubic, bbr) = (Arc::new(cubic), Arc::new(bbr));
        match self {
            Self::Cubic => cubic,
            Self::Bbr => bbr,
            Self::CubicRestart => Arc::new(SlowStartRestartConfig::new(cubic)),
            Self::BbrBound => Arc::new(LossBoundConfig::new(bbr)),
            #[cfg(feature = "lab-classify")]
            Self::CubicClassify => Arc::new(cc_classify::LossClassifyConfig::new(Arc::new(SlowStartRestartConfig::new(cubic)))),
        }
    }

    pub fn as_str(self) -> &'static str {
        match self {
            Self::Cubic => "cubic",
            Self::Bbr => "bbr",
            Self::CubicRestart => "cubic-restart",
            Self::BbrBound => "bbr-bound",
            #[cfg(feature = "lab-classify")]
            Self::CubicClassify => "cubic-classify",
        }
    }
}

#[derive(Clone, Debug, PartialEq, clap::Args)]
pub struct TransportTuning {
    /// QUIC send window per connection in bytes: unacknowledged data held, so N sessions × this
    /// bounds memory under slow clients.
    #[arg(long = "send-window-bytes")]
    pub send_window: Option<u64>,
    /// QUIC idle timeout.
    #[arg(long)]
    pub max_idle_timeout_ms: Option<u64>,
    /// Server-sent keep-alive, off by default; below both peers' idle timeouts to work. A browser
    /// has no such knob, so this is the only lever. docs/adr/transport-idle-sessions.md.
    #[arg(long)]
    pub keep_alive_interval_ms: Option<u64>,
    #[arg(long, value_enum, default_value_t)]
    pub congestion: Congestion,
    /// Bytes the controller may send before the first ACK; quinn's own is 12 000. 38 400 is proposed,
    /// opt-in: docs/transport/link-conditions.md §Re-measured, proposed, the window behind deep buffers.
    #[arg(long = "initial-window-bytes")]
    pub initial_window: Option<u64>,
    /// The RTT assumed before the first sample, which sets the first probe timeout.
    /// quinn default: 333 ms.
    #[arg(long)]
    pub initial_rtt_ms: Option<u64>,
    /// Lab only: set by `--reply-repeated-initial`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub reply_repeated_initial: bool,
    /// Lab only: set by `--segmentation-offload`, a flag of the `lab-levers` build.
    #[arg(skip = true)]
    pub segmentation_offload: bool,
    /// Lab only: set by `--bbr-every-sample`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub bbr_every_sample: bool,
    /// Lab only: set by `--bbr-delivery-rate`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub bbr_delivery_rate: bool,
    /// Lab only: set by `--bbr-upstream-sample-rounds`, a flag of the `lab-levers` build; 0 is off.
    #[arg(skip)]
    pub bbr_upstream_sample_rounds: u64,
    /// Lab only: set by `--bbr-nominal-start-rounds`, a flag of the `lab-levers` build; 0 is off.
    #[arg(skip)]
    pub bbr_nominal_start_rounds: u64,
}

impl Default for TransportTuning {
    fn default() -> Self {
        Self {
            send_window: None,
            max_idle_timeout_ms: None,
            keep_alive_interval_ms: None,
            congestion: Congestion::default(),
            initial_window: None,
            initial_rtt_ms: None,
            reply_repeated_initial: false,
            segmentation_offload: true,
            bbr_every_sample: false,
            bbr_delivery_rate: false,
            bbr_upstream_sample_rounds: 0,
            bbr_nominal_start_rounds: 0,
        }
    }
}

impl TransportTuning {
    pub fn to_transport_config(&self) -> Result<TransportConfig> {
        let mut tc = TransportConfig::default();

        if let Some(v) = self.send_window {
            tc.send_window(v);
        }
        if let Some(ms) = self.max_idle_timeout_ms {
            let idle = IdleTimeout::try_from(Duration::from_millis(ms))
                .map_err(|_| anyhow!("max_idle_timeout_ms {ms} out of range"))?;
            tc.max_idle_timeout(Some(idle));
        }
        if let Some(ms) = self.keep_alive_interval_ms {
            tc.keep_alive_interval(Some(Duration::from_millis(ms)));
        }
        if let Some(ms) = self.initial_rtt_ms {
            tc.initial_rtt(Duration::from_millis(ms));
        }
        tc.reply_repeated_initial(self.reply_repeated_initial);
        tc.enable_segmentation_offload(self.segmentation_offload);

        let factory = self.congestion.factory(
            self.initial_window,
            self.bbr_every_sample,
            self.bbr_delivery_rate,
            (self.bbr_upstream_sample_rounds, self.bbr_nominal_start_rounds),
        );
        #[cfg(feature = "telemetry")]
        let factory = crate::record::cc_trace::traced(factory);
        tc.congestion_controller_factory(factory);
        Ok(tc)
    }

    pub fn describe(&self) -> String {
        let mut parts = Vec::new();
        if let Some(v) = self.send_window {
            parts.push(format!("send_window={v}"));
        }
        if let Some(v) = self.max_idle_timeout_ms {
            parts.push(format!("max_idle_timeout_ms={v}"));
        }
        if let Some(v) = self.keep_alive_interval_ms {
            parts.push(format!("keep_alive_interval_ms={v}"));
        }
        if let Some(v) = self.initial_window {
            parts.push(format!("initial_window={v}"));
        }
        if let Some(v) = self.initial_rtt_ms {
            parts.push(format!("initial_rtt_ms={v}"));
        }
        if self.reply_repeated_initial {
            parts.push("reply_repeated_initial".to_string());
        }
        if !matches!(self.congestion, Congestion::Cubic) {
            parts.push(format!("congestion={}", self.congestion.as_str()));
        }
        if !self.segmentation_offload {
            parts.push("segmentation_offload=false".to_string());
        }
        if self.bbr_every_sample {
            parts.push("bbr_every_sample".to_string());
        }
        if self.bbr_delivery_rate {
            parts.push("bbr_delivery_rate".to_string());
        }
        if self.bbr_upstream_sample_rounds > 0 {
            parts.push(format!("bbr_upstream_sample_rounds={}", self.bbr_upstream_sample_rounds));
        }
        if self.bbr_nominal_start_rounds > 0 {
            parts.push(format!("bbr_nominal_start_rounds={}", self.bbr_nominal_start_rounds));
        }
        if parts.is_empty() {
            return "default".to_string();
        }
        parts.join(",")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// quinn's stock stack: the knob under test is then the only departure from it.
    fn stock() -> TransportTuning {
        TransportTuning { congestion: Congestion::Cubic, ..TransportTuning::default() }
    }

    /// The default, BBR, starts at quinn's 240 000 bytes, Cubic at its 12 000, and the flag's 38 400 reaches every
    /// controller.
    #[test]
    fn the_initial_window_is_each_controller_s_unless_the_flag_sets_it() {
        let start = |t: TransportTuning| t.congestion.factory(t.initial_window, false, false, (0, 0)).build(std::time::Instant::now(), 1200).initial_window();
        assert_eq!(start(TransportTuning::default()), 240_000);
        assert_eq!(start(stock()), 12_000);
        for congestion in [Congestion::Cubic, Congestion::Bbr, Congestion::CubicRestart, Congestion::BbrBound] {
            assert_eq!(start(TransportTuning { congestion, initial_window: Some(38_400), ..TransportTuning::default() }), 38_400);
        }
    }

    #[test]
    fn default_tuning_builds() {
        TransportTuning::default().to_transport_config().expect("builds");
    }

    #[test]
    fn every_knob_builds() {
        let t = TransportTuning {
            send_window: Some(32 << 20),
            max_idle_timeout_ms: Some(60_000),
            keep_alive_interval_ms: Some(20_000),
            congestion: Congestion::Bbr,
            initial_window: Some(32 * 1200),
            initial_rtt_ms: Some(100),
            reply_repeated_initial: true,
            segmentation_offload: false,
            bbr_every_sample: true,
            bbr_delivery_rate: true,
            bbr_upstream_sample_rounds: 10,
            bbr_nominal_start_rounds: 10,
        };
        t.to_transport_config().expect("builds");
    }

    /// `--bbr-every-sample` reaches the BBR the server builds, and only when set.
    #[test]
    fn the_every_sample_filter_reaches_bbr() {
        use wtransport::quinn::congestion::Bbr;
        let built = |on: bool| {
            let bbr = Congestion::Bbr.factory(None, on, false, (0, 0)).build(std::time::Instant::now(), 1200);
            format!("{:?}", bbr.into_any().downcast::<Bbr>().expect("bbr"))
        };
        assert!(built(true).contains("every_sample: true"));
        assert!(built(false).contains("every_sample: false"));
    }

    /// `--bbr-delivery-rate` reaches the BBR the server builds, and only when set.
    #[test]
    fn the_delivery_rate_sample_reaches_bbr() {
        use wtransport::quinn::congestion::Bbr;
        let built = |on: bool| {
            let bbr = Congestion::Bbr.factory(None, false, on, (0, 0)).build(std::time::Instant::now(), 1200);
            format!("{:?}", bbr.into_any().downcast::<Bbr>().expect("bbr"))
        };
        assert!(built(true).contains("delivery_rate: Some("));
        assert!(built(false).contains("delivery_rate: None"));
    }

    /// `--bbr-upstream-sample-rounds` reaches the BBR the server builds, beside the delivery rate's own filter, and
    /// `--bbr-nominal-start-rounds` its config.
    #[test]
    fn the_start_rounds_reach_bbr() {
        use wtransport::quinn::congestion::Bbr;
        let built = |rounds: (u64, u64)| {
            let bbr = Congestion::Bbr.factory(None, false, true, rounds).build(std::time::Instant::now(), 1200);
            format!("{:?}", bbr.into_any().downcast::<Bbr>().expect("bbr"))
        };
        assert!(built((10, 0)).contains("upstream_rounds: 10, delivery_filter: Some("));
        assert!(built((0, 0)).contains("upstream_rounds: 0, delivery_filter: None"));
        assert!(built((0, 7)).contains("nominal_start_rounds: 7"));
        assert!(built((0, 0)).contains("nominal_start_rounds: 0"));
    }

    /// Every departure from quinn's stock stack is named in the banner, so a measured row cannot
    /// be mislabelled, and the stock stack names none. docs/transport/transport-conclusions.md §3.
    #[test]
    fn each_knob_set_is_named_in_the_banner() {
        assert_eq!(stock().describe(), "default");
        for (t, want) in [
            (TransportTuning { send_window: Some(1 << 20), ..stock() }, "send_window=1048576"),
            (TransportTuning { max_idle_timeout_ms: Some(60_000), ..stock() }, "max_idle_timeout_ms=60000"),
            (TransportTuning { keep_alive_interval_ms: Some(20_000), ..stock() }, "keep_alive_interval_ms=20000"),
            (TransportTuning { initial_window: Some(38_400), ..stock() }, "initial_window=38400"),
            (TransportTuning { initial_rtt_ms: Some(100), ..stock() }, "initial_rtt_ms=100"),
            (TransportTuning { reply_repeated_initial: true, ..stock() }, "reply_repeated_initial"),
            (TransportTuning { segmentation_offload: false, ..stock() }, "segmentation_offload=false"),
            (TransportTuning { bbr_every_sample: true, ..stock() }, "bbr_every_sample"),
            (TransportTuning { bbr_delivery_rate: true, ..stock() }, "bbr_delivery_rate"),
            (TransportTuning { bbr_upstream_sample_rounds: 10, ..stock() }, "bbr_upstream_sample_rounds=10"),
            (TransportTuning { bbr_nominal_start_rounds: 10, ..stock() }, "bbr_nominal_start_rounds=10"),
        ] {
            assert!(t.describe().contains(want), "{} lacks {want}", t.describe());
            t.to_transport_config().expect("builds");
        }
    }

    /// An idle timeout quinn cannot encode stops the server at start rather than being dropped.
    #[test]
    fn an_idle_timeout_out_of_range_is_refused() {
        let t = TransportTuning { max_idle_timeout_ms: Some(u64::MAX), ..stock() };
        assert!(t.to_transport_config().is_err());
    }

    /// The default controller is BBR, not quinn's stock Cubic, and a run must say it carries it.
    #[test]
    fn the_default_controller_is_bbr() {
        let t = TransportTuning::default();
        assert_eq!(t.congestion, Congestion::Bbr);
        assert!(t.describe().contains("congestion=bbr"));
    }

    /// The loss bound is opt-in under its own name, a run on it says so, and the name builds it.
    #[test]
    fn the_loss_bound_is_named_and_builds() {
        let t = TransportTuning { congestion: Congestion::BbrBound, initial_window: Some(38_400), ..stock() };
        assert!(t.describe().contains("congestion=bbr-bound"));
        t.to_transport_config().expect("builds");
        let built = Congestion::BbrBound.factory(None, false, false, (0, 0)).build(std::time::Instant::now(), 1200);
        assert!(built.into_any().downcast::<crate::transport::loss_bound::LossBound>().is_ok());
    }

    /// `cubic-classify` wraps `cubic-restart`, so the two arms differ in the classifier alone, and the
    /// initial window reaches it.
    #[cfg(feature = "lab-classify")]
    #[test]
    fn cubic_classify_wraps_cubic_restart() {
        let built = Congestion::CubicClassify.factory(Some(38_400), false, false, (0, 0)).build(std::time::Instant::now(), 1200);
        assert_eq!(built.initial_window(), 38_400);
        let classify = built.into_any().downcast::<cc_classify::LossClassify>().expect("a LossClassify");
        assert!(classify.into_inner().into_any().downcast::<crate::transport::restart::SlowStartRestart>().is_ok());
    }
}
