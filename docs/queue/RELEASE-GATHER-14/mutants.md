# Each review's mutants on the joined tree 2f8743772 (measured, a cloud container, release build / Node 22)

1029: acs.sh -> acs.log (M3 M7 M8 killed, M9 survives as its review says).
1026: ewb.py removed|acks|insend, cargo test --release --lib -- exact -> ewb.log (each killed by its named test).
1034, 1037: dl-mutants.sh -> dl-mutants.log (each fails the test its review names; the last fails by TypeError, as reviewed).
