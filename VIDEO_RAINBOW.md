# Produced Short — "Why rainbows appear after rain?"

Status: rebuilt on 2026-12-03 and uploaded as **private** (video ID `jT_c7yoGSgU`, URL https://www.youtube.com/shorts/jT_c7yoGSgU). Scheduled with the YouTube Data API for **2026-12-11 21:30 JST**. Fifth video for the channel. The previous private upload `TtA1aMXxEIM` was deleted after this upload was processed; the old 2026-12-04 slot was vacated.

Files: `build_rainbow.py`, `out_en/rainbow_fv.mp4`, `out_en/rainbow_script.md`, `out_en/rainbow.srt`, `out_en/rainbow_scene_starts.json`, `out_en/rainbow_description.md`, `out_en/rainbow_disclosure.md`.

Sources opened and read on 2026-11-26: Met Office "Rainbows: optical wonders" — https://weather.metoffice.gov.uk/learn-about/weather/optical-effects/rainbows ; NOAA NESDIS "What Causes a Rainbow?" — https://www.nesdis.noaa.gov/about/k-12-education/optical-phenomena/what-causes-rainbow . Both are secondary explainer pages; original papers were not checked. The JMA FAQ was read as corroboration but is not named in the English script.

Background: seven distinct FreeVideo / MiniMax H3 clips in `assets/ai_rainbow/` (rain field, droplet on a leaf, droplet spectrum, internal reflection, rainbow arc, wide rainbow, color bands). No people, text or logos. Every scene has its own moving clip; the seven sample frames pass `check_backgrounds.py`.

Verification (2026-12-03 rebuild): 30.625 s / 735 frames, 1080x1920 24 fps H.264 + AAC, full decode exit 0, -16.2 LUFS / -2.9 dBTP / LRA 1.5 LU, SRT starts match the scene-start JSON to the ms, and all six scenes are 3-9 s. The opening now cuts from rain to the bow at 1.2 s (frame-to-frame MAE 27.15 at the cut; first-3-second mean 7.41, up from 0.34 in the old build). The first sentence is the NOAA contradiction "A rainbow needs the Sun behind you. Yet the bow appears in front." Human listen-through and a real-device safe-area check remain open.

## Google AI モードでのレビュー（2026-11-26 old build; historical）

1回目は要約が返っただけだったため、同じスレッドで「問題点だけをタイムスタンプ付きで列挙してください」と聞き直した。批判的な指摘が返った。

| AI の指摘 | こちらの判定 |
| --- | --- |
| 字幕帯が画面下端から15〜25%の位置にあり Shorts UI と被るリスク | 既に1・2本目で実機確認済み。静画の目安より実機を優先し、今回は変更しない |
| 左下ウォーターマークが最下部で UI に隠れる | 1・2本目は実機で見えていた。虹は未確認だが、位置は従来どおりなので変更しない |
| 5シーン目で字幕が固定されたままナレーションが進む | 採用。見出し枠の副題に "How many colors?" はあるが、字幕帯に出ていない。次回の型に反映する |
| "Bending, not scattering" は屈折のみに単純化 | 部分的に採用。台本本体は bend / bounce / split と書いており不正確ではないが、字幕は "Bend + bounce" の方が安全 |
| 画面に出典のページ名・URL が無い | 不採用。SPEC §4 は説明文への出典記載を想定しており、画面は組織名のみという設計 |
| 「何色あるか言えない」は不自然 | 保留。Met Office は連続的な色の範囲を説明し、気象庁は6色と7色を挙げる。出典の表現差を「まだ言えない」に置いた判断は記録済みだが、自然さは改善余地あり |
| 動画内に AI 生成の開示が無い | 不採用。YouTube の申告フォームと説明文で開示する方針。動画内ラベルは現仕様に無い |

ユーザーから「毎回、アップロード前に動画のレビューを Google AI モードに聞く」ルールを指示済み。`PUBLISHING_STRATEGY.md` に必須ルールとして記録。`VIDEO_RAINBOW.md` に指摘と判定を残したことで、QC 記録の1行は満たした。5本目はアップロード後に実施したが、公開前にもやり直した。

Not performed: a human listen-through of the narration and a real-device check for this specific video.


## 2026-12-03 hook rebuild and replacement upload

- Problem: the old opening held one near-static rainbow shot for 4.62 s, had no number in the first sentence, and the first visual change was too late for the retention bottleneck recorded in `research/hook_audit_2026-12-03.md`.
- Script: scene 1 now uses NOAA's checked "Sun must be behind you" wording as the contradiction. The old final scene was split into scenes 5 and 6 so every scene stays inside the pipeline's 3-9 s limit. The no-number exception is recorded in `out_en/rainbow_script.md`.
- Build: `build_rainbow.py` now uses seven distinct moving clips, a 1.2 s rain-to-bow cut, and `shorts_pipeline` for audio, SRT, scene lengths and final mux. The old `out_en/rainbow_fv.mp4` is preserved as `out_en/rainbow_fv_before_hook_fix.mp4`.
- Upload: `jT_c7yoGSgU`, private, `publishAt=2026-12-11T12:30:00Z`, `uploadStatus=processed`; API read-back confirmed the title and the AI-disclosure sentence in the description.
- Old upload: `TtA1aMXxEIM` was private and still scheduled for 2026-12-11; it was deleted only after the replacement was processed. API read-back after deletion returned zero items.


## Rebuild (2026-12-06)
PR #8 の Google AI レビュー修正を反映し再ビルド。出力: out_en/rainbow_fv.mp4 (4.65 MB)。
