// `?arm=fetch` is S's reader (fetch.js); any other arm is the downloader's (page.js).
await import(new URLSearchParams(location.search).get("arm") === "fetch" ? "./fetch.js" : "./page.js");
