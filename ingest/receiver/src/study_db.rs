//! The study DB: a table per level, a group's bytes and XXH3 keyed by its coded UID, and an audit
//! table (docs/adr/pacs-receiver.md §4).

use crate::group;
use crate::package::{Group, Header, Kind, Level};
use ::study_db::hash_text;
pub use ::study_db::FILE_NAME;
use anyhow::{bail, ensure, Context, Result};
use rusqlite::{params, Connection, OptionalExtension, Transaction, TransactionBehavior};
use std::collections::BTreeMap;
use std::fs::File;
use std::path::Path;
use xxhash_rust::xxh3::xxh3_64;

#[derive(Debug, Clone, PartialEq)]
pub struct Row {
    pub level: Level,
    pub uid: String,
    pub series: Option<String>,
    pub hash: u64,
    pub bytes: Vec<u8>,
}

impl Row {
    fn of(group: &Group) -> Self {
        let series = match group.level {
            Level::Exam => None,
            Level::Series => Some(group.uid.clone()),
            Level::Instance | Level::Private => group.series.clone(),
        };
        Row {
            level: group.level,
            uid: group.uid.clone(),
            series,
            hash: group.hash,
            bytes: group.bytes.clone(),
        }
    }
}

/// What one transaction did, enough to check it from disk and to undo it.
#[derive(Debug, Default)]
pub struct Change {
    pub prior: Vec<Row>,
    pub written: Vec<Row>,
    pub removed: Vec<(Level, String)>,
    pub unit: String,
    pub revision: u32,
    /// False when the package was already recorded: nothing to undo.
    pub recorded: bool,
}

/// Where a package's (unit, revision) stands against what the study DB holds.
#[derive(Debug, PartialEq)]
pub enum Seen {
    New { last: u32 },
    Stored { hash: u64, latest: bool },
}

pub fn create(path: &Path) -> Result<()> {
    ::study_db::create(&open(path)?).context("create the study DB")
}

pub fn open(path: &Path) -> Result<Connection> {
    let db = Connection::open(path).with_context(|| format!("open {}", path.display()))?;
    db.pragma_update(None, "journal_mode", "WAL")?;
    db.pragma_update(None, "synchronous", "FULL")?;
    db.busy_timeout(std::time::Duration::from_secs(5))?;
    Ok(db)
}

pub fn seen(db: &Connection, unit: &str, revision: u32) -> Result<Seen> {
    let last: Option<u32> = db.query_row(
        "SELECT max(revision) FROM audit WHERE unit = ?1",
        [unit],
        |r| r.get(0),
    )?;
    let hash: Option<String> = db
        .query_row(
            "SELECT xxh3 FROM audit WHERE unit = ?1 AND revision = ?2",
            params![unit, revision],
            |r| r.get(0),
        )
        .optional()?;
    Ok(match hash {
        Some(hash) => Seen::Stored {
            hash: u64::from_str_radix(&hash, 16)?,
            latest: last == Some(revision),
        },
        None => Seen::New {
            last: last.unwrap_or(0),
        },
    })
}

