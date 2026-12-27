use super::*;
use crate::{Level, Step};
use std::fs;

const I1: &str = "1.2.826.0.1.7.1.1";
const I2: &str = "1.2.826.0.1.7.1.2";
const I3: &str = "1.2.826.0.1.7.1.3";
const I4: &str = "1.2.826.0.1.7.1.4";

fn first() -> Package {
    Package::series(SERIES, 1, "DOE^JANE", &[(I1, 2), (I2, 1)], 10)
}

fn refused(outcome: &Outcome, says: &str) {
    match outcome {
        Outcome::Refused(why) => assert!(why.contains(says), "refused for {why:?}, not {says:?}"),
        other => panic!("{other:?}, not refused for {says:?}"),
    }
}

/// A series package is stored whole: its bundle placed byte for byte, a row per group in its
/// level's table with the group's own bytes and hash, one audit record; then the status says
/// "stored" and nothing of the package is left in `incoming/`.
#[test]
fn a_series_package_is_placed_recorded_confirmed_and_deleted() {
    let site = Site::new("stored");
    let package = first();
    let name = site.arrive(&package);
    assert_eq!(
        site.receiver().run().unwrap(),
        vec![(name.clone(), Outcome::Stored)]
    );
    assert_eq!(
        fs::read(site.bundle_path(SERIES)).unwrap(),
        package.members.last().unwrap().1
    );
    let rows = site.rows();
    let tables: Vec<&str> = rows.iter().map(|r| r.0.as_str()).collect();
    assert_eq!(tables, ["exam", "series", "instance", "instance"]);
    assert_eq!(rows[0], ("exam".into(), c(STUDY), exam_group("DOE^JANE")));
    assert_eq!(rows[2].1, c(I1));
    assert_eq!(site.audit().len(), 1);
    assert_eq!(site.status(&name), "stored\n");
    assert_eq!(Site::files(&site.incoming), [format!("status/{name}")]);
}

/// What the receiver stores passes the verify tool: the study DB it writes is the one `pacs-verify` reads.
#[test]
fn a_stored_study_passes_the_verify_tool() {
    let site = Site::new("verified");
    site.receive(&first());
    let findings = pacs_verify::verify(&site.root);
    let failed: Vec<_> = findings
        .iter()
        .filter(|f| f.result != pacs_verify::Outcome::Ok)
        .collect();
    assert!(failed.is_empty(), "{failed:?}");
    assert!(findings.iter().any(|f| f.check == "groups"), "{findings:?}");
}

/// Only complete arrivals are taken: a carrier's `.partial` and the receiver's lock are not packages.
#[test]
fn a_partial_arrival_is_not_picked_up() {
    let site = Site::new("partial");
    let receiver = site.receiver();
    fs::write(
        site.incoming.join("x.1.0000000000000000.tar.partial"),
        b"half",
    )
    .unwrap();
    assert!(receiver.pending().unwrap().is_empty());
    let name = site.arrive(&first());
    assert_eq!(receiver.pending().unwrap(), [name]);
}

/// Step 2: a file whose header does not read is taken after every package that does, whatever its name.
#[test]
fn an_unreadable_arrival_is_taken_last() {
    let site = Site::new("order");
    let junk = site.arrive_bytes("0.1.0000000000000000.tar", b"not a tar");
    let package = site.arrive(&first());
    assert!(
        junk < package,
        "the test needs the junk to sort first by name"
    );
    assert_eq!(site.receiver().pending().unwrap(), [package, junk]);
}

/// Step 3: a package whose bytes are not its name's hash is refused, written nowhere, and kept in
/// `refused/` for the resend to be compared with.
#[test]
fn a_package_not_hashing_to_its_name_is_refused_and_kept() {
    let site = Site::new("hash");
    let package = first();
    let mut bytes = package.tar();
    let name = package.name_of(&bytes);
    let last = bytes.len() - 1030;
    bytes[last] ^= 1;
    site.arrive_bytes(&name, &bytes);
    refused(&site.receiver().receive(&name).unwrap(), "hashes to");
    assert!(site
        .status(&name)
        .starts_with("refused the package hashes to"));
    assert!(Site::files(&site.root).is_empty());
    assert_eq!(
        fs::read(site.incoming.join("refused").join(&name)).unwrap(),
        bytes
    );
}

