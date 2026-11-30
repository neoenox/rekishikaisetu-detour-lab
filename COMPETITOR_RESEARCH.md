# 競合Shortsチャンネル調査

初回調査: 2026-11-27（JST）。毎日23:30に更新する。取得元はYouTubeの公開ページを bsk で開いたもの。登録者数は画面表示値をそのまま記録する。第三者推定値は使っていない。

## 自チャンネルの基準値

- The Detour Lab / @detour-lab（Channel ID: UCVaaGEdA388lGHitFY9PNSw）
- 公開ページ（https://www.youtube.com/@detour-lab）に登録者数の表記はなかった。2026-11-27 時点で「未取得」。公開動画は2本。
- 下記は「自分より登録者数が多い」候補として、公開ページに登録者数が表示されていたチャンネルを選んだ。自チャンネルの数値が未取得のため、厳密な大小の比較はしていない。

## 2026-11-27 に確認したチャンネル

| チャンネル | URL | 登録者数 | 動画数 | ジャンルとShortsの状態 |
| --- | --- | --- | --- | --- |
| INERTIA / @Physics_Inertia | https://www.youtube.com/@Physics_Inertia | 223人 | 48本 | 英語。宇宙・時間・エネルギー・運動などの物理。チャンネルのタブは「ショート」のみで、直近4本は #physics #science #shorts 付き。再生数は1371回、1.2万回、476回、2.8万回。 |
| BroWait / @BroWaitfilms | https://www.youtube.com/@BroWaitfilms | 2,320人 | 31本 | 英語。「30-second 3D animated shorts」で身体・身近な物・自然の仕組みを解説。直近3本の再生数は146回、174回、6.3万回。確認したショートには「AI: コンテンツは AI を利用して作成されたものです」と表示されていた。 |
| Science Shorts / @ScienceShorts | https://www.youtube.com/@ScienceShorts | 37.3万人 | 415本 | 英語。GCSE / A-level の受験対策動画が主。確認済みバッジあり。最近は30〜45分のまとめ動画が多く、Shorts主力とは言い切れない。 |
| Natural Habitat Shorts / @NaturalHabitatShorts | https://www.youtube.com/@NaturalHabitatShorts | 629万人 | 190本 | 英語。動物の事実を1文の見出しで出すショート。確認済みバッジあり。直近のショートは332万回、243万回、295万回、90万回、401万回、307万回。長尺配信とコンピレーションもある。 |

## 同じ検索で見たが記録対象外のもの

- Mind-Blowing Science Facts✨ は検索結果のセクション見出しとして出ただけで、チャンネル页を特定できなかったため数値を記録しない。
- List 25、BRIGHT SIDE、Trust Me Bro、Math and Science は長尺の科学・事実系動画が検索に出たが、Shorts主力ではないため今回の比較対象に含めない。

## 次回以降の確認項目

- 自チャンネルの登録者数を YouTube Studio で取得できれば、基準値を更新して大小比較をやり直す。
- 各チャンネルの登録者数と直近ショートの再生数は日付付きで追記する。数値が読めない日は「未取得」と書く。
- 投稿頻度を追うため、直近ショートの公開日と間隔も記録する。初回では一部しか確認できていない。

## 2026-11-28 追記（同じ「科学・仕組み」ジャンルで伸びているショート）

取得元: YouTube Data API の `search.list`（`order=viewCount`、`videoDuration=short`）と `videos.list`（`statistics`）。2026-11-28 JST に取得した時点の再生数。第三者推定値は使っていない。最初にブラウザの検索ページを試したが、クエリを変えても同じ結果が返り遷移しなかったため、以降は API に切り替えた。ジャンル外（冗談・料理・ゲーム・動物救助など）を除き、英語の科学・仕組み解説に絞った。

### 最近公開で特に伸びている例（自チャンネルに近い形式）

| チャンネル | 登録者 | 動画 / 公開日 | 再生数 | 1日あたり | タイトルの型 |
| --- | --- | --- | --- | --- | --- |
| BroWait | 2,370人 | What Was Inside This 15 Pound Dinosaur Poop? / 2026-11-04 | 1,599,509回 | 約6.6万 | 「What + 内部 + 具体的な数字」。疑問符あり |
| BroWait | 2,370人 | What Loud Music Does To Your Ears? / 2026-11-03 | 1,294,974回 | 約5.1万 | 「What + 見えない影響」。疑問符あり |
| How It Works 3D | 10,500人 | Your Fingers Never Actually Touch (3D Zoom to Atoms) / 2026-11-13 | 9,870,071回 | 約64万 | 矛盾文＋原子スケールへのズーム。疑問符なし |
| Mildly Elsewhere | 11.0万人 | How a Hole by the Sea Becomes a Dry Dock / 2026-11-15 | 15,589,433回 | 約117万 | 身近なもの→極限の結果。疑問符なし |
| Mildly Elsewhere | 11.0万人 | How a Hole 2.5 Miles Deep Becomes a Gold Mine / 2026-11-14 | 8,131,884回 | 約57万 | 身近なもの＋距離の数字→極限。疑問符なし |
| Dinova | 未取得 | What Really Happens Inside an Engine's Combustion Chamber? / 2026-08-29 | 7,563,298回 | — | 「What Really Happens Inside」型。疑問符あり |

### 同ジャンルの定番（過去の累計が大きい例）

