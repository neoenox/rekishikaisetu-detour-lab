# moon_fv.mp4 の AI レビューと判定（2026-11-27）

ユーザーが ai モードから取得したレビューを、実際の SRT・台本・仕様と照合した。生の指摘はこの会話に残っており、ここでは判定と対応を記録する。

| AI の指摘 | 判定 | 根拠 |
| --- | --- | --- |
| 音声の読み間違い・音割れ・無音なし | 採用 | SRT と実音声の scents が一致。他6本と同じ Kokoro 設定 |
| 文字の重なり・はみ出しなし | 採用 | 実フレームで確認済み |
| "About one-tenth" と "About 1/10 reflected" の表記揺れ | 採用 |  upper と lower で同じ数値の書き方が違う。どちらかに統一すべき |
| "Original paper: not checked" が制作メモに見える | 不採用 | SPEC §4 が原文未確認の明記を要求。全7本同じ表記 |
| 00:04〜00:11 の「color」キーワード欠落 | 一部採用 | 画面は "White light, many colors — NASA" と already 入っている。指摘は upper を見たものと思われる |
| 00:31〜00:34 の締めで字幕が切り替わらない | 採用 | SRT シーン5は 00:25.249〜00:34.835 で、"Grey rock, white Moon." がその中にある。overlay は1シーン1固定なので、最後の一文だけ字幕が変わらないのは事実 |
| 数値表記と "cannot say yet" の断定 | 不採用 | 未確認を「まだ言えない」として残すのが仕様。削除しない |
| 冒頭フックが静的 | 参考 | 疑問形禁止の仕様と衝突。 contradictory 提示は維持 |
| 背景とテーマの不一致（影・目） | 参考 | 月の動画は月を見せるのが主目的。人物や地面を入れるとSPECの「No face on camera」や出典の範囲を超える |
| UI 被り | 要確認 | 実機で1・2本目は見えていた。この動画は未確認 |

## 実行した改善

- `build_moon.py` の caption を統一: "About one-tenth" → "About 1/10", "About 1/10 reflected" → "About 1/10 — NASA"
- 最後の一文 "Grey rock, white Moon." を visual でも返すため、シーン5の字幕2行目を "Grey rock, white Moon" に変更

## 未対応

- Original paper 表記（仕様のため残す）
- 背景の差し替え（月を見せる動画として維持）
- 実機 UI チェック（ユーザー確認待ち）

## 再ビルド検証

- ファイル: `out_en/moon_fv.mp4`
- ffprobe: 34.9秒、1080x1920、24fps
- 完全デコード: exit 0