/// A file name outside `<unit>.<revision>.<hash>.tar` is refused by name.
#[test]
fn a_name_outside_the_grammar_is_refused() {
    let site = Site::new("name");
    let bytes = first().tar();
    for (name, says) in [
        ("x.tar", "is not <unit>"),
        (
            &format!("TO.01.{:016x}.tar", xxh3_64(&bytes)),
            "not a number",
        ),
        (&format!("T.1.{:016x}.tar", xxh3_64(&bytes)), "coded UID"),
        ("TO.1.ABCDEF0123456789.tar", "16 lowercase hex"),
    ] {
        site.arrive_bytes(name, &bytes);
        refused(&site.receiver().receive(name).unwrap(), says);
    }
}

/// Step 4: a header in another layout, or naming another unit or revision than the file, is refused.
#[test]
fn a_header_the_name_or_layout_disagrees_with_is_refused() {
    let site = Site::new("header");
    let mut other_layout = first();
    other_layout.header = other_layout.header.replace("layout 2", "layout 1");
    refused(&site.receive(&other_layout), "layout \"1\"");
    let mut other_revision = first();
    other_revision.header = other_revision.header.replace("revision 1", "revision 2");
    refused(&site.receive(&other_revision), "the header names");
    let mut not_coded = first();
    not_coded.header = not_coded
        .header
        .replace(&format!("study {}", c(STUDY)), "study 1.2");
    refused(&site.receive(&not_coded), "is not a coded UID");
    let mut extra_line = first();
    extra_line.header.push_str("sender x\n");
    refused(&site.receive(&extra_line), "6 lines");
    let mut too_long = first();
    too_long.header.push_str(&" ".repeat(5000));
    refused(&site.receive(&too_long), "-byte header");
    let mut not_first = first();
    let header = not_first.header.clone().into_bytes();
    not_first.header = String::new();
    let bytes = tar_of(&[
        (
            not_first.members[0].0.clone(),
            not_first.members[0].1.clone(),
        ),
        ("package".into(), header),
    ]);
    let name = site.arrive_bytes(&not_first.name_of(&bytes), &bytes);
    refused(&site.receiver().receive(&name).unwrap(), "first member");
}

/// A header of kind `update`, which no sender writes, is refused by name; the study stays as stored.
#[test]
fn a_package_of_kind_update_is_refused() {
    let site = Site::new("kind-update");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let rows = site.rows();
    let mut update = Package::addition(SERIES, 2, &[(I3, 1)], 50);
    update.header = update.header.replace("kind addition", "kind update");
    refused(
        &site.receive(&update),
        "kind \"update\": no sender writes it",
    );
    assert_eq!((site.rows(), site.audit().len()), (rows, 1));
}

/// Groups outside layout 2 are refused before anything is placed: a parent directory, an absolute
/// path, a layout-1 path under the study, an unknown file, the bundle among the groups, a group twice.
#[test]
fn a_group_outside_the_layout_is_refused() {
    let site = Site::new("members");
    let (e, s) = (c(STUDY), c(SERIES));
    for (path, says) in [
        ("../x".to_owned(), "not a coded UID"),
        ("/--.0000000000000000".to_owned(), "not a coded UID"),
        (
            format!("{s}/../{s}/---.0000000000000000"),
            "not a coded UID",
        ),
        (
            format!("{e}/--.0000000000000000"),
            "not a group of layout 2",
        ),
        (format!("{s}/run.sh"), "not a group of layout 2"),
        (format!("{s}/series.sbnd.x"), "not a group of layout 2"),
        (format!("{s}/run"), "is not a group"),
    ] {
        let mut p = first();
        p.members.insert(1, (path.clone(), b"x".to_vec()));
        refused(&site.receive(&p), says);
    }
    let mut twice = first();
    twice.members.insert(1, twice.members[0].clone());
    refused(&site.receive(&twice), "appears twice");
    assert!(Site::files(&site.root).is_empty());
}

