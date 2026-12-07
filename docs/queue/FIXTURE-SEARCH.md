state: done
started: 2026-12-07 16:15 UTC
heartbeat: 2026-12-07 17:20 UTC
by: SC7zGVGp
outputs: this file only (search and propose; no image data committed, no pins added to `lab/av1/data.json`)

## Resume

Done. Nothing open is owed by a session; the choices below are the owner's. To re-read a header, see §Method.

## Method

Extends, does not repeat, `docs/FIXTURES.md` §AV1 data (the missing-content search, the breast-family fetch, the
proof-of-concept gap check, the native colour-stills measurement, and the host probe and wider search of 2026-10-11).
2026-12-07 16:15–17:20 UTC, from a cloud container.

* **Searched by API** (queries: breast ultrasound with video/cine/clip/DICOM; ABUS, ABVS, automated breast
  ultrasound; breast Doppler; breast ultrasound phantom; tomosynthesis; mammography DICOM): Zenodo (`/api/records`,
  4 pages of 25 per query, also with `type=dataset`; the query "breast phantom ultrasound" with `type=dataset` timed out),
  Figshare (`/v2/articles/search`, datasets), Hugging Face (`/api/datasets`), Mendeley Data (`/api/research-data/search`),
  Harvard Dataverse (`/api/search`), Dryad (`/api/v2/search`; one query's answer did not parse), PhysioNet (the list of
  published projects), Synapse (`/repo/v1/search`), grand-challenge (all 264 challenges by API), TCIA's catalogue
  (241 collections, 893 download records), IDC v25 through `idc-index` 0.13.5 / `idc-index-data` 25.0.5 (the newest
  on PyPI on 2026-12-07; v25 was last searched 2026-10-11 with 25.0.0).
* **Searched by web search**: breast ultrasound cine and video sets, ABUS/ABVS sets, colour Doppler breast sets, DBT by
  vendor, vendor and toolkit sample files, and two curated lists read from GitHub
  (`NKI-MedTech-AI/breast-ultrasound-openhub`, `eliasstenhede/open-medical-ultrasound-datasets`, both READMEs at
  their default branch on 2026-12-07).
* **Not searched**: OSF, IEEE DataPort (reached, not queried), Kaggle (its API answers 404 without a token), Stanford
  AIMI (its page renders client-side; nothing parsed).
* **Headers read**: the first 64 KiB of a file by HTTP range, parsed with pydicom 3.0.1 (`stop_before_pixels`,
  `python -I`, scripts outside the download directory), downloads in a new directory under `/home/dardev`, deleted at
  the end. In total 196 608 B of image files, 122 B of an error answer and one 14 KB Python sdist (read as text, never
  run). Licences are quoted from the host's own page or API on 2026-12-07; "the list says" marks a claim taken from a
  curated list and not checked at its source.

Every candidate column: URL or DOI · licence, verbatim · content · frames × size · bits · transfer syntax · Lossy Image
Compression (0028,2110) and derivation · systems · download size · how verified.

## 1. Breast ultrasound cine, B-mode, sound

**No open, sound breast ultrasound cine was found.** What came nearest:

| candidate | licence (verbatim) | content | frames × size | bits | transfer syntax | lossy / derivation | systems | size | verified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ALN-Ultra, Zenodo [10.5281/zenodo.15003119](https://doi.org/10.5281/zenodo.15003119) (2025-03-11) and its replacement [10.5281/zenodo.18483501](https://doi.org/10.5281/zenodo.18483501) (2026-02-04) | `cc-by-4.0`; access `restricted` (a request on Zenodo) | "paired ultrasound images and videos from 257 breast cancer patients" (axillary lymph nodes) | not stated | not stated | not stated; the list says "jpg/avi" | not checked; a video file would be lossy-sourced | not stated | no files listed to the public | page and API only |
| `emelalkim/sampledata`, GitHub release `large_multiframe` | none stated on the release or the repository | "a deidentified ultrasound cine loop in the form of an uncompressed multiframe DICOM image"; anatomy not stated | "a total of 172 frames"; size not stated | not checked | not checked | not checked | one file | "596.7 MB" | release page only; its asset list was refused (GitHub 403), so no header was read |
| Mayo Clinic breast ultrasound videos (J. Digit. Imaging, 2026; code `Poofy1/CADBUSI-Database`) | — | "136,197 breast ultrasound videos" stored as DICOM, GE systems | — | — | — | — | — | — | a web search's summary only; the summary says the data are not publicly available; not checked |
| Paired multi-frame ultrasound images and reports, Mendeley Data `jcx53ry56w` v1 (2026-09-30) | "CC BY 4.0 — Creative Commons Attribution 4.0 International" | "multi-frame ultrasound image sheets" with reports; "Breast (23)" of 256 studies | sheets (montages), not a cine | not checked | not checked | not checked | single centre | the file API listed no files | API only |
| RSNA ATLAS card, Xiang et al., "Deep Learning-assisted Diagnosis of Breast Lesions on Ultrasound Images: Multivendor, Multicenter Dataset" ([10.1148/ryai.220185](https://doi.org/10.1148/ryai.220185)) | "© 2023 by the Radiological Society of North America, Inc." (the card's licence text) | B-mode and colour Doppler; "static images used" | stills | "Image file formats, resolutions … are not specified" | — | — | multivendor, four hospitals | "available from the corresponding author by request" | card read |

Adjacent, not a scanner's cine: raw channel or RF data from which B-mode could be beamformed here — OASBUD, Zenodo
[10.5281/zenodo.545928](https://doi.org/10.5281/zenodo.545928) (`cc-by-nc-4.0`, 100 breast lesions, single acquisitions),
and a breast phantom's plane-wave data, Zenodo [10.5281/zenodo.7986407](https://doi.org/10.5281/zenodo.7986407) (no
licence stated; "220 samples of in-vitro breast phantom ultrasound plane wave data", Verasonics Vantage, L12-5;
7 232 685 005 B). Frames we beamform would test our code, not a vendor's output; neither is open for commercial use.
A Synapse RF database for elastography (`syn25007887`) is of a forearm, not a breast.

## 2. Automated breast ultrasound (ABUS) volumes, sound

**None open.** TDSC-ABUS 2023 is still the only ABUS set, and its terms forbid our use.

| candidate | licence (verbatim) | content | size per volume | bits | format | lossy / derivation | systems | size | verified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TDSC-ABUS 2023, [Dataset page](https://tdsc-abus2023.grand-challenge.org/Dataset/) | Participation page: "All data annotations are released under a CC BY-NC-ND 6.0 license. Teams should sign a data usage agreement before downloading data. Participants should use the data only for the Challenge. Any other use of the data (including redistribution and developing other algorithms) is not allowed." The Dataset page now also says: "The data is publicly available. Link: https://pan.baidu.com/s/1jwC4-BFc3tKtr75lpPNnVg Password: TDSC" | 200 volumes, "Invenia ABUS, GE Healthcare" | "between 843\*546\*270 and 865\*682\*354" | not checked | "The images will be stored in .nrrd files" — an export, not the scanner's DICOM | not checked | one system | not stated | pages read 2026-12-07; the Baidu link not tried (the host reset the connection on 2026-10-05) |
| `tdsc-abus2023-pytorch` 0.2.3, PyPI (a third party's loader) | the package: MIT (code); the data: none | downloads TDSC-ABUS from a Google Drive copy (`https://drive.google.com/uc?id={gdrive_id}` in `utils/downloader.py`) | — | — | `.nrrd` | — | — | — | sdist read as text, not run |

The PyPI loader redistributes what the challenge's own terms forbid redistributing: it grants nothing and should not be
used. Nearest swept volumes stored natively remain IDC's prostate TRUS volumes (`docs/FIXTURES.md`, the wider search).

## 3. Colour (Doppler) breast ultrasound cine, sound

**None found, open or restricted.** Every breast set with Doppler is stills, and all are exports:

| candidate | licence (verbatim) | content | verified |
| --- | --- | --- | --- |
| BUS-UCLM, Mendeley Data `7fvgj4jsp7` | the list says "CC BY NC 3.0"; not checked at source | B-mode + colour Doppler stills, "initially stored in DICOM format and subsequently converted to PNG files" (its paper, via a search summary), Siemens ACUSON S2000 | list and search summary |
| US3M, Kaggle `timesxy/multimodal-breast-ultrasound-dataset-us3m` | the list says "CC BY-NC 4.0"; not checked at source | B-mode, colour Doppler, elastography stills, JPEG | list only |
| BUS-CoT, Figshare [10.6084/m9.figshare.30838715](https://doi.org/10.6084/m9.figshare.30838715) | not checked | 11 439 stills from publications, case studies and open sets, "converted from their original formats" | search summary only |
| IDC v25, CMB-BRCA | "CC BY 4.0" (IDC's `license_short_name`) | 3 breast US series: Philips EPIQ 5G (2 series), iU22 (1); 40 instances, stills (the wider search) | index read 2026-12-07 |

## 4. Breast ultrasound cine in DICOM, lossy-sourced (secondary, function checks only)

**None found.** No public host serves breast ultrasound cine as DICOM, lossy or not: IDC v25 holds none (re-read), TCIA's
catalogue adds no breast ultrasound collection since 2024-10-15 (Breast-Lesions-USG, PNG stills), and the Mayo
collection above is not public. ALN-Ultra (§1) is the only breast video set found with a request route; its format is
not stated, and a video file would be lossy-sourced but not DICOM. The lossy-sourced breast clips the lab already has
(BUVFM, MPEG-4 Part 2 AVI) stay the only breast cine open.

## 5. Breast tomosynthesis: a third vendor, or more reconstruction systems

**No third vendor's tomosynthesis is open.** IDC v25's DBT series are Hologic Selenia Dimensions (EA1141, 3 444 series),
GE Senographe Pristina (379) and GE Senographe Essential's reconstruction box (156 and 142 by software version), plus
VICTRE (2 761, simulated). One new system is open under CC BY, but simulated; one large clinical set is MIT-licensed
but gated by a guestbook, its vendor unread.

| candidate | licence (verbatim) | content | frames × size | bits | transfer syntax | lossy / derivation | systems | size | verified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **VICTRE**, TCIA [10.7937/TCIA.2019.ho23nxaw](https://doi.org/10.7937/TCIA.2019.ho23nxaw), IDC `victre` | "CC BY 3.0" (TCIA's download record and IDC's `license_short_name`) | in silico: "imaged on in-silico versions of DM and DBT systems using fast Monte Carlo x-ray transport" (TCIA's summary); 2 761 "DBT slices" series, 2 994 "Projection images" series | slices: 5–62 a series, one slice a file (Secondary Capture SOP class), 1148×753 and 1421×1024 on the two read; projections: 25 a series, 3000×1500 | 16 of 16 allocated, unsigned (BitsStored; the range used was not measured) | implicit VR little endian (`1.2.840.10008.1.2`), uncompressed | `00`; `DerivationDescription` "float64 to uint16 bit conversion" (slices), "rescaled raw data = 8\*(50+ (pixel-5200)\*0.001469)" (projections); `ConversionType` SYN; `FOR PROCESSING`; Manufacturer "VICTRE" | one simulated system | slices 319 GB in all (one series ~82–166 MB); projections 658 GB | **header read**, three files (two slice series, one projection series) |
| **OMAMA-DB 3D**, Harvard Dataverse [10.7910/DVN/E7GHGE](https://doi.org/10.7910/DVN/E7GHGE) v2.1 (2026-07-17); paper [10.1117/1.JMI.13.6.062205](https://doi.org/10.1117/1.JMI.13.6.062205) | "MIT" (`https://spdx.org/licenses/MIT.html`) | clinical DBT, "Image Count: 67512 Patient Count:15149"; labels "generated through a partnership with deep.health" (the project page) | not checked | not checked | not checked (the project calls them DICOM: "Full 3D DICOM headers") | not checked | not stated; the overview removes "minority manufacturer cases" | `3d.tar` 8 719 502 489 600 B; `3d_only_100_images.tar` 14 354 731 008 B; `3D_ALL_DICOM_HEADERS.pkl.gz` 1 263 985 473 B (MD5 `5cb692a0…50c0`) | API and pages; a download answered "You may not download this file without the required Guestbook response for guestbookID 565." The guestbook requires an email and an institution |
| DBT-2026 (Segmed), medRxiv [10.64898/2026.03.03.25337924](https://doi.org/10.64898/2026.03.03.25337924) | "The dataset is made freely available to researchers for non-commercial projects" | 558 DBT exams with reports | not checked | — | — | — | not checked | — | preprint page; access by a form |
| Breast-Cancer-Screening-DBT, TCIA [10.7937/E4WT-CD02](https://doi.org/10.7937/E4WT-CD02) | "CC BY-NC 4.0" on every download record (re-read) | Hologic, "stored in compressed DICOM format" (its page, via a search summary) | — | — | — | — | the lab's vendor | not checked | licence re-read; the rest known |
| BreasTomo-Synth, Zenodo [10.5281/zenodo.21450435](https://doi.org/10.5281/zenodo.21450435) | `cc-by-4.0` | in silico, made with VICTRE; "ROI … of size 109x109 pixels", TIFF; "Future dataset versions will include the complete DBT images" | not checked | not checked | TIFF | — | VICTRE | `DBT_dataset.zip` 142 946 079 B | API only |
| NEMA's sample breast tomosynthesis images (`medical.nema.org/MEDICAL/Dicom/DataSets/WG15/BreastTomoImage/`, named by DCMTK's test-image list) | — | — | — | — | — | — | — | — | the path redirects to `dicom.nema.org`, which answers 404 for it and for `DataSets/` |

VICTRE's slices are a simulated system's reconstruction, stored as 16-bit integers converted from floating point: sound
by the lab's rule (uncompressed, `00`), but no vendor makes them, the way `mg16_cbis` is
lossless-but-unrepresentative. Their depth after the offset is not measured.

## Hosts that refused

* **Before the network change, 2026-12-07 16:19 UTC** (the container's default environment, limited, no hosts
  listed): the proxy refused the tunnel (CONNECT 403) to `zenodo.org`, `www.cancerimagingarchive.net`,
  `services.cancerimagingarchive.net`, `figshare.com`, `api.figshare.com`, `data.mendeley.com`, `huggingface.co`,
  `physionet.org`, `www.kaggle.com`, `osf.io`, `api.osf.io`, `dataverse.harvard.edu`, `datadryad.org`,
  `grand-challenge.org`, `www.synapse.org`, `drive.google.com`, `www.dropbox.com`, `data.kitware.com`, `www.ebi.ac.uk`,
  `www.dclunie.com`, `dicomlibrary.com`, `springernature.figshare.com`, `data.4tu.nl`, `researchdata.edu.au`,
  `datashare.ed.ac.uk`, `rdr.ucl.ac.uk`, `pan.baidu.com`, `registry.opendata.aws`. Reached: `storage.googleapis.com`,
  `s3.amazonaws.com`, `api.github.com`, `github.com`, `raw.githubusercontent.com`, `pypi.org`.
* **After it** (from 16:28 UTC, a network allowing 30 named data hosts): every host asked for answered. Refusals were
  the hosts' own: Dataverse's guestbook (above); GitHub's release-asset list (403) and the session's GitHub scope
  (`gh api` for a repository outside it, 403); `support.dcmtk.org` (a bot challenge in place of the page);
  `dicom.nema.org` (404 for the sample folders); Kaggle's API (404 without a token).
* **Not tried**: `pan.baidu.com` (TDSC-ABUS), `drive.google.com` (the PyPI loader's copy), `atlas.rsna.org` beyond the one
  card, `pmc.ncbi.nlm.nih.gov` (the Mayo paper).

## For the owner

Nothing found fills need 1, 2, 3 or 4 with data that is both sound and open. **Breast ultrasound cine (1, 3, 4):** no
public host serves breast ultrasound cine as the scanner stored it; every open breast set is stills exported to PNG or
JPEG, or video clips (the BUVFM clips the lab already uses). Two leads are yours to pursue or drop: ALN-Ultra (CC BY 4.0
by its Zenodo record, but access is on request and its videos are probably lossy files, not DICOM), and an
uncompressed 172-frame ultrasound cine posted on GitHub with no licence and no anatomy named (asking its author is the
only way to learn either). **ABUS (2):** TDSC-ABUS remains the only set; its terms say "only for the Challenge" and
forbid redistribution, so it is not usable, and a third-party Python package that downloads it from Google Drive does
not change that. **Tomosynthesis (5):** no third vendor is open. **Usable today:** VICTRE, CC BY 3.0, simulated DBT
slices and projections stored uncompressed and unflagged (header read), which adds a reconstruction system that no
vendor makes; it suits function checks and a depth or bytes reading labelled "simulated", not a vendor verdict.
**Your choices:** (a) whether to fill OMAMA-DB's guestbook, which asks for an email and an institution, to read its
headers (MIT licence, 67 512 clinical DBT images, vendor unknown, probably the dominant US one, so perhaps no new
vendor); (b) whether to request ALN-Ultra; (c) whether VICTRE enters as a simulated set; (d) the non-commercial sets
(DBT-2026, Breast-Cancer-Screening-DBT, OASBUD, BUS-UCLM, US3M), listed so you can decide, not usable under the rule
today. The earlier routes stand: a partner's native DICOM under an agreement, or phantom cine recorded uncompressed on
two vendors' scanners.
