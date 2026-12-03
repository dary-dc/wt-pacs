# FINGER-SCROLL-REVIEW probes, 2026-12-03 (measured in a container)

rig-probe.mjs: client/viewer/touch.js under node with the row's own test rig (fake pointer events, refreshes run by hand); copy touch.js beside it.
Output at claude/finger-scroll 4f32109c4:

    {"zigzag_no_leap":true,"after_external_jump_to_200":100,"pinch_left_finger_moves":10,"after_all_up_scroll":20,
     "second_finger_stops_at":3,"pose_jump":false,"pinch_cancel_left":10,"pen":10,"one_slice":[0,0],"strokes_add":60}

break.mjs: NODE_PATH=$(npm root -g) node break.mjs <merged checkout>, after cargo build --release -p pack-series -p series-server.
Fixture and limits: headless Chromium (playwright 1.56), 412 x 915 CSS px, hasTouch and isMobile, touches through CDP
Input.dispatchTouchEvent; one synthetic HTJ2K series of 280 slices, every slice the contract's grey frame; no phone, no real finger,
no optimal-quality pair (so no Lossless slice in the page). Output on 8fb744110 (release-next db1802116 + finger-scroll):

    A  flick of 800 px lifted, slider set to 250 five refreshes later: atLift 8, slider 249, settled 100   <- M1
    B  finger off the bottom edge, touch cancelled: from 100, 105 at the cancel, settled 105 (stops where it stands)
    C  viewport turned 412x915 -> 915x412 mid-gesture: 80 px moved 10 slices, as wanted
    D  the page cannot scroll (scrollHeight 915 = innerHeight); a gesture after scrollTo moves 10 slices for 80 px
    E  drag begun on the cine button and run over the picture: no slice, cine not started
    E2 drag begun on the slider: the slider's own rule (14 slices), touch.js not involved
    F  pinch, one finger lifted, the other moved 320 px: no slice
    G  60 zigzag moves of 50 to 350 px, one record a refresh: 0 leaps
    page errors: none