/// The outer members are `package`, `metadata` and `<S>/series.sbnd`, in that order, and nothing
/// else: a missing metadata, another second member, a layout-1 bundle path, a member after the
/// bundle and a link are each refused.
#[test]
fn an_outer_member_out_of_its_place_is_refused() {
    let site = Site::new("outer");
    let p = first();
    let header = ("package".to_owned(), p.header.clone().into_bytes());
    let metadata = ("metadata".to_owned(), p.metadata());
    let bundle = p.members.last().unwrap().clone();
    let group = p.members[0].clone();
    let layout_1 = (format!("{}/{}", c(STUDY), bundle.0), bundle.1.clone());
    for (members, says) in [
        (vec![header.clone()], "no metadata member"),
        (vec![header.clone(), bundle.clone()], "not \"metadata\""),
        (
            vec![header.clone(), metadata.clone(), layout_1],
            "is not <series>/series.sbnd",
        ),
        (
            vec![header.clone(), metadata.clone(), group.clone()],
            "is not <series>/series.sbnd",
        ),
        (
            vec![header.clone(), metadata.clone(), bundle.clone(), group],
            "a member after the bundle",
        ),
    ] {
        let bytes = tar_of(&members);
        let name = site.arrive_bytes(&p.name_of(&bytes), &bytes);
        refused(&site.receiver().receive(&name).unwrap(), says);
    }
    let mut bytes = p.tar();
    bytes[1024 + 156] = b'2';
    let mut link = tar::Header::new_old();
    link.as_mut_bytes().copy_from_slice(&bytes[1024..1536]);
    link.set_cksum();
    bytes[1024..1536].copy_from_slice(link.as_bytes());
    let name = site.arrive_bytes(&p.name_of(&bytes), &bytes);
    refused(
        &site.receiver().receive(&name).unwrap(),
        "not a regular file",
    );
    assert!(Site::files(&site.root).is_empty());
}

/// Step 5: a group whose bytes are not its name's hash is refused.
#[test]
fn a_group_not_hashing_to_its_name_is_refused() {
    let site = Site::new("group-hash");
    let mut p = first();
    p.members[2].1.push(0);
    refused(&site.receive(&p), "does not hash to its name");
}

/// The metadata member as a plain inner tar, not one zstd frame, is refused by name, though every
/// group in it is whole and hashes to its name; nothing is placed.
#[test]
fn plain_metadata_is_refused() {
    let site = Site::new("plain");
    let p = first();
    let plain = zstd::decode_all(p.metadata().as_slice()).unwrap();
    let bytes = tar_of(&[
        ("package".into(), p.header.clone().into_bytes()),
        ("metadata".into(), plain),
        p.members.last().unwrap().clone(),
    ]);
    let name = site.arrive_bytes(&p.name_of(&bytes), &bytes);
    refused(
        &site.receiver().receive(&name).unwrap(),
        "the metadata member is not a zstd frame",
    );
    assert!(Site::files(&site.root).is_empty());
}

/// A group inside the metadata compressed on its own is refused, even hashing to its name.
#[test]
fn a_group_compressed_on_its_own_is_refused() {
    let site = Site::new("group-zstd");
    let mut p = first();
    let squeezed = zstd::encode_all(exam_group("DOE^JANE").as_slice(), 1).unwrap();
    p.members[0] = (format!("--.{:016x}", xxh3_64(&squeezed)), squeezed);
    refused(&site.receive(&p), "compressed on its own");
}

/// A group member past the group limit is refused before it is read into memory.
#[test]
fn a_group_past_the_limit_is_refused_unread() {
    let site = Site::new("huge");
    let mut p = first();
    p.members[0].1 = vec![0u8; crate::package::MAX_GROUP_LEN as usize + 1];
    refused(
        &site.receive(&p),
        &format!("is {} bytes", crate::package::MAX_GROUP_LEN + 1),
    );
}

/// Metadata that decompresses past its bound is refused, not decompressed whole, though each group
/// in it is under the group limit.
#[test]
fn a_zstd_bomb_is_refused() {
    let site = Site::new("bomb");
    let patient = "J".repeat(crate::package::MAX_METADATA_LEN as usize + 1);
    let p = Package::series(SERIES, 1, &patient, &[(I1, 1)], 10);
    assert!(p.tar().len() < 1 << 20, "the test needs a small package");
    refused(&site.receive(&p), "decompresses past");
}

/// A group holding another UID than the directory it sits in is refused: metadata and pixels
/// must name the same objects.
#[test]
fn a_group_holding_another_uid_than_its_path_is_refused() {
    let site = Site::new("uid");
    let mut p = Package::series(SERIES, 1, "DOE^JANE", &[(I1, 1)], 10);
    let wrong = instance_group(I2, 1);
    let path = p.members[2].0.rsplit_once('.').unwrap().0.to_owned();
    p.members[2] = (format!("{path}.{:016x}", xxh3_64(&wrong)), wrong);
    refused(&site.receive(&p), "holds UID");
}

