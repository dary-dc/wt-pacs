# Lists every US instance of the three collections whose clips are labelled colour, and reads each header
# up to the pixel data: labels only, no pixel byte is fetched. Output: headers.jsonl.
import concurrent.futures as cf, io, json, re, sys, urllib.request
import duckdb, idc_index_data, pydicom

COLLECTIONS = ("b_mode_and_ceus_liver", "cmb_crc", "cptac_ucec")
BUCKET = "https://idc-open-data.s3.amazonaws.com"
PIXEL_TAG = b"\xe0\x7f\x10\x00"


def get(url, first=None, last=None):
    req = urllib.request.Request(url)
    if first is not None:
        req.add_header("Range", f"bytes={first}-{last}")
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read(), r.headers
        except Exception:
            if attempt == 4:
                raise


def keys(uuid):
    out, token = [], None
    while True:
        q = f"{BUCKET}/?list-type=2&prefix={uuid}/" + (f"&continuation-token={urllib.parse.quote(token)}" if token else "")
        body, _ = get(q)
        text = body.decode()
        out += [(k, int(s)) for k, s in re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", text)]
        m = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", text)
        if not m:
            return out
        token = m.group(1)


def header(series, key, size):
    url = f"{BUCKET}/{key}"
    span = 1 << 16
    while True:
        buf, _ = get(url, 0, min(span, size) - 1)
        at = buf.find(PIXEL_TAG, 132)
        if at >= 0 or span >= size:
            break
        span *= 4
    ds = pydicom.dcmread(io.BytesIO(buf), stop_before_pixels=True, force=True)
    explicit = not ds.file_meta.TransferSyntaxUID == pydicom.uid.ImplicitVRLittleEndian
    return dict(
        collection=series["collection_id"], model=series["ManufacturerModelName"],
        series=series["SeriesInstanceUID"], patient=series["PatientID"], key=key, size=size,
        sop=str(ds.get("SOPInstanceUID", "")), tsuid=str(ds.file_meta.TransferSyntaxUID),
        photometric=str(ds.get("PhotometricInterpretation", "")), frames=int(ds.get("NumberOfFrames", 1) or 1),
        rows=int(ds.Rows), cols=int(ds.Columns), samples=int(ds.SamplesPerPixel), bits=int(ds.BitsAllocated),
        planar=int(ds.get("PlanarConfiguration", 0) or 0), lossy=str(ds.get("LossyImageCompression", "")),
        lossy_method=str(ds.get("LossyImageCompressionMethod", "")), image_type="\\".join(ds.get("ImageType", [])),
        regions=[str(r.get("RegionDataType", "")) for r in ds.get("SequenceOfUltrasoundRegions", [])],
        pixel_offset=at + (12 if explicit else 8),
    )


def main(out):
    con = duckdb.connect()
    q = (f"select collection_id, ManufacturerModelName, SeriesInstanceUID, PatientID, crdc_series_uuid "
         f"from '{idc_index_data.IDC_INDEX_PARQUET_FILEPATH}' where Modality = 'US' and collection_id in {COLLECTIONS}")
    series = con.sql(q).df().to_dict("records")
    jobs = [(s, k, n) for s in series for k, n in keys(s["crdc_series_uuid"]) if k.endswith(".dcm")]
    print(len(series), "series,", len(jobs), "instances", file=sys.stderr)
    with cf.ThreadPoolExecutor(32) as pool, open(out, "w") as f:
        for row in pool.map(lambda j: header(*j), jobs):
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    import urllib.parse
    main(sys.argv[1])
