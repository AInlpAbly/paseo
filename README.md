# Android Live Updates QA, 2026-12-01

Implementation revision: `ee448ea94a4343771c3e52dceaa374bbd6e11458`. Base: `1969fb3`, Paseo 0.18.2.

This evidence branch is separate from the proposed app change. It contains automated results, emulator screenshots from an isolated native service test app, and a user report about a separate notification prototype. Neither prototype is the full Paseo app.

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

## Remaining acceptance

- Full Paseo task-menu interaction, permission prompt, bridge, and real daemon updates on a device.
- Realme central capsule driven by a real Paseo task, including completion.
- Warm and cold notification deep links and workspace moves.
- Long background runs, Doze/OEM restrictions, offline recovery, process death, and multiple hosts.
- Visual regression checks of the shared menu wrapper on iOS, web, and desktop.
- Android foreground service `specialUse` distribution review.

The PR is a draft while these gaps remain. No claim of identical placement on all Android phones is made.

Only local checkout/home paths and the test machine hostname were redacted from published text logs. Test outcomes are unchanged.
