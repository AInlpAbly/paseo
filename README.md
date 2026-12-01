# Android Live Updates QA, 2026-12-01

Latest implementation revision: `b6b0bb9e306fd00070232ce9240af935481b085c`, Paseo 0.18.2. This branch contains QA evidence separately from the feature PR. [Latest build identity and APK SHA-256](final-smoke/build.json). Earlier extensive runtime evidence under `followup/` was recorded at `5238e31`; the final checks below were recorded after the main merge and review fixes.

## Final revision after review

`b6b0bb9` addresses all three review findings: permission preparation precedes the authoritative task fetch; typed errors select translated UI text and unknown failures use safe fallback text; stop/expiry/replacement tests have unconditional assertions. [Review status](final-smoke/review.json).

- Controller: **27 passed**, [report](final-smoke/tests.json). Root [typecheck](final-smoke/typecheck.log), [lint](final-smoke/lint.json), [format](final-smoke/format.log), and [commit hooks](final-smoke/commit.log) passed.
- Complete final-revision APK [build](final-smoke/apk-review-build.log), [install](final-smoke/install.log), and [signature verification](final-smoke/signature.log) passed.
- Permission race: deny the host's initial notification prompt, follow a running task, leave its new notification permission dialog open, complete the task through the isolated daemon, verify it is idle, then grant permission. The menu shows “This task is no longer running.” and no Live Update is posted. [Recording](final-smoke/permission-review.mp4), [result](final-smoke/permission-result.json), [daemon status before grant](final-smoke/completed-before-grant.json), [notification absence](final-smoke/permission-completed-no-notification.txt).
- Repeat the 42-second daemon stall while the app stays on Home: stale promotion is removed and restored after reconnect. [Result](final-smoke/reconnect-result.json), [script](final-smoke/reconnect.py). Finish the task afterward: the notification disappears without foregrounding the app. [Result](final-smoke/completion-result.json).

- A transport timeout retains safe, translated recovery text in the task menu; retry after reconnection succeeds. The screenshot was visually checked because UIAutomator could not obtain idle state. [Result](final-smoke/safe-error-result.json), [visible error](final-smoke/safe-timeout-error.png), [successful retry](final-smoke/safe-timeout-retry.txt).

![Task completed while permission dialog was open](final-smoke/permission-completed-result.png)

[Short product and maintenance review brief](ADOPTION.md) summarizes the decision, acceptance evidence, remaining device checks, and the plugin alternative.

## Device result and scope

The requester tested the separate `sh.paseo.islandcheck` prototype on a realme phone, reported as “真我 gpt5pro”, Android 16 / realme UI 7.0. They confirmed a small **top-center capsule** and updating local test state. [Dated report and prototype APK hash](user-device-feedback.json), [prototype source](island-check-source). This establishes system support on that phone. It does not establish full Paseo integration there.

The complete Paseo app below was built as the ARM64 release assembly with development package ID `sh.paseo.debug` and local debug signing. Tests used Android 16.1 / API 36.1 on an emulator. Its compact activity is at the top left; these screenshots do not establish realme placement. All daemons used disposable homes and OS-allocated loopback ports. The production daemon was not restarted.

## Fixes found by full-app testing

- `fb77839`: explicitly return `Unit` from the native start bridge. Android's `ComponentName` return could not be serialized by Expo.
- `79c6bea`: close the task menu and switcher after following succeeds; preserve errors on failure.
- `5238e31`: keep React Native request timeout and reconnect timers running while following. A foreground Android service and native tick events alone did not keep those JS timers running after Home. A Headless JS task now shares the foreground service lifetime. Cancellation, replacement, service failure, expiry, and module destruction release it; native cleanup also bounds a stalled JS release. This adds no wake lock or new connection.

The last bug was reproduced by suspending the disposable daemon for 42 seconds while the app stayed on Home. Before the fix it became stale, failed to recover after the daemon resumed, and eventually expired. After the fix the same scenario became stale and then regained promotion without opening the app. [Before: still stale after resume](followup/offline-recovered.txt), [after: recovered](followup/fixed-offline-recovered.txt), [assertions and scenario](followup/reconnect.py), [result](followup/reconnect-result.json).

![After reconnect, app still on Home](followup/fixed-offline-recovered.png)

## Full-app acceptance exercised

- Connect a host, open a running task, use Workspace tabs → task menu → Follow in Live Updates. The notification is `PROMOTED_ONGOING`, both menus close, and Home displays the compact activity.
- Waiting for a daemon permission produces `Input`; approval from a separate client changes it to `Busy` while the app remains on Home. [Earlier complete-app transition evidence](permission-transition.json), [Input](full-app-home-input.png), [Busy](full-app-home-resumed.png). These use the repository fixture.
- Natural fixture completion removes the activity, including while another workspace is open. [Notification absence](followup/complete-from-other-workspace.txt).
- Switching from the fixture host's followed task to a task on a second, real-provider host replaces the notification. The real Codex provider ran `sleep 45`, returned `LIVE_UPDATES_OK`, and became idle. The activity disappeared with the app on Home. [Actual provider transcript](followup/real-provider.json), [running notification](followup/real-working-home.txt), [completion](followup/real-completed.txt), [recording](followup/real-provider.mp4).
- The compact popover body opens the followed task from another workspace. Wait for the system popover to settle before injecting a tap; taps during its entry animation were ignored. [Return to followed workspace](followup/popover-return-a.png). The drawer's content intent was separately checked in the previous run.
- Popover **Stop following** removes the activity while the daemon task stays running. Notification permission revocation also removes it.
- Force-stopping the app removes the notification. A cold launch using the exact same host/agent deep link opens the correct task without restoring following. A notification tap after process death is not applicable once the OS has removed that foreground-service notification. The attempted “Don't keep activities” sample left an Activity in STOPPED state, so it is evidence of warm return, not Activity recreation.
- A 100-second daemon stall removes the activity. Restoring the daemon does not resurrect following. Retrying through the task menu succeeds. [Lifecycle assertions](followup/lifecycle.py), [results](followup/lifecycle-results.json).