/// Step 7, in one transaction. A series package replaces its series' rows whole; an update replaces
/// rows that exist. The same (unit, revision, hash) already recorded writes nothing.
pub fn record(
    db: &mut Connection,
    header: &Header,
    package: &str,
    hash: u64,
    groups: &[Group],
) -> Result<Change> {
    let tx = db.transaction_with_behavior(TransactionBehavior::Immediate)?;
    let written: Vec<Row> = groups.iter().map(Row::of).collect();
    let mut change = Change {
        unit: header.unit.clone(),
        revision: header.revision,
        ..Change::default()
    };
    match seen(&tx, &header.unit, header.revision)? {
        Seen::Stored { hash: stored, .. } if stored == hash => {
            change.written = written
                .iter()
                .filter_map(|row| current(&tx, row.level, &row.uid).transpose())
                .collect::<Result<_>>()?;
            return Ok(change);
        }
        Seen::New { last } if last + 1 == header.revision => change.recorded = true,
        other => bail!(
            "revision {} of {} against {other:?}",
            header.revision,
            header.unit
        ),
    }
    let mut prior = BTreeMap::new();
    for row in &written {
        if let Some(old) = current(&tx, row.level, &row.uid)? {
            if header.kind == Kind::Update && row.level == Level::Instance {
                keeps_bundle_layout(&old, row)?;
            }
            prior.insert((row.level.table(), row.uid.clone()), old);
        } else if header.kind == Kind::Update {
            bail!("no current {} {} to update", row.level.table(), row.uid);
        }
    }
    if header.kind == Kind::Series {
        for level in [Level::Instance, Level::Private] {
            for old in in_series(&tx, level, &header.unit)? {
                prior.entry((level.table(), old.uid.clone())).or_insert(old);
            }
            tx.execute(
                &format!("DELETE FROM {} WHERE series = ?1", level.table()),
                [&header.unit],
            )?;
        }
    }
    for row in &written {
        if let Some(old) = prior.get(&(row.level.table(), row.uid.clone())) {
            ensure!(
                old.series == row.series,
                "{} {} belongs to series {:?}, not {:?}",
                row.level.table(),
                row.uid,
                old.series,
                row.series
            );
        }
        upsert(&tx, row)?;
    }
    let mut lines = Vec::new();
    for row in &written {
        let old = prior
            .get(&(row.level.table(), row.uid.clone()))
            .map(|o| hash_text(o.hash));
        if old.as_deref() != Some(&hash_text(row.hash)) {
            lines.push(format!(
                "{} {} {} {}",
                row.level.table(),
                row.uid,
                old.as_deref().unwrap_or("-"),
                hash_text(row.hash)
            ));
        }
    }
    for ((table, uid), old) in &prior {
        if !written
            .iter()
            .any(|w| w.level == old.level && &w.uid == uid)
        {
            lines.push(format!("{table} {uid} {} -", hash_text(old.hash)));
            change.removed.push((old.level, uid.clone()));
        }
    }
    let kind = header.kind.name();
    tx.execute(
        "INSERT INTO audit (at, package, kind, unit, revision, xxh3, changes) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)",
        params![unix_now(), package, kind, header.unit, header.revision, hash_text(hash), lines.join("\n")],
    )?;
    tx.commit().context("commit")?;
    change.prior = prior.into_values().collect();
    change.written = written;
    Ok(change)
}

/// The series' bundle holds an instance's frames in display order, so an update may not change either.
fn keeps_bundle_layout(old: &Row, new: &Row) -> Result<()> {
    ensure!(
        group::number_of_frames(&old.bytes)? == group::number_of_frames(&new.bytes)?
            && group::instance_number(&old.bytes)? == group::instance_number(&new.bytes)?,
        "an update changes instance {}'s Number of Frames or Instance Number, which its series' bundle follows",
        new.uid
    );
    Ok(())
}

/// Step 6b for an addition: the exam and series groups are the stored ones, and its instances
/// are new to the study, unless this package is the one that recorded them.
pub fn check_addition(db: &Connection, groups: &[Group], recorded: bool) -> Result<()> {
    for g in groups {
        let stored = current(db, g.level, &g.uid)?;
        match g.level {
            Level::Exam | Level::Series => ensure!(
                stored.is_some_and(|r| r.hash == g.hash),
                "the addition's {} group is not the stored one",
                g.level.table()
            ),
            Level::Instance | Level::Private => ensure!(
                recorded || stored.is_none(),
                "{} {} is already stored",
                g.level.table(),
                g.uid
            ),
        }
    }
    Ok(())
}

/// Step 8: the file's cached pages dropped, a new connection, every row the change wrote re-hashed.
pub fn verify(path: &Path, change: &Change) -> Result<()> {
    drop_db_cache(path)?;
    let db = open(path)?;
    let check: String = db.query_row("PRAGMA integrity_check", [], |r| r.get(0))?;
    ensure!(check == "ok", "integrity_check: {check}");
    for row in &change.written {
        let got = current(&db, row.level, &row.uid)?
            .with_context(|| format!("{} {} is not in the study DB", row.level.table(), row.uid))?;
        ensure!(
            got.hash == row.hash && xxh3_64(&got.bytes) == row.hash && got.series == row.series,
            "{} {} reads back as {} with bytes hashing to {}, not {}",
            row.level.table(),
            row.uid,
            hash_text(got.hash),
            hash_text(xxh3_64(&got.bytes)),
            hash_text(row.hash)
        );
    }
    for (level, uid) in &change.removed {
        ensure!(
            current(&db, *level, uid)?.is_none(),
            "{} {uid} was removed and reads back",
            level.table()
        );
    }
    Ok(())
}

