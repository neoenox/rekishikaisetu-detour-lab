# 回遊（視聴者滞在）計画 — 2026-11-25 決定

## 結論

公開順の backlog は ocean → clouds → deepsea → ocean のループ。sunset は 2027-01-18 まで private なので回遊チェーンからは外す。

Studio には Shorts 用の関連動画／終了画面の設定が見つからず、再生リスト「The Detour Lab — Shorts」（公開日：古い順）を作成したものの、1本目の加入状態を UI で確認できなかった。回遊の主手段は説明文の `Next:` 行にする。

## 全員の意見

| 担当 | 結論 |
| --- | --- |
| evidence | リンク順は ocean → clouds → deepsea → ocean。sunset は公開後に組み込む |
| credits | 予約済み説明文は今は触らず、IDと再生リスト加入を確認してから公開後に1行だけ足す |
| techqc | UI 側は一覧エラーと検索ref未取得が続く。回遊は説明文リンクで実現するのが先 |
| display | 説明文のリンクが確実。4本すべての "[VIDEO URL]" プレースホルダを確認すること |
| fv-brand | 回遊は概要欄リンクと固定コメントで代替可能。5本目の素材準備はその後 |

## 実行済み（2026-11-25）

各動画の説明文から "[VIDEO URL]" を消し、"Next: [URL]" 1行に置き換えて YouTube に保存した。保存後、保存ボタンが無効になることを確認済み。

- ocean blue → clouds: https://youtube.com/shorts/pp5UjX3HSPQ
- sunset → clouds: https://youtube.com/shorts/pp5UjX3HSPQ
- clouds → rainbow: https://youtube.com/shorts/jT_c7yoGSgU（2026-12-03 に再構築・差し替え）
- rainbow → ocean blue: https://youtube.com/shorts/SEPK3A5vXOw
- deepsea → ocean blue: https://youtube.com/shorts/SEPK3A5vXOw

## 残る作業

1. 深海の新版動画IDを取得し、このファイルと `VIDEO_DEEP_SEA.md` に記録する。取得できたら clouds の Next を深海へ差し替え、深海から ocean への Next を追加する
2. 再生リスト「The Detour Lab — Shorts」に4本が入っているか確認する（一覧エラーが解消した時点でよい）
3. 5本目のリサーチと素材準備

## 判断メモ

- 全員の意見は「ID確定」と「説明文リンク」に分かれたが、リンクには相手先のIDが要るので実は同一の流れ
- Studio の一覧エラーが予約データそのものに及ぶかは判断材料がなく、未確認
- 今回の議論で team は解散

## Public snapshot (2026-11-30)

- ocean blue `SEPK3A5vXOw`: 43 public views
- clouds `pp5UjX3HSPQ`: 15 public views
- deep sea `wGuQ63JNCLk`: 386 public views (canonical; duplicate `Mt3G67V7xGI` was set private on 2026-11-30 per Ask Studio guidance)
- sunset `TIZC-zpz4Xc`: private; no public page metrics

Public watch pages expose view count only. Average view duration, stayed-to-watch percentage and 16/24 h retention require YouTube Studio/Analytics, which is currently blocked: bsk is uninstalled and the logged-in Chrome cannot expose a CDP endpoint on this machine. Record these views as a partial signal, not a retention result.

## Post-publish measurement protocol (2026-12-04)

With ~27 scheduled uploads and near-zero audience data, each publish is a measurement point. For every episode in `out_en/upload_ids.json`:

1. At publish +16h, +48h, +7d: read the public watch page view count and append a dated row to `out_en/public_view_log.md` (same format as the 2026-11-30 snapshot).
2. Note the episode's topic axis (日常の疑問 vs 極限・スケール) and whether its background build is SPEC §4-compliant — compliant episodes are the ones that count for format validation.
3. Decision rule: after ~10 compliant episodes have 7-day data, compare median views compliant vs non-compliant and vs the 3-view baseline. If compliant median is not above baseline, the bottleneck is distribution, not format — stop producing backlog and revisit topic/packaging first.
4. Retention metrics (avg view duration, stayed-to-watch) still require Studio access; until then, view counts at fixed checkpoints are the only comparable signal.

## Studio insights absorbed (2026-12-05)

YouTube Studio's channel analysis (provided by the channel owner) adds the first real retention signal:

- Channel average "視聴を継続" ≈ 18.8%; red_sprite (`e-brnos30Ck`) hit **31.8%** and is the benchmark episode. Deepsea canonical `wGuQ63JNCLk` reached ~386 views; its duplicate `Mt3G67V7xGI` (23 views) was already set private on 2026-11-30 — confirmed handled.
- Working rules adopted from the analysis:
  1. **Hook first**: the first 2–3 s must show a counterintuitive visual/phenomenon. Applies to script scene 1 and to background prompt choice.
  2. **Pace**: keep ≤1 publish per ~2 days. Current schedule (~2–3 day cadence) already complies; do not accelerate to clear backlog.
  3. **Topic axis**: viewers respond to extreme/inaccessible environments (deep sea, upper atmosphere, space) over everyday-object physics. Prioritize compliant rebuilds and new productions on the 極限 axis (lightning_thunder, sound_in_water, polar_water, dark_sky, moon_follow) before 日常 axis ones (straw, glass, dew_point, mirror_flip).
  4. **No duplicate uploads** of the same topic; follow-ups should take a different angle on a proven theme (e.g. ball lightning as a lightning_thunder sequel after its 12/23 publish).
