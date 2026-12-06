# 背景ルール監査（2026-11-29）

## 解釈（明示）

ユーザーの指示「背景にはAI生成の動画または画像のみ使用する。また1つの動画に同じ背景を使用しないで」を、以下のように解釈して監査した。

- **背景 = AI生成の動画または画像のみ**。実写・写真・描いた図（Pillow 図解）は背景に使わない。文字・見出し・小さな矢印のオーバーレイは背景ではない。
- **1本の動画の中で同じ背景アセットを再利用しない**。各シーンに別々のAI生成フレーム／画像を使う。
- この解釈は「動画間で同じ背景を使い回さない」という意味ではない。もし動画間の再利用まで禁じる意図なら、下の再ビルド対象は変わる。**確認前に再ビルド・再アップロードは行わない。**

## 監査対象と結果

対象は README の予約済み9本（moon 11/30、violet 12/2、rainbow 12/4、iceberg 12/7、blood moon 12/9、stars 12/11、glass 12/14、straw 12/16、storm cloud 12/18）。根拠は各 `build_*.py` の SCENES/`clip` 指定と `out_en/*_description.md` の Background 行。実再生はしていない。

| 動画 | 現在の背景（確認できた事実） | AI生成のみ | 同一動画内で未再利用 | 判定 |
| --- | --- | --- | --- | --- |
| moon | `assets/ocean2500/fv/clip2`, `clip3` を 2,3,2,3,2 の順で使用 | 合格（FreeVideo） | **不合格**（clip2 3回、clip3 2回） | 要修正 |
| violet | `clip1` を全5シーンで使用 | 合格（FreeVideo） | **不合格**（同一クリップ5回） | 要修正 |
| rainbow | `clip1`, `clip2` を 1,2,1,2,1 の順で使用 | 合格（FreeVideo） | **不合格** | 要修正 |
| blood moon | `clip2`, `clip3` を 2,3,2,3,2 の順で使用（赤色 grade 付与） | 合格（FreeVideo） | **不合格** | 要修正 |
| iceberg | 目的描画の Pillow 図解フレーム | **不合格**（図解を背景に使用） | シーンごとに別図解だが AI生成ではない | 要修正 |
| stars | 目的描画の Pillow 図解フレーム | **不合格** | 同上 | 要修正 |
| glass | 目的描画の Pillow 図解フレーム | **不合格** | 同上 | 要修正 |
| straw | 目的描画の Pillow 図解フレーム | **不合格** | 同上 | 要修正 |
| storm cloud | `assets/ai_storm/bg1-6.png` — six frames from one AI-generated clip; bottom 32% pixel-identical | 合格（FreeVideo） | **不合格**（同一クリップのフレーム） | 要修正 |

## まとめ

- 厳格解釈では、現行ルールに適合する予約済み動画は0本。storm cloud はAI素材条件のみ合格で、同一動画内再利用で不合格。
- FreeVideo 系4本（moon / violet / rainbow / blood moon）は同一動画内で背景クリップを再利用している。
- 図解系4本（iceberg / stars / glass / straw）は**背景がAI生成ではない**ため不合格。図解はオーバーレイとしては許可されるが背景としては不可。監査対象外の dew point も1クリップ由来で不合格。

## 未実施のこと

- ユーザーは2026-11-30に厳格解釈（Plan A）を承認した。対象は storm cloud と dew point。背景フレームの再生成、再ビルド、QC、AIレビュー、再アップロード、旧ID削除、README/記録の更新が必要。
- FreeVideo の待受が停止中（port 8188 接続拒否、FreeVideo.exe は即終了）で新規ジョブを投入できない。確認済みの別背景プールも無いため、承認済み手順どおり再ビルドを停止し、`research/background_exception_2026-11-30.md` に例外を記録した。
- 動画間の背景使い回しまで禁じる場合は、全動画を再監査する必要がある。