/// Step 5: a series package must carry one exam group, one series group of its unit, instance
/// groups and one bundle, of its unit.
#[test]
fn a_package_missing_what_its_kind_needs_is_refused() {
    let site = Site::new("set");
    let mut no_bundle = first();
    no_bundle.members.pop();
    refused(&site.receive(&no_bundle), "without its bundle");
    let mut two_bundles = first();
    let second = (format!("{}/series.sbnd", c(SERIES_B)), bundle(3, 10));
    two_bundles.members.push(second.clone());
    refused(&site.receive(&two_bundles), "a member after the bundle");
    let mut other_bundle = first();
    *other_bundle.members.last_mut().unwrap() = second;
    refused(&site.receive(&other_bundle), "the bundle is series");
    let mut no_series_group = first();
    no_series_group.members.remove(1);
    refused(
        &site.receive(&no_series_group),
        "one exam and one series group",
    );
    let mut orphan = first();
    orphan.group(
        format!("{}/{}/priv", c(SERIES), c(I3)),
        record(0x0009_0010, b"LO", b"x"),
    );
    refused(&site.receive(&orphan), "has no instance group");
    let mut no_instances = first();
    no_instances.members.drain(2..4);
    refused(&site.receive(&no_instances), "without instance groups");
    let mut other_series = Package::series(SERIES_B, 1, "DOE^JANE", &[(I1, 1)], 10);
    other_series.header = other_series.header.replace(&c(SERIES_B), &c(SERIES));
    other_series.unit = c(SERIES);
    refused(&site.receive(&other_series), "outside the unit");
}

/// A series package with a second exam group is refused, nothing placed: the patient's identity cannot be
/// whichever of the two groups is recorded last.
#[test]
fn a_package_with_two_exam_groups_is_refused() {
    let site = Site::new("two-exams");
    let mut two_exams = first();
    two_exams.group("--".into(), exam_group("ROE^JOHN"));
    refused(&site.receive(&two_exams), "one exam and one series group");
    assert!(!site.bundle_path(SERIES).exists(), "a refused package's bundle was placed");
}