- A forced deep-idle sample reported `mState=IDLE`. After 40 seconds, any promoted state had a recent update; leaving idle recovered normal following, and subsequent natural completion removed it. [Command](followup/doze-command.txt), [state](followup/doze-state.txt), [assertions](followup/doze.py), [result](followup/doze-result.json). The screen stayed on during forced idle; this does not model prolonged physical screen-off or OEM battery behavior.

![Real Codex task running while app is backgrounded](followup/real-working-home.png)

![After real task completion](followup/real-completed.png)

## Automated checks and builds

- Follow controller: **19 passed**, [JSON](followup/tests.json).
- Native service: **11 passed**, [JUnit](followup/TEST-sh.paseo.liveupdates.LiveUpdateServiceTest.xml). Native JS-task ownership: **4 passed**, [JUnit](followup/TEST-sh.paseo.liveupdates.FollowTaskTest.xml). [Gradle log](followup/android-tests.log).
- Browser compact task menu and rename flow: **1 passed**, [JUnit](followup/web-tests.xml), [log](followup/web-tests.log), [recording](followup/web-video.webm). It verifies that the Android-only action is absent and existing rename behavior still works.
- Unchanged translation constraints: **41 passed** in the earlier [controller/i18n report](tests-submission.json). Shared trailing accessory: **3 passed** in the earlier [report](menu-tests-final.json). These were not rerun because their files and behavior did not change in the reconnect fix.
- Full repository [typecheck](followup/typecheck-final.log), [lint](followup/lint-final.json), and [format](followup/format-final.log): passed. Commit hooks passed too.
- Complete app [build](followup/apk-build.log), [install](followup/install.log), and [APK signing verification](followup/signature.log): passed.

![Web compact menu preserves existing actions](followup/web-compact-agent-actions-web.png)

Commands, from `packages/app` unless stated:

```sh
npx vitest run src/live-updates/follow.test.ts --bail=1 --reporter=json --outputFile=/tmp/tests.json
E2E_RECORD_VIDEO=1 PLAYWRIGHT_JUNIT_OUTPUT_FILE=/tmp/web-tests.xml npm run test:e2e -- e2e/browser/workspace-tab-switcher-rename.spec.ts --grep 'renames an agent' --reporter=junit
# packages/app/android, with JDK 21 and the Android SDK:
./gradlew :paseo-live-updates:testDebugUnitTest --no-daemon --max-workers=2 -Dorg.gradle.parallel=false
APP_VARIANT=development ./gradlew :app:assembleRelease -PreactNativeArchitectures=arm64-v8a --no-daemon --max-workers=2 -Dorg.gradle.parallel=false
# repository root:
npm run typecheck
npm run lint -- --format json
npm run format
```

Local Gradle calls used an init script to prepend Maven Central and a cache of official `protobuf-java:3.17.2` after dependency TLS failures. That environment workaround is not part of the feature. Robolectric Android 16 tests select Java 21; the Android app still uses Expo's configured compilation target. AOSP System UI, rather than Robolectric's older promotion criteria, supplied the runtime promotion evidence.

The two `*.local.ts` daemon scripts must be temporarily placed under `packages/server/src/server` to resolve their test-utility imports, and removed after launch. Their state files supply allocated ports and disposable daemon PIDs. Device scripts target only `emulator-5582`, with the app already connected to those hosts. Menu coordinates depend on this emulator layout; an error panel changes the follow row's position. The expiry retry was selected from the inspected screenshot before the Doze scenario.

## Platform coverage and release ownership

| Platform | Coverage |
| --- | --- |
| Android | Complete app on API 36.1, fixture and real Codex task, background updates, reconnect/expiry, natural completion, exact task navigation, multiple hosts, permission revocation and process stop. Native notification tests also run on API 35/36. |
| realme Android 16 / UI 7.0 | User-confirmed central island and updating local state in the separate prototype. Full app and OEM battery restrictions are not verified on the physical phone. |
| Browser web | Real Playwright compact menu/rename run with screenshot and recording. |
| iOS | No-op feature module and shared wrapper unit coverage. No native visual run; this host has no iOS simulator toolchain. |
| Desktop macOS / Windows / Linux | Same no-op module; shared browser path covered. No Electron visual run on these systems. |

An existing agent moving between workspaces has not been exercised; the notification uses the unchanged host/agent deep-link contract, with no workspace baked into the URL. Long real-world OEM battery behavior remains device-dependent. Play `specialUse` declaration/review is a publisher release requirement. These compatibility and release limits are recorded; no further requester actions are being awaited before review.

Published text logs redact local checkout/home paths and the machine hostname. Notification excerpts include only this feature's active notification, omitting unrelated device settings. Previous prototype and full-app logs remain for provenance; the latest checks are under `final-smoke/`, and the broader runtime scenarios remain under `followup/`.