| チャンネル | 登録者 | 動画 / 公開日 | 再生数 | タイトルの型 |
| --- | --- | --- | --- | --- |
| SyncNexis Anatomy | 未取得 | What Really Happens Inside Your Body After You Take Antibiotics? / 2026-08-23 | 25,257,962回 | 「What Really Happens Inside」型（人体） |
| MinuteEarth | 334万人 | Why Do Rivers Curve? / 2014-09-04 | 9,461,169回 | 日常の疑問＋意外な答え |
| MinuteEarth | 334万人 | Where Did Earth's Water Come From? / 2014-02-07 | 8,352,087回 | 起源を問う型 |
| MinutePhysics | 599万人 | Is it Better to Walk or Run in the Rain? / 2012-12-20 | 21,510,047回 | 日常の二択＋意外な答え |
| MinutePhysics | 599万人 | What if the Earth were Hollow? / 2012-08-26 | 10,589,751回 | 極限の仮定 |
| Natural Habitat Shorts | 629万人 | Axolotls are able to regrow their limbs, tail, gills, brain and heart / 2024-04-25 | 127,932,146回 | 1文の事実＋具体的な部位の列挙 |
| Natural Habitat Shorts | 629万人 | Porcupines have around 30K quills... / 2022-11-17 | 75,124,387回 | 1文の事実＋数値 |
| SciShow | 842万人 | We solved Roman concrete / 2023-03-13 | 22,748,267回 | 断定文。疑問符なし |
| INERTIA | 223人 | Sigma Trick Teacher / 2026-07-20 | 30,318回 | トリック系。同ジャンルでも伸びていない |

### 今回の戦略への含意

1. **「What / 内部 / 極限」は再利用可能な型**。小規模チャンネル（10,500人で987万回、2,370人で160万回）でも伸びており、登録者数が必須条件ではない。自チャンネルの登録者0は、型の選択で補える可能性がある。
2. **タイトルに出典確認済みの数字を入れている例が多い**（15 Pound、2.5 Miles、30K quills）。自チャンネルのルールは冒頭の数字だが、伸びている例はタイトルにも数字を置いている。次の企画では、出典がある場合だけタイトルにも数字を載せる候補にする。
3. **疑問符は自チャンネルのルールと衝突する**。伸びている例の半数は疑問符付きだが、疑問符なしでも987万回（How It Works 3D）と2,275万回（SciShow）がある。「疑問符なし」を維持し、代わりに "What Really Happens Inside..." を平叙文として使える。
4. **「身近なもの→極限の結果」は当チャンネルの光・水・天気の軸と相性が良い**（例: 海の穴→乾ドック）。題材を広げずにスケールを出せる。

### 限界

- 再生数は累計で、公開日・登録者数・プロモーション・サムネイルの影響が混在している。タイトルの型と再生数の因果は示していない。
- 離脱率や平均視聴時間は取得していない。冒頭と10秒目のフック仮説を裏付けるデータではない。
- How It Works 3D や人体3Dチャンネルは 3D アニメーションを使っており、自チャンネルの図解 Pillow フレームとは制作物が異なる。
- 未取得の登録者数は、API でチャンネルを特定できなかったか、公開ページに表記が無いもの。「0人」の意味ではない。

### 追加で確認した解説チャンネル（同日、同フォーマットのみ）

指摘を受けて、q 指定の検索（DIY・ゲーム・料理などのクリックベイトが混ざる）ではなく、解説チャンネルを指定した `search.list(channelId=..., order=viewCount, videoDuration=short)` で再取得した。数値は取得時点の累計と、公開日からの1日あたり。

| チャンネル | 登録者 | 動画 / 公開日 | 再生数 | 1日あたり |
| --- | --- | --- | --- | --- |
| Cleo Abram | 910万人 | What If The Earth Was Flat? / 2026-06-10 | 31,205,421回 | 約18.3万 |
| Cleo Abram | 910万人 | What If You Dig A Hole Through The Earth? / 2024-08-16 | 93,918,344回 | 約11.3万 |
| Veritasium | 2,150万人 | What happens if you cut the green rope? / 2026-01-15 | 52,027,621回 | 約16.4万 |
| Veritasium | 2,150万人 | Can you swim in shade balls? / 2025-08-19 | 64,599,048回 | 約13.9万 |
| Physics Girl | 355万人 | My favorite party trick EXPLAINED / 2023-11-05 | 67,326,044回 | 約9.0万 |
| Physics Girl | 355万人 | Water Levitates! The Leidenfrost Effect Explained / 2025-07-11 | 21,397,536回 | 約4.2万 |
| Kurzgesagt | 2,580万人 | The Deadly Power of a Coin-Sized Black Hole / 2024-07-04 | 20,331,854回 | 約2.3万 |
| Kurzgesagt | 2,580万人 | Something in Your Kitchen Emits Antimatter / 2024-02-15 | 14,611,237回 | 約1.4万 |
| The Action Lab | 518万人 | The Fastest Heat Conductor / 2024-07-02 | 12,915,026回 | 約1.5万 |
| The Action Lab | 518万人 | How To Make Light Stop Moving / 2024-01-30 | 8,041,291回 | 約0.8万 |

BBC Earth と NASA も確認したが、返ってきたのは動物の映像クリップとミッション映像が中心で、ナレーションで仕組みを解説する形式ではなかったため表から除外した。

補強される点: 「What if／極限の規模／身近なものの内部」を扱うタイトルが、小規模・大規模を問わず上位に並ぶ。自チャンネルの「What / 内部 / 極限」＋出典確認済みの数字という型は、この追加サンプルでも矛盾しない。ただし Cleo Abram と Veritasium の上位作は疑問符付きで、疑問符を外しても伸びる例（How It Works 3D、SciShow、Physics Girl の "EXPLAINED"）は残る。自チャンネルのルールは維持する。
