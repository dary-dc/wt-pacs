//! Levers a deployment never pulls, compiled only under `lab-levers`. server/README.md §Lab only

use crate::media::frame_store::FrameStore;
use crate::transport::server::{largest_frame, Series, ServeConfig, Sessions};
use tracing::warn;
use wtransport::endpoint::IncomingSessionFuture;
use wtransport::quinn;

#[derive(clap::Args, Clone, Debug, PartialEq)]
pub struct LabLevers {
    /// Lab only: serve every frame as a miss, for measuring a series nobody has read. docs/adr/disk-access.md
    #[arg(long, default_value_t = false, conflicts_with = "root")]
    pub force_pool_reads: bool,
    /// Lab only: take each CONNECT and never answer it. docs/ARCHITECTURE.md §A dial that never settles
    #[arg(long, default_value_t = false)]
    pub hold_sessions: bool,
    /// Lab only: each session sends this many media bytes, then nothing, with no FIN. docs/ARCHITECTURE.md
    #[arg(long, value_name = "BYTES")]
    pub stall_after_bytes: Option<u64>,
    /// Lab only: `false` sends each datagram alone, so netem on the sending host drops datagrams,
    /// not whole GSO batches (docs/rig-limits.md §3).
    #[arg(long, default_value_t = true, action = clap::ArgAction::Set)]
    pub segmentation_offload: bool,
    /// Lab only: before each frame, the send window is the congestion window plus two of the session's series' largest
    /// frames. docs/transport/link-conditions.md §ASKAHEAD
    #[arg(long, default_value_t = false)]
    pub send_window_follows_cwnd: bool,
    /// Lab only: answer a client's repeated Initial with the unacknowledged handshake flight,
    /// once a connection. docs/transport/transport-conclusions.md §3, Answering a repeated Initial.
    #[arg(long, default_value_t = false)]
    pub reply_repeated_initial: bool,
    /// Lab only: row 259's arm T1, one `WILLNEED` per tile name past the slots. docs/adr/disk-access.md §9
    #[arg(long, default_value_t = false)]
    pub advise_tile_names: bool,
    /// Lab only: an ask during a fill is served next and the fill resumes behind it. docs/client/evidence/ask-during-a-fill.md
    #[arg(long, default_value_t = false)]
    pub fill_resumes_after_asks: bool,
    /// Lab only: quinn's BBR offers its bandwidth filter every sample, so a high one expires. docs/transport/bbr-cost.md §7
    #[arg(long, default_value_t = false)]
    pub bbr_every_sample: bool,
    /// Lab only: quinn's BBR samples a delivery rate over each packet's flight. docs/transport/bbr-cost.md §9
    #[arg(long, default_value_t = false)]
    pub bbr_delivery_rate: bool,
    /// Lab only: under `--bbr-delivery-rate`, quinn's own sample sets BBR's estimate for this many rounds first.
    /// docs/transport/bbr-cost.md §10
    #[arg(long, value_name = "ROUNDS", requires = "bbr_delivery_rate")]
    pub bbr_upstream_sample_rounds: Option<u64>,
    /// Lab only: under `--bbr-delivery-rate`, BBR's window target is sized from at least the initial window per round trip
    /// for this many rounds first. docs/transport/bbr-cost.md §10
    #[arg(long, value_name = "ROUNDS", requires = "bbr_delivery_rate")]
    pub bbr_nominal_start_rounds: Option<u64>,
}

impl Default for LabLevers {
    fn default() -> Self {
        Self {
            force_pool_reads: false,
            hold_sessions: false,
            stall_after_bytes: None,
            segmentation_offload: true,
            send_window_follows_cwnd: false,
            reply_repeated_initial: false,
            advise_tile_names: false,
            fill_resumes_after_asks: false,
            bbr_every_sample: false,
            bbr_delivery_rate: false,
            bbr_upstream_sample_rounds: None,
            bbr_nominal_start_rounds: None,
        }
    }
}

impl LabLevers {
    /// The levers every session is served with; warns for `--send-window-follows-cwnd`, as `apply` for the rest.
    pub(super) fn onto(&self, mut sessions: Sessions) -> Sessions {
        if self.send_window_follows_cwnd {
            match &sessions.series {
                Series::One(store) => warn!(
                    bytes = 2 * largest_frame(store),
                    "--send-window-follows-cwnd: the send window is cwnd + this; a lab flag, not a deployment one"
                ),
                Series::Tree(_) => warn!("--send-window-follows-cwnd: cwnd + two of each series' largest frames; a lab flag"),
            }
            sessions.cwnd_follows = true;
        }
        sessions.advise_tile_names = self.advise_tile_names;
        sessions.stall = self.stall_after_bytes;
        sessions.fill_resumes = self.fill_resumes_after_asks;
        sessions
    }

    pub(super) fn forcing_misses(&self, mut store: FrameStore) -> FrameStore {
        if self.force_pool_reads {
            store.force_pool_reads();
        }
        store
    }
}

/// Warns for each lever that is on, so a lab flag is never mistaken for a deployment.
pub(super) fn apply(mut config: ServeConfig) -> ServeConfig {
    let lab = &config.lab;
    if lab.force_pool_reads {
        warn!("--force-pool-reads: every read reports a miss; this is a lab flag, not a deployment one");
    }
    if lab.hold_sessions {
        warn!("--hold-sessions: no session is answered; this is a lab flag, not a deployment one");
    }
    if let Some(bytes) = lab.stall_after_bytes {
        warn!(bytes, "--stall-after-bytes: every session stalls; this is a lab flag, not a deployment one");
    }
    if lab.reply_repeated_initial {
        warn!("--reply-repeated-initial: a repeated Initial is answered; this is a lab flag, not a deployment one");
    }
    if lab.advise_tile_names {
        warn!("--advise-tile-names: tile names past the slots are advised; this is a lab flag, not a deployment one");
    }
    if lab.fill_resumes_after_asks {
        warn!("--fill-resumes-after-asks: an ask no longer ends a fill; a lab flag, not a deployment one");
    }
    config.tuning.segmentation_offload = lab.segmentation_offload;
    if lab.bbr_every_sample {
        warn!("--bbr-every-sample: BBR's bandwidth filter takes every sample; a lab flag, not a deployment one");
    }
    config.tuning.reply_repeated_initial |= lab.reply_repeated_initial;
    config.tuning.bbr_every_sample |= lab.bbr_every_sample;
    if lab.bbr_delivery_rate {
        warn!("--bbr-delivery-rate: BBR samples a delivery rate per packet's flight; a lab flag, not a deployment one");
    }
    config.tuning.bbr_delivery_rate |= lab.bbr_delivery_rate;
    if let Some(rounds) = lab.bbr_upstream_sample_rounds {
        warn!(rounds, "--bbr-upstream-sample-rounds: quinn's own sample leads BBR's start; a lab flag, not a deployment one");
        config.tuning.bbr_upstream_sample_rounds = rounds;
    }
    if let Some(rounds) = lab.bbr_nominal_start_rounds {
        warn!(rounds, "--bbr-nominal-start-rounds: BBR's start does not wait for its estimate; a lab flag, not a deployment one");
        config.tuning.bbr_nominal_start_rounds = rounds;
    }
    config
}

pub(super) async fn hold_session(incoming: quinn::Incoming) {
    if let Ok(_unanswered) = IncomingSessionFuture::with_quic_incoming(incoming).await {
        std::future::pending::<()>().await;
    }
}