/// Step 6b: the bundle's frames must be the instance groups' frames, and it must open as v1.
#[test]
fn a_bundle_not_matching_its_instances_or_not_v1_is_refused() {
    let site = Site::new("bundle");
    let mut p = first();
    p.members.last_mut().unwrap().1 = bundle(4, 10);
    refused(&site.receive(&p), "hold 3 frames, the bundle 4");
    let mut p = first();
    p.members.last_mut().unwrap().1[0] = b'X';
    refused(&site.receive(&p), "invalid magic");
    let mut p = first();
    p.members.last_mut().unwrap().1[4] = 2;
    refused(&site.receive(&p), "version 2");
    let mut p = first();
    p.members.last_mut().unwrap().1 = bundle_with(3, 10, r#"{"frameCount": 5}"#);
    refused(&site.receive(&p), "frameCount 5, 3 frames indexed");
    let mut p = first();
    p.members.last_mut().unwrap().1 = bundle_with(3, 10, r#"{"frameCount": 3, "codec": "jxl"}"#);
    refused(&site.receive(&p), "codec \"jxl\"");
}

/// Step 6b reads the staged files back from disk: a staged bundle or group changed after its
/// write is refused, and the serving tree is untouched.
#[test]
fn a_staged_file_changed_after_its_write_is_refused_by_the_read_back() {
    for target in [".sbnd", "/----."] {
        let site = Site::new("readback");
        let name = site.arrive(&first());
        let work = site.incoming.join(format!("{name}.work"));
        let outcome = site.receiver().receive_at(&name, &mut |step| {
            if step == Step::Staged {
                let file = Site::files(&work)
                    .into_iter()
                    .find(|f| f.contains(target))
                    .unwrap();
                let path = work.join(file);
                let mut bytes = fs::read(&path).unwrap();
                let at = bytes.len() - 1;
                bytes[at] ^= 1;
                fs::write(&path, bytes).unwrap();
            }
        });
        refused(&outcome.unwrap(), "reads back");
        assert!(
            Site::files(&site.root).is_empty(),
            "{target}: the serving tree changed"
        );
    }
}

/// An exam group and a bundle each far larger than a page, so a read served by the cache shows.
fn large() -> Package {
    let patient = format!("DOE^{}", "J".repeat(1 << 20));
    Package::series(SERIES, 1, &patient, &[(I1, 1000)], 10)
}

/// Bytes the device served between two steps of one receive, which stores the package.
fn device_reads_between(site: &Site, package: &Package, from: Step, to: Step) -> u64 {
    let name = site.arrive(package);
    let (mut at_from, mut read) = (0, 0);
    let outcome = site.receiver().receive_at(&name, &mut |s| {
        if s == from {
            at_from = device_reads();
        } else if s == to {
            read = device_reads() - at_from;
        }
    });
    assert_eq!(outcome.unwrap(), Outcome::Stored);
    read
}

/// Step 6b reads every staged group and the bundle from the device, not from the page cache their
/// write left them in: between staged and read back, the device serves at least their every byte.
#[test]
fn the_read_back_of_the_staged_files_is_from_the_device() {
    let package = large();
    let staged: u64 = package.members.iter().map(|m| m.1.len() as u64).sum();
    let site = Site::new("readback-device");
    let read = device_reads_between(&site, &package, Step::Staged, Step::ReadBack);
    assert!(
        read >= staged,
        "the device served {read} of {staged} staged bytes"
    );
}

/// Step 8 reads the study DB from the device, not from the page cache its commit left it in:
/// between recorded and verified, the device serves at least the bytes of every group written.
#[test]
fn the_read_back_of_the_study_db_is_from_the_device() {
    let package = large();
    let groups: u64 = package
        .members
        .iter()
        .filter(|m| !m.0.ends_with(".sbnd"))
        .map(|m| m.1.len() as u64)
        .sum();
    let site = Site::new("db-device");
    let read = device_reads_between(&site, &package, Step::Recorded, Step::Verified);
    assert!(
        read >= groups,
        "the device served {read} of {groups} bytes of rows"
    );
}

/// Flips one byte of a stored group's bytes in the study DB file, past SQLite's own checks.
fn corrupt_row(site: &Site, needle: &[u8]) {
    let path = site.study().join(study_db::FILE_NAME);
    let mut bytes = fs::read(&path).unwrap();
    let at = bytes
        .windows(needle.len())
        .position(|w| w == needle)
        .expect("the row is in the file");
    bytes[at] ^= 0x20;
    fs::write(&path, bytes).unwrap();
}

/// Step 8: a study DB whose rows read back wrong from disk is undone: a new study's directory goes;
/// in a stored study the rows and the bundle are the prior ones, with no audit record of the package.
#[test]
fn a_study_db_reading_back_wrong_is_undone() {
    let site = Site::new("db-new");
    let name = site.arrive(&first());
    let outcome = site.receiver().receive_at(&name, &mut |s| {
        if s == Step::Recorded {
            corrupt_row(&site, b"DOE^JANE")
        }
    });
    refused(&outcome.unwrap(), "read back from disk");
    assert!(Site::files(&site.root).is_empty());

    let site = Site::new("db-stored");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let (rows, bundle_before) = (site.rows(), fs::read(site.bundle_path(SERIES)).unwrap());
    let cases = [
        (Package::addition(SERIES, 2, &[(I3, 1)], 50), I3.as_bytes()),
        (
            Package::series(SERIES_B, 1, "ROE^JACK", &[(I3, 1)], 50),
            b"ROE^JACK",
        ),
    ];
    for (package, needle) in cases {
        let name = site.arrive(&package);
        let outcome = site.receiver().receive_at(&name, &mut |s| {
            if s == Step::Recorded {
                corrupt_row(&site, needle)
            }
        });
        refused(&outcome.unwrap(), "reads back as");
        assert_eq!(site.rows(), rows);
        assert_eq!(fs::read(site.bundle_path(SERIES)).unwrap(), bundle_before);
        assert!(!site.bundle_path(SERIES_B).exists());
        assert_eq!(site.audit().len(), 1);
    }
}

/// Step 8 runs SQLite's own integrity check: an index that no longer matches its table, which
/// reading rows by UID never touches, refuses the package.
#[test]
fn a_study_db_failing_its_integrity_check_is_refused() {
    let site = Site::new("integrity");
    let name = site.arrive(&first());
    let outcome = site.receiver().receive_at(&name, &mut |s| {
        if s == Step::Recorded {
            let db = site.db();
            let page: i64 = db
                .query_row(
                    "SELECT rootpage FROM sqlite_schema WHERE name = 'instance_series'",
                    [],
                    |r| r.get(0),
                )
                .unwrap();
            let size: i64 = db.query_row("PRAGMA page_size", [], |r| r.get(0)).unwrap();
            drop(db);
            let path = site.study().join(study_db::FILE_NAME);
            let mut bytes = fs::read(&path).unwrap();
            let index = &mut bytes[((page - 1) * size) as usize..(page * size) as usize];
            let at = index
                .windows(c(SERIES).len())
                .position(|w| w == c(SERIES).as_bytes())
                .unwrap();
            index[at] ^= 1;
            fs::write(&path, bytes).unwrap();
        }
    });
    refused(&outcome.unwrap(), "integrity_check");
    assert!(Site::files(&site.root).is_empty());
}

/// A failed read-back of a package already recorded, sent again, undoes nothing: the rows its
/// first pass stored stay.
#[test]
fn a_failed_read_back_of_a_resend_keeps_the_stored_rows() {
    let site = Site::new("db-resend");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let name = site.arrive(&first());
    let outcome = site.receiver().receive_at(&name, &mut |s| {
        if s == Step::Recorded {
            site.db()
                .execute("UPDATE exam SET xxh3 = '0000000000000000'", [])
                .unwrap();
        }
    });
    refused(&outcome.unwrap(), "reads back as");
    let count: u32 = site
        .db()
        .query_row("SELECT count(*) FROM instance", [], |r| r.get(0))
        .unwrap();
    assert_eq!((count, site.audit().len()), (2, 1));
}

/// An instance stored in one series, sent again in another series' package, is refused; the rows stay.
#[test]
fn an_instance_of_another_series_is_refused() {
    let site = Site::new("moved");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let rows = site.rows();
    let moved = Package::series(SERIES_B, 1, "DOE^JANE", &[(I1, 2)], 10);
    refused(&site.receive(&moved), "belongs to series");
    assert_eq!((site.rows(), site.audit().len()), (rows, 1));
}

/// A private group is stored beside its instance, in its own table, under the instance's UID.
#[test]
fn a_private_group_is_stored_with_its_instance() {
    let site = Site::new("private");
    let mut p = first();
    let private = record(0x0009_0010, b"LO", b"vendor");
    p.group(format!("{}/{}/priv", c(SERIES), c(I1)), private.clone());
    assert_eq!(site.receive(&p), Outcome::Stored);
    let row = study_db::current(&site.db(), Level::Private, &c(I1))
        .unwrap()
        .unwrap();
    assert_eq!((row.series, row.bytes), (Some(c(SERIES)), private));
}

/// The stored revision sent again is "stored" again and changes nothing; an older one is
/// answered without being staged.
#[test]
fn a_resend_of_a_stored_revision_is_stored_without_change() {
    let site = Site::new("resend");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let rows = site.rows();
    assert_eq!(site.receive(&first()), Outcome::Stored);
    assert_eq!((site.rows(), site.audit().len()), (rows.clone(), 1));
    assert_eq!(
        site.receive(&Package::addition(SERIES, 2, &[(I3, 1)], 50)),
        Outcome::Stored
    );
    let merged = fs::read(site.bundle_path(SERIES)).unwrap();
    let name = site.arrive(&first());
    let outcome = site.receiver().receive_at(&name, &mut |s| {
        assert_ne!(s, Step::Staged, "an old revision was staged")
    });
    assert_eq!(outcome.unwrap(), Outcome::Stored);
    assert_eq!(fs::read(site.bundle_path(SERIES)).unwrap(), merged);
}

/// Two packages for one (unit, revision) are an operator's: quarantined at once, never refused.
#[test]
fn another_package_for_a_stored_revision_is_quarantined() {
    let site = Site::new("conflict");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let other = Package::series(SERIES, 1, "DOE^JANE", &[(I1, 2), (I2, 1)], 99);
    let name = site.arrive(&other);
    match site.receiver().receive(&name).unwrap() {
        Outcome::Quarantined(why) => assert!(why.contains("is stored as")),
        other => panic!("{other:?}"),
    }
    assert!(site.incoming.join("quarantine").join(&name).exists());
    assert!(site.status(&name).starts_with("quarantined "));
}

/// A revision past the next is refused until the one before it is stored; then its resend is
/// stored and its refused copy goes.
#[test]
fn a_revision_out_of_order_is_refused_until_its_predecessor_is_stored() {
    let site = Site::new("gap");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let third = Package::addition(SERIES, 3, &[(I4, 1)], 30);
    refused(&site.receive(&third), "after stored revision 1");
    assert_eq!(
        site.receive(&Package::addition(SERIES, 2, &[(I3, 1)], 20)),
        Outcome::Stored
    );
    let name = site.arrive(&third);
    assert_eq!(site.receiver().receive(&name).unwrap(), Outcome::Stored);
    assert!(Site::files(&site.incoming.join("refused")).is_empty());
}

/// A series package past revision 1, a whole-series replacement no sender writes, is refused by
/// name; the series stays as stored.
#[test]
fn a_series_package_past_revision_1_is_refused() {
    let site = Site::new("revision");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let (rows, bundle_before) = (site.rows(), fs::read(site.bundle_path(SERIES)).unwrap());
    let second = Package::series(SERIES, 2, "DOE^JANE", &[(I1, 2), (I3, 1)], 40);
    refused(&site.receive(&second), "no sender replaces a stored series");
    assert_eq!((site.rows(), site.audit().len()), (rows, 1));
    assert_eq!(fs::read(site.bundle_path(SERIES)).unwrap(), bundle_before);
}

/// The same content refused a second time goes to quarantine and an operator: a bug, not the network.
#[test]
fn the_same_content_refused_twice_is_quarantined() {
    let site = Site::new("twice");
    let mut p = first();
    p.members.pop();
    refused(&site.receive(&p), "without its bundle");
    let name = site.arrive(&p);
    assert!(matches!(
        site.receiver().receive(&name).unwrap(),
        Outcome::Quarantined(_)
    ));
    assert!(Site::files(&site.incoming.join("refused")).is_empty());
    assert!(site.incoming.join("quarantine").join(&name).exists());
}

/// A restart removes every work directory and partial status, and takes the packages left at step 3.
#[test]
fn a_restart_removes_work_directories_and_takes_what_is_left() {
    let site = Site::new("restart");
    let name = site.arrive(&first());
    fs::create_dir_all(site.incoming.join(format!("{name}.work/study"))).unwrap();
    fs::create_dir_all(site.incoming.join("status")).unwrap();
    fs::write(site.incoming.join("status/x.partial"), b"st").unwrap();
    let receiver = site.receiver();
    assert_eq!(Site::files(&site.incoming), std::slice::from_ref(&name));
    assert_eq!(receiver.run().unwrap(), [(name, Outcome::Stored)]);
}

/// One receiver per `incoming/`: a second is refused while the first holds it.
#[test]
fn a_second_receiver_on_one_incoming_is_refused() {
    let site = Site::new("lock");
    let _first = site.receiver();
    let second = Receiver::open(&site.root, &site.incoming);
    assert!(format!("{:#}", second.err().unwrap()).contains("another receiver"));
}

/// The root and `incoming/` on two filesystems are refused at open, before any rename could fail.
#[test]
fn incoming_on_another_filesystem_is_refused() {
    let site = Site::new("exdev");
    let shm = Path::new("/dev/shm");
    use std::os::unix::fs::MetadataExt;
    if !shm.is_dir() || fs::metadata(shm).unwrap().dev() == fs::metadata(&site.root).unwrap().dev()
    {
        eprintln!("SKIPPED: the receiver's EXDEV check — no second filesystem at /dev/shm");
        return;
    }
    let incoming = shm.join(format!("receiver-exdev-{}", std::process::id()));
    let got = Receiver::open(&site.root, &incoming);
    let _ = fs::remove_dir_all(&incoming);
    assert!(format!("{:#}", got.err().unwrap()).contains("EXDEV"));
}

/// The latest stored revision sent again is answered "stored" (docs/adr/pacs-receiver.md §3
/// Idempotent), even when another series' package has since replaced its exam group: the resend's
/// rows are not the ones to verify, the stored ones are.
#[test]
fn a_resend_after_another_series_replaced_the_exam_group_is_stored() {
    let site = Site::new("resend-after-exam");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let other = Package::series(SERIES_B, 1, "ROE^JOHN", &[(I3, 1)], 50);
    assert_eq!(site.receive(&other), Outcome::Stored);
    let rows = site.rows();
    assert_eq!(site.receive(&first()), Outcome::Stored);
    assert_eq!(site.rows(), rows);
}

fn instance(n: u32) -> String {
    format!("{SERIES}.{n}")
}

/// A series package whose bundle holds fewer frame digests than frames is refused at the
/// read-back: stored, it would have every later addition to its series refused by the merge.
#[test]
fn a_bundle_with_a_frame_digest_missing_is_refused() {
    let site = Site::new("digest-missing");
    let mut series = Package::series(SERIES, 1, "DOE^JANE", &[(&instance(1), 2)], 10);
    let metadata = serde_json::json!({
        "frameCount": 2, "codec": "htj2k", "min": 10, "max": 12,
        "digests": { "algorithm": "xxh3-64", "frames": ["0000000000000000"] },
    });
    series.members.last_mut().unwrap().1 = bundle_with(2, 10, &metadata.to_string());
    let outcome = site.receive(&series);
    let addition = site.receive(&Package::addition(SERIES, 2, &[(&instance(2), 1)], 40));
    assert!(
        matches!(outcome, Outcome::Refused(_)),
        "a bundle with 1 digest for 2 frames was {outcome:?}; the next addition: {addition:?}"
    );
}

/// Revisions 9 and 10 of one series waiting together are both stored: 9 is taken before 10,
/// though "10" sorts before "9" by name.
#[test]
fn revisions_waiting_together_are_taken_in_revision_order() {
    let site = Site::new("revision-order");
    let series = Package::series(SERIES, 1, "DOE^JANE", &[(&instance(1), 1)], 10);
    assert_eq!(site.receive(&series), Outcome::Stored);
    for n in 2..=8 {
        let addition = Package::addition(SERIES, n, &[(&instance(n), 1)], 10 * n as u8);
        assert_eq!(site.receive(&addition), Outcome::Stored);
    }
    let ninth = site.arrive(&Package::addition(SERIES, 9, &[(&instance(9), 1)], 90));
    let tenth = site.arrive(&Package::addition(SERIES, 10, &[(&instance(10), 1)], 100));
    let ran = site.receiver().run().unwrap();
    assert_eq!(
        ran,
        [(ninth, Outcome::Stored), (tenth, Outcome::Stored)],
        "revisions 9 and 10, waiting together"
    );
}

/// One writer per PACS root: a second receiver on the same root, through another `incoming/`,
/// is refused while the first holds it.
#[test]
fn a_second_receiver_on_one_root_is_refused() {
    let site = Site::new("root-lock");
    let _first = site.receiver();
    let other = site.root.parent().unwrap().join("incoming-2");
    fs::create_dir_all(&other).unwrap();
    let second = Receiver::open(&site.root, &other);
    assert!(
        second.is_err(),
        "a second receiver opened {} beside the first",
        site.root.display()
    );
}

/// A refusal whose undo also fails still names its cause: here the study DB that would not
/// open, not the undo's own error.
#[test]
fn a_refusal_whose_undo_fails_names_its_cause() {
    let site = Site::new("undo-fails");
    let series = Package::series(SERIES, 1, "DOE^JANE", &[(&instance(1), 1)], 10);
    assert_eq!(site.receive(&series), Outcome::Stored);
    let addition = Package::addition(SERIES, 2, &[(&instance(2), 1)], 40);
    let name = site.arrive(&addition);
    let db = site.study().join(study_db::FILE_NAME);
    let previous = site.incoming.join(format!("{name}.work/previous.sbnd"));
    let outcome = site.receiver().receive_at(&name, &mut |s| {
        if s == Step::Placed {
            fs::rename(&db, db.with_extension("aside")).unwrap();
            fs::create_dir(&db).unwrap();
            fs::remove_file(&previous).unwrap();
        }
    });
    match outcome.unwrap() {
        Outcome::Refused(why) => assert!(
            why.contains(study_db::FILE_NAME),
            "refused for {why:?}, which does not name the study DB"
        ),
        other => panic!("{other:?}"),
    }
}

/// On the read-back path too, a refusal whose undo fails still names its cause: the study DB
/// that read back wrong, not the bundle that could not be put back.
#[test]
fn a_read_back_refusal_whose_undo_fails_names_its_cause() {
    let site = Site::new("undo-fails-read-back");
    assert_eq!(site.receive(&first()), Outcome::Stored);
    let name = site.arrive(&Package::addition(SERIES, 2, &[(I3, 1)], 50));
    let previous = site.incoming.join(format!("{name}.work/previous.sbnd"));
    let outcome = site.receiver().receive_at(&name, &mut |s| {
        if s == Step::Recorded {
            corrupt_row(&site, I3.as_bytes());
            fs::remove_file(&previous).unwrap();
        }
    });
    refused(&outcome.unwrap(), "reads back as");
}
