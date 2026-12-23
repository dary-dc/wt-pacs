onmessage = async (e) => { try { const m = await import("/mod.js" + e.data); postMessage("ok " + m.x); } catch (e) { postMessage("err " + e.message); } };
