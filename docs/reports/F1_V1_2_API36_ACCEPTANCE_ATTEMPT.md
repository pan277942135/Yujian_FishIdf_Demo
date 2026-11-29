# F1 V1.2 API36 Acceptance Attempt

**Status: BLOCKED before the API36 runner started**  
**API / Instrumentation / APK status: NOT RUN**  
**Issue #4 is OPEN; its description says `IN_REVIEW`, while the public Projects status currently reads `Backlog`. Human device validation is pending.**

## Source and Host CI

- Repository: `pan277942135/Yujian_FishIdf_Demo`
- Branch: `main`
- Workflow and documentation commit: `48754c180233ee82bfc64a1090c78e4c4fb67ae7`
- Exact-HEAD Host CI run #15: [46274806384](https://github.com/pan277942135/Yujian_FishIdf_Demo/actions/runs/46274806384) — SUCCESS
- Host report artifact: `F1-host-test-reports` (24.1 KB, 30-day retention). The Actions page exposes the artifact; its ZIP digest is not an APK digest.
- The Host job completed its configured unit test, lint, Kotlin compile, and instrumentation-source compile steps. Host success does not prove API36 runtime acceptance.

## Dispatch block

The requested command was attempted:

```text
gh workflow run f1-android.yml --ref main -f run_api36=true -f build_apk=true
```

It returned `Forbidden` while resolving the workflow through `api.github.com`; no `workflow_dispatch` run was created. A separate unauthenticated connectivity check reported `CONNECT tunnel failed, response 403` from the environment proxy, before reaching GitHub.

The managed runtime reports enforced restricted egress without `api.github.com`. The saved environment configuration draft includes `api.github.com`, but it requires review and publish before it affects this runtime. The draft's `GH_TASK_TOKEN` user-provided secret has no saved binding. The cloud desktop interaction tool is unavailable in this chat, so the GitHub Actions page cannot be used to dispatch interactively.

This is an environment access block. It is not an emulator, Gradle, application test, or APK delivery failure. No production source or assertion was changed to work around it.

## Issue #4 status

The public Issue page currently reports the issue state as OPEN, includes `Status IN_REVIEW` in its description, and exposes a Projects status of `Backlog`. This attempt could not write to GitHub, so no label, issue comment, or Projects status was changed. After access is restored, the successful automation must add `F1_V1_2_READY_FOR_HUMAN_QA` and leave the issue open for device review.

## API36 19-method matrix

The workflow contains a report gate for all 19 source methods. Since no API36 run was created, every runtime result remains **NOT RUN**:

| Instrumentation method | Result |
|---|---|
| `homeAndPickerCancel` | NOT RUN |
| `realCameraCaptureAndReset` | NOT RUN |
| `realDecodeAndExif` | NOT RUN |
| `photoPickerSelectsRealJpegThenPngAndReplacesContentIdentity` | NOT RUN |
| `cancellingSecondPickerKeepsThePreviouslyLoadedPhoto` | NOT RUN |
| `allExifOrientationsNormalizeRealJpegPixelsAndRetainEncodedSha` | NOT RUN |
| `missingExifOrientationKeepsNormalPixelOrder` | NOT RUN |
| `displayAndWorkSizesPreserveAspectAndMapTheSameSourceCoordinates` | NOT RUN |
| `unreadableUriShowsAnErrorAndAValidPhotoRecovers` | NOT RUN |
| `corruptUnsupportedAndOverLimitImagesFailAndCleanStagingFiles` | NOT RUN |
| `excessivePixelBoundsFailBeforeDecodeAndCleanStagingFile` | NOT RUN |
| `newerPhotoWinsWhenOlderLoadReturnsAnErrorLate` | NOT RUN |
| `newerPhotoWinsWhenOlderSuccessfulResultReturnsLate` | NOT RUN |
| `resetDuringLoadCancelsWorkAndDeletesOwnedCaptureFile` | NOT RUN |
| `loadedPhotoSurvivesActivityRecreationAndBackgroundReturn` | NOT RUN |
| `cameraPermissionDenialKeepsGalleryAvailableAndAllowsRetry` | NOT RUN |
| `permanentlyDeniedCameraPermissionOpensSettingsAndReturnsReady` | NOT RUN |
| `cameraStartupAppOpFailureReturnsToGalleryAndCanRecover` | NOT RUN |
| `instrumentationTargetContainsExactGradleSourceSha` | NOT RUN |

No emulator environment, picker/camera screenshot, instrumentation XML, API36 logcat, installed-APK SHA, tested-output artifact, final APK, or signing report exists for this attempt.

## Resume requirements

1. Review and publish the saved cloud environment configuration so `api.github.com` is allowed.
2. Bind `GH_TASK_TOKEN` in environment settings with repository Actions workflow-dispatch permission. Do not send the token in chat.
3. Retry the exact `workflow_dispatch` on the latest `main` SHA with both inputs enabled. If any workflow fix changes Main, use that new SHA and wait for its Exact-HEAD Host CI before dispatch.
4. Keep Issue #4 open and `IN_REVIEW`; only add `F1_V1_2_READY_FOR_HUMAN_QA` after API36 and tested-binary delivery both pass.
5. Leave HUAWEI CMS-AL20 / Android 16 manual acceptance to the user.
