use super::*;
use crate::Step;
use std::fs;

fn instance(n: u32) -> String {
    format!("{SERIES}.{n}")
}

/// A series package whose bundle holds fewer frame digests than frames is refused at the
/// read-back: stored, it would have every later addition to its series refused by the merge.
#[test]
#[ignore = "defect: check_frames never checks one digests.frames entry per frame"]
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
#[ignore = "defect: pending sorts by file name, so revision 10 is taken before 9 and refused"]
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
#[ignore = "defect: the lock is incoming/.lock, so two receivers on one root both open"]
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
#[ignore = "defect: store's `self.unplace(&placed)?` replaces the refusal's cause with the undo's error"]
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
