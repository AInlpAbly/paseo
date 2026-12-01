# Android Live Updates QA, 2026-12-01

Latest implementation revision: `79c6beaf6d712f352f1319d87507d3e447f1c478`. Initial controller/service checks were run at `ee448ea94a4343771c3e52dceaa374bbd6e11458`; native tests were rerun after the bridge fix and menu checks after the final UI change. Base: `1969fb3`, Paseo 0.18.2.

This evidence branch is separate from the proposed app change. It contains automated results, emulator screenshots from an isolated native service test app, and a user report about a separate notification prototype. Neither prototype is the full Paseo app. A later full-app emulator run is documented separately below.

## User device result

The requester installed `sh.paseo.islandcheck` on their realme phone, reported as “真我 gpt5pro”, running Android 16 / realme UI 7.0. They reported that the validation APK displayed a small capsule at the **top center**, and that its state updated. See [the dated feedback and APK hash](user-device-feedback.json).

The prototype shows local test states: working, then input after 15 seconds, then removes the notification after 60 seconds. [Source](island-check-source) is included. It uses standard Android promoted ongoing notifications and short critical text, without a vendor SDK. It does not connect to a daemon and does not use the foreground service in the proposed app change. The result establishes device support for this notification style; full Paseo integration remains unverified on the phone.

## Automated checks

- Application follow controller and i18n resources: [56 tests passed](tests-submission.json), [console output](tests-submission.log).
- Existing workspace tab trailing accessory suite: [3 tests passed](menu-tests.json), [console output](menu-tests.log).
- Actual Expo module native service: [11 tests passed](android-tests.xml), [Gradle output](android-tests-final.log). This includes Android 15 and 16 notification fields, exact task PendingIntent, stale status, expiry, stop and canceled-start races, and notification permission revocation.
- [Repository typecheck](typecheck-submission.log), [lint](lint-submission.json), and [format](format-final.log) passed.

Commands:

```sh
# From packages/app
npx vitest run src/live-updates/follow.test.ts src/i18n/resources.test.ts --bail=1 --reporter=json --outputFile=/tmp/tests-submission.json
npx vitest run src/screens/workspace/workspace-tab-trailing-accessory.test.tsx --bail=1 --reporter=json --outputFile=/tmp/menu-tests.json
# From packages/app/android, with JDK 21 and Android SDK installed
./gradlew :paseo-live-updates:testDebugUnitTest --no-daemon --max-workers=2 -Dorg.gradle.parallel=false
# From repo root
npm run typecheck
npm run lint -- --format json
npm run format
```

The local Gradle run also used an init script to prepend Maven Central and a local cache of the official Maven artifact `protobuf-java:3.17.2`, plus HTTP timeouts, after dependency TLS failures. This environment workaround is not part of the proposed code change. Robolectric's Android 16 snapshot has older promotion eligibility rules, so the tests assert notification fields; actual System UI promotion was checked separately.

## Native service emulator checks

An isolated app, `sh.paseo.liveupdates.qa`, compiled a copy of the service and drove it with local states. On the Android 16.1 / API 36.1 emulator it posted a notification carrying `PROMOTED_ONGOING`, updated after returning Home, and displayed a compact “Input” chip. These screenshots show the emulator's top-left chip and expanded card, **not the realme central capsule and not the full Paseo task menu**.

![Isolated native-service app: compact Input chip](chip-input.png)

![Isolated native-service app: expanded activity](chip-expanded.png)

## Full app emulator verification

The complete ARM64 release APK with the development package ID `sh.paseo.debug` built and installed successfully. [Build revision and APK SHA-256](full-app-build.json), [final build log](full-apk-final-build.log), [installation](full-app-final-install.log), and [runtime results](runtime-results.json).

The first full-app run exposed an Expo bridge error that service-only tests missed: the start lambda returned Android `ComponentName`, which Expo could not convert. Commit `fb77839` explicitly returns `Unit`. Native tests passed again in [this JUnit report](android-tests-after-bridge-fix.xml). Commit `79c6bea` closes both menus after a successful action while retaining errors in the menu; the final APK and screenshots below include both fixes.

An isolated daemon listened on an OS-allocated loopback port with the repository's fake-agent fixture. No production daemon or external model was used. The phone app used its ordinary direct connection, menu, Expo bridge, host client, and native notification code.

Steps exercised:

1. Installed the complete APK, connected the isolated host, accepted the Android notification permission prompt, and opened a running task.
2. Used Workspace tabs → task menu → Follow in Live Updates. After the fixes it posted a promoted ongoing notification, closed the menus, and displayed a compact status chip after returning Home.
3. Left the app in the background. The status remained current beyond the native stale deadline.
4. Selected Stop following in the notification. The activity disappeared, and a separate daemon client confirmed the agent was still `running`: [result](agent-after-unfollow.json).
5. On the final revision, followed a second task with a real daemon permission request from the test fixture. The Home screen displayed `Input`. Accepted that permission through another daemon client while the app remained on Home; the chip changed to `Busy`: [daemon state transition](permission-transition.json), [input notification](notification-input.txt), [resumed notification](notification-resumed.txt).
6. Archived the followed fixture task through the daemon. The activity disappeared: [active notification section after archive](notification-ended.txt).
7. A tap on the notification in the drawer opened the explicit Paseo Activity with the exact host/agent URI. This was checked at `fb77839`; menu dismissal was subsequently verified on `79c6bea`. A cold notification tap was not exercised. Tapping the temporary compact-chip popover did not establish navigation in this run, so no successful popover-body-tap claim is made.

![Final app: follow action in the task menu](full-app-menu-final.png)

![Final app: menus close after following succeeds](full-app-menu-dismissed.png)

![Final app on Home: waiting for input](full-app-home-input.png)

![Same task after remote approval, app still on Home](full-app-home-resumed.png)

![After archiving the followed task](full-app-home-ended.png)

Final UI checks: [3 menu tests passed](menu-tests-final.json), [typecheck](typecheck-final-menu.log), [lint](lint-final-menu.json), [format](format-final-menu.log). Earlier unchanged controller and translation suites remain at 56 passed.

## Remaining acceptance

- Full Paseo on the realme phone: central capsule with a real provider, plus ordinary natural task completion. The successful realme result above concerns only the separate prototype.
- Cold notification taps, compact popover body taps, and workspace moves.
- Long background runs, Doze/OEM restrictions, offline recovery, process death, and multiple hosts.
- Visual regression checks of the shared menu wrapper on iOS, web, and desktop.
- Android foreground service `specialUse` distribution review.

The PR remains a draft while these gaps remain. No claim of identical placement on all Android phones is made.

Local checkout/home paths and the test machine hostname were redacted from published text logs. Test outcomes are unchanged. Notification dumps are limited to the active-notification section, excluding unrelated device settings.
