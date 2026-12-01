# Android Live Updates: review brief

Prepared 2026-12-02 for [Discussion #9455](https://github.com/getpaseo/paseo/discussions/9455). The reference implementation is the closed [PR #11596](https://github.com/getpaseo/paseo/pull/11596), revision `b6b0bb9`. This note proposes a product boundary and indexes existing evidence; it reports no new device testing or acceptance by the maintainer.

## The decision

Would Paseo support explicitly following one active coding task outside the app, either through a compact task-menu action or a reusable native capability for plugins?

The benefit is seeing whether work is ongoing or waiting for input while using another app. Ordinary completion/permission pushes report events; they do not provide a continuously visible current state. The intended scope is work the user actively chooses to monitor, with an explicit stop action and a finite lifetime. Automatic promotion of every agent, chat message, or unattended scheduled job is outside this proposal.

This maps to Paseo's [documented focus on understanding agent state across devices](https://github.com/getpaseo/paseo/blob/main/docs/product.md). It still needs a product decision: fitting that goal does not by itself justify another core feature.

## What is already demonstrated

| Acceptance question | Evidence and limits |
| --- | --- |
| Does the requested small central capsule exist on the reported phone? | [User report](user-device-feedback.json): a separate prototype displayed it on realme Android 16 / UI 7.0. Full Paseo on that physical phone is unverified. |
| Does full Paseo update status outside the app? | [Input](full-app-home-input.png) and [Busy](full-app-home-resumed.png) after daemon permission approval. These earlier full-app captures show the emulator's top-left chip, not realme's central capsule. |
| Does a real coding task end correctly? | [Codex recording](followup/real-provider.mp4) and [provider transcript](followup/real-provider.json), recorded at `5238e31`. [Final-revision completion result](final-smoke/completion-result.json). |
| Does stale status recover or disappear? | [Final-revision reconnect result](final-smoke/reconnect-result.json), plus [expiry and lifecycle results](followup/lifecycle-results.json) from `5238e31`. |
| Can failure and permission races mislead the user? | [Final permission-dialog race](final-smoke/permission-result.json), [safe error and retry](final-smoke/safe-error-result.json), and [controller regression tests](final-smoke/tests.json). |
| Are all target devices and platforms ready to ship? | No. Full physical-device integration, extended screen-off/OEM battery behavior, and iOS/Electron visual QA remain unverified. [Full coverage and provenance](README.md). |

## Maintenance boundary

The reference uses the existing host connection, task snapshot, and host/agent deep link. The diff adds no daemon or wire-protocol changes. Its Android module, controller, compact-menu action, translations, and tests are the main maintenance areas.

Following is explicitly user-selected. The [native service](https://github.com/AInlpAbly/paseo/blob/b6b0bb9e306fd00070232ce9240af935481b085c/packages/app/modules/paseo-live-updates/android/src/main/java/sh/paseo/liveupdates/LiveUpdateService.kt) requests refresh every 10 seconds, removes promotion after 30 seconds without confirmed status, and expires after 90 seconds. Native timing and Android process scheduling are not guarantees under prolonged device sleep. The [adapter](https://github.com/AInlpAbly/paseo/blob/b6b0bb9e306fd00070232ce9240af935481b085c/packages/app/src/live-updates/native.android.ts) keeps React Native timers available only while following. There is no added wake lock, second socket, vendor SDK, or overlay permission. Battery consumption has not been measured; these choices do not establish that it is negligible.

Notification content includes the selected task title and a coarse state, with private lock-screen visibility. It does not include the transcript or permission payload. Task titles can themselves be sensitive, so content visibility remains a product consideration.

Android [Live Updates guidance](https://developer.android.com/develop/ui/views/notifications/live-update) calls for an ongoing activity the user chose to monitor and benefits from watching as it changes. Our proposed boundary is intended to follow that guidance; it does not establish platform approval of this use case. The existing `specialUse` foreground service also needs the publisher's [Play Console review](https://developer.android.com/develop/background-work/services/fgs/service-types#special-use). System/OEM promotion and placement are outside the app's control.

## A plugin alternative needs a native decision

The [published notification API](https://github.com/getpaseo/paseo/blob/main/public-docs/plugins/reference.md#notifications) exposes `server.notifications.send()` and tap handling. Its documented input has no ongoing-activity start/update/end lifecycle or promotion controls. Repeated normal pushes would not provide the requested small persistent island.

A reusable app-owned ongoing-activity lifecycle could let a plugin choose which task to follow. That is a possible design direction, not an implemented plugin or a claim that native maintenance disappears. The app would still own permissions, native lifecycle, stale-state cleanup, and platform behavior. The maintainer can decide whether that boundary has enough shared value before any further API work.

The next useful evidence is independent users describing this workflow, plus physical full-app compatibility reports. Existing tests and code lower the cost of evaluation; they do not establish demand, a release commitment, or acceptance of the current design.