/// R after step 7: the rows as they were, and no audit record of the package.
pub fn restore(path: &Path, change: &Change) -> Result<()> {
    if !change.recorded {
        return Ok(());
    }
    let mut db = open(path)?;
    let tx = db.transaction_with_behavior(TransactionBehavior::Immediate)?;
    for row in &change.written {
        tx.execute(
            &format!("DELETE FROM {} WHERE uid = ?1", row.level.table()),
            [&row.uid],
        )?;
    }
    for row in &change.prior {
        upsert(&tx, row)?;
    }
    tx.execute(
        "DELETE FROM audit WHERE unit = ?1 AND revision = ?2",
        params![change.unit, change.revision],
    )?;
    tx.commit().context("commit the restore")
}

pub fn drop_db_cache(path: &Path) -> Result<()> {
    let mut wal = path.as_os_str().to_owned();
    wal.push("-wal");
    for file in [path.as_os_str(), wal.as_os_str()] {
        match File::open(file) {
            Ok(f) => from_disk::drop_cached(&f).context("drop the study DB's pages")?,
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => {}
            Err(e) => return Err(e).context("open the study DB to drop its pages"),
        }
    }
    Ok(())
}

pub fn current(db: &Connection, level: Level, uid: &str) -> Result<Option<Row>> {
    db.query_row(
        &format!(
            "SELECT uid, series, xxh3, bytes FROM {} WHERE uid = ?1",
            level.table()
        ),
        [uid],
        |r| {
            Ok((
                r.get::<_, String>(0)?,
                r.get(1)?,
                r.get::<_, String>(2)?,
                r.get(3)?,
            ))
        },
    )
    .optional()?
    .map(|(uid, series, hash, bytes)| {
        Ok(Row {
            level,
            uid,
            series,
            hash: u64::from_str_radix(&hash, 16)?,
            bytes,
        })
    })
    .transpose()
}

pub fn in_series(db: &Connection, level: Level, series: &str) -> Result<Vec<Row>> {
    let mut uids = db.prepare(&format!(
        "SELECT uid FROM {} WHERE series = ?1",
        level.table()
    ))?;
    let uids: Vec<String> = uids
        .query_map([series], |r| r.get(0))?
        .collect::<rusqlite::Result<_>>()?;
    uids.iter()
        .map(|uid| current(db, level, uid)?.context("a row vanished while it was read"))
        .collect()
}

fn upsert(tx: &Transaction, row: &Row) -> Result<()> {
    tx.execute(
        &format!(
            "INSERT OR REPLACE INTO {} (uid, series, xxh3, bytes) VALUES (?1, ?2, ?3, ?4)",
            row.level.table()
        ),
        params![row.uid, row.series, hash_text(row.hash), row.bytes],
    )?;
    Ok(())
}

fn unix_now() -> i64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |d| d.as_secs() as i64)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::tests::{device_reads, scratch};

    /// Step 8 reads the study DB from the device, not the page cache: right after the write that
    /// cached it, the verification has the whole row read from the device again.
    #[test]
    fn the_study_db_is_verified_from_the_device() {
        let path = scratch("db-from-disk").join(FILE_NAME);
        create(&path).unwrap();
        let bytes = vec![1u8; 256 * 1024];
        let hash = xxh3_64(&bytes);
        let db = open(&path).unwrap();
        db.execute(
            "INSERT INTO exam VALUES ('TO', NULL, ?1, ?2)",
            params![hash_text(hash), bytes],
        )
        .unwrap();
        let row = current(&db, Level::Exam, "TO").unwrap().unwrap();
        let change = Change {
            written: vec![row],
            ..Change::default()
        };
        let before = device_reads();
        verify(&path, &change).unwrap();
        assert!(
            device_reads() - before >= bytes.len() as u64,
            "the row was read from the cache"
        );
    }
}
