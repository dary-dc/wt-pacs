/** The full-screen control: the whole page by the browser's Fullscreen API, hidden where it offers none. client/README.md §The viewer, *Full screen* */
export function fullScreenOn(button, doc = document) {
  button.hidden = !doc.fullscreenEnabled;
  const follow = () => {
    const on = Boolean(doc.fullscreenElement);
    button.setAttribute("aria-pressed", String(on));
    button.title = on ? "Leave full screen (f)" : "Full screen (f)";
  };
  doc.addEventListener("fullscreenchange", follow);
  follow();
  // Only from the reader's press or key: the API refuses a request without transient activation.
  const toggle = async () => {
    if (button.hidden) return;
    await (doc.fullscreenElement ? doc.exitFullscreen() : doc.documentElement.requestFullscreen({ navigationUI: "hide" })).catch(() => {});
  };
  button.onclick = toggle;
  return toggle;
}
