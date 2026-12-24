/** One visit's row from the page's result, the frames' true digests and the sampled downloader and renderer. */
export function visitRow(r, truth, downloader, kinds, fill) {
  return { fillMs: r.last_frame_ms, frame0Ms: r.received_ms[0], delivered: r.delivered,
    wrong: truth.filter((h, i) => r.digests?.[i] !== h).length, reads: r.stats.mediaReads / fill,
    cpuMs: downloader?.cpu_ms ?? NaN, vcs: downloader?.vcs ?? NaN, rendererMb: kinds.renderer?.pss_mb ?? NaN,
    resumes: r.stats.resumedAt.length };
}
