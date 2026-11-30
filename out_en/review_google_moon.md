# moon_fv.mp4 の Google AI レビューとフォーマット改善（2026-11-27）

## 選定と依頼

- 対象: `out_en/moon_fv.mp4`。作成日時は 2026-11-27 0:11:32、サイズは 4,414,856 bytes。
- 選んだ理由: 本日作成された動画のうち、シーン別クリップを除いた完成編。`moon_scene1.mp4` から `moon_scene5.mp4` はシーン別として除外した。
- 入口: `https://www.google.com/ai/` の AI モード。`neoenox@gmail.com` でログイン済み。
- 添付: bsk の別セッションで「ファイルとツールを追加」→「ファイルを追加」を開き、汎用 file input に Base64 から作った `File` を `DataTransfer` で渡した。文字起こし完了後にプロンプトを送信した。
- 依頼内容: 冒頭のフック、キーワード字幕とナレーションの一致、文字の視認性と Shorts UI の危険域、主張と出典、原文未確認の開示、AI 生成物の開示、改善策の優先順位。
- 生の返答: [review_google_moon_raw.txt](review_google_moon_raw.txt)

## AI の指摘と判定

| AI の指摘 | 判定 | 根拠 |
| --- | --- | --- |
| 冒頭の対比は明確だが、理由を解説する予告が弱い | 一部採用 | 疑問形への変更は `SPEC.md` §3 が「質問で始めない」と定めているため不採用。字幕に `at night` を戻す点は採用した。 |
| 背景が昼間の青空と太陽で、月の説明と一致しない | 採用 | 元動画の 1 秒と 13 秒のフレームで青空と太陽を確認した。再ビルドでは現在の `assets/ocean2500/sky/clip1.mp4` を使い、月の映像になることを 1 秒と 27 秒のフレームで確認した。 |
| 字幕から `at night`、`reflected sunlight`、`here`、`fainter views` が落ちている | 一部採用 | `SPEC.md` §2 はキーワードのみを要求するので全文は載せない。`at night`、`on Earth`、`faint views` を字幕に反映し、`reflected sunlight` は見出しの副題に移した。 |
| `Shade: not settled` は台本にない表現 | 不採用 | `moon_script.md` §3 のキーワードに元から存在した。ただし音声の `cannot say yet` との一致のため、`Exact shade: cannot say yet` に変更した。 |
| 下部字幕と左下ロゴが Shorts UI の危険域にある | 採用 | 字幕帯を y1400–1660 から y1160–1480 へ移動し、ロゴも帯内へ移した。画面下端から 440 px を空けた。 |
| ESA と NASA の対応が分かりにくい。原文未確認の開示がない | 採用 | `src` を `Source: ...` に変更し、シーン 5 の副題に `Original paper: not checked` を入れた。`SPEC.md` §4 の記述を満たす。 |
| 動画内に AI 生成の開示とライセンス表記がない | 参考 | 説明文とアップロード設定で申告済み。動画内への追加は今回行わず、既存の運用を維持した。 |

AI の出力は外部情報として扱い、`SPEC.md` §4 の出典ルールと実画面・台本に照らしてから採用した。

## 実行した改善

1. `build_moon.py` のキーワード字幕をナレーションに合わせた。2 行制と最大幅は維持した。全 10 行の幅を計測し、最大は 903 px で 1080 px 以内。
2. 字幕帯とロゴを Shorts UI の危険域から外した。
3. `out_en/moon_script.md` §3 のキーワードを更新し、ビルド設定と台本を一致させた。
4. 今回の再ビルドは `out_en/moon_fv_reviewed.mp4` に書き出した。長さは 34.96 秒。再現用スクリプトは [rebuild_moon_reviewed.py](../rebuild_moon_reviewed.py)。作業中に `assets/ocean2500/moon/clip1.mp4` が 2:31:09 に作成され、`build_moon.py` の `FVF` が `sky` から `moon` に変わり、`moon_fv.mp4` が 2:46:08 に更新された。今回のスクリプトは元動画を上書きしないが、これらの変更は今回の改善作業とは別に確認したもので、原因はこの記録では断定しない。
5. `build_moon.py` の冒頭コメントを月の動画の内容に合わせ、実際に読んだ ESA / NASA の URL に直した。

改善後のフレームは `out_en/frames_check_moon/reviewed_t1.png` と `out_en/frames_check_moon/reviewed_t27.png` で確認できる。完編視聴と実機スマホチェックは未実施。

## 未対応

- 冒頭を疑問形にする変更は `SPEC.md` §3 と衝突するため行っていない。
- 動画内の AI 開示とライセンス表記は変更していない。説明文と投稿設定での申告を維持する。
- 背景クリップの選択基準は今回変えていない。再ビルド時点の `FVF` は `assets/ocean2500/moon` になっており、その `clip1.mp4` を使った結果、月の映像になった。
