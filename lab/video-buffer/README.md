# What a `<video>` keeps, against the bytes on the wire

The cell of [`docs/client/evidence/what-the-browser-keeps-for-a-video.md`](../../docs/client/evidence/what-the-browser-keeps-for-a-video.md):
headless Chromium plays a clip by a plain `src` and by Media Source, from `h3_server.py` (aioquic, HTTP/3 on loopback), and
each step's `buffered` is written beside the requests the server answered and the UDP bytes it sent.

```bash
python3 -m venv venv && venv/bin/pip install aioquic          # 1.10.0 in the first run
OUT=data lab/av1/fetch_data.sh usb_cine usb_cine_long
lab/video-buffer/clips.sh data www                              # cine.mp4, cine-frag.mp4, long-frag.mp4, cell.html
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -keyout key.pem -out cert.pem \
  -days 7 -subj /CN=localhost -addext subjectAltName=DNS:localhost
openssl x509 -in cert.pem -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64 > spki
node lab/video-buffer/cell.mjs --root www --python venv/bin/python --cert cert.pem --key key.pem \
  --spki "$(cat spki)" --rows rows.jsonl --seed 1 --rounds 3
```

`sent` and `server.log` are written beside `www`. Behaviour and bytes only: nothing here is a phone's time.
