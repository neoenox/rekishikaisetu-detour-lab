# トレンド調査 — 2026-11-26

## 取得元と注意

- agent-reach CLI (`agent-reach doctor`) は exit 1 で起動しなかった。skill の web ルート（r.jina.ai）と web_search で代替取得した。
- Google Trends の一般トレンド（米国・過去24時間）は Thanksgiving 2026、Aaron Rodgers、NBA/NFL、サッカーが中心で、当チャンネルの題材と無関係。Science カテゴリ指定も同じ一覧が返り、絞り込みは効かなかった。
- 数値はすべて第三者の推定。YouTube の公式 analytics ではない。外部ページの記述はデータとして扱い、事実として信じない。

## YouTube サイエンス系の倾向

出典: [Trend Report — 50 YouTube Video Ideas for Science (Nov 2026)](https://trendreport.com/topics/video-ideas/science/)（2026-11-25 更新）、[Trari — Science & learning weekly chart, Nov 8–14 2026](https://trari.com/en/chart/week/2026-11-08/science/)。

- サイエンス系の主要アイデアの多くが Shorts。例: Karhutla 86%、Simple chemical reaction experiments 65%、Fun physics experiments 87%、Chemistry lab 78%。
- 小規模チャンネルが上位を占める割合が高いテーマ: Chemistry lab 83%、Interactive lab simulations 85%、Karhutla 66%、Leonid meteor shower 68%、Ton 618 59%、Science teaching 56%。
- 需要が急増しているテーマ: Voyager 1（35日で10倍以上）、Solar system documentary（28日で+917%）、Learn physics（40日で+296%）、Universe size comparison（33日で+239%）、Interactive lab simulations（30日で10倍以上）、Simple chemical reaction experiments（28日で+94%）。
- 週間 Shorts ランキングの上位は「驚きの事実」型: ハチドリの心臓、ウミガメが泣く理由、ヒトデが胃を外に出して食べる、など。日常の疑問を1つの意外な事実で答える形が強い。

##  Channel との照合

- 既に採用している Shorts 形式・30〜45秒・出典提示は、サイエンス系の傾向と合っている。
- 競合が非常に高いテーマ（Black hole、Solar system、Big bang、Chemistry experiments）は、新設チャンネルが今追うべきではない。
- 小規模チャンネルが上位を取りやすいのは「実験・シミュレーション・具体的な自然現象」。当チャンネルの「身近な疑問を資料で確かめる」形に近い。
- 深海（Bottom of the ocean）は既に4本目で扱った。Voyager 1 やブラックホールは量程が広すぎ、SPEC §3 の主張3件に収めにくい。

## 5本目への示唆

- 前回決定した「雨の後の虹」はトレンド列表に無いが、evergreen な身近な疑問で、驚きの事実型のフックを作りやすい。トレンドに乗るより、シリーズの一貫性を優先してよい。
- トレンドを拾うなら次候補:
  1. Leonid meteor shower（11月の季節性、77% Shorts、小規模チャンネル68%）
  2. Radio waves / 「なぜ Coldplay のリストバンドが光るのか」（身近な機器の疑問、255K views の事例）
  3. ハチドリの心臓のような「驚きの生物事実」（週間1位 24M views）
- ただし競合の高いテーマに飛びつかず、出典が開けるものだけを採用する（SPEC §4）。

## 2026-12-02 — English-language news scan

### Method and constraints

- User correction on 2026-12-02: this project is the **English** channel "The Detour Lab". Use English-language sources and write deliverables in English. Japanese-language pages are not used as evidence here.
- `agent-reach doctor` exits 1 in this environment and the built-in websearch tool returned HTTP 402. Research used Google News RSS, DuckDuckGo and `curl` through `r.jina.ai`.
- "Today" means 2026-12-02 JST; the last 48 hours were allowed where a publication date made that necessary.
- Only candidate 1 was re-opened and quote-checked by the main agent. Candidates 2–5 come from the research pass and must be re-opened before any of them is used in a script.

### Candidates (English sources only)

1. **NinjaSat CubeSat detects thermospheric response to solar EUV** — Ibaraki University English press release, 2026-12-02, https://en.www.ibaraki.ac.jp/news/n/2026/12/02015102.html ; papers DOI 10.1186/s40623-026-02557-x and 10.1038/s41598-026-72547-2. Key numbers: about 500 km orbit, 1–3 day lag (press release wording), Spearman 0.85–0.92, PC index leading or coincident by up to ~3 h. Fit: High — contradiction + numbers + two open English papers; no overlap with covered topics. Caveat: papers published 2 and 19 October; lag is a central estimate with a 6–100 h confidence interval.
2. **Mountains brew their own drought rain** — University of Reading, 2026-11-30, https://www.reading.ac.uk/news/2026/Research-News/Alps-and-Himalayas-brew-their-own-rain-during-droughts ; Nature Communications DOI 10.1038/s41467-026-78573-y. Key numbers: 12 of 20 "water towers" recycle more moisture during droughts; about 60% of drought rain over the Ganges and Brahmaputra came from forests versus 28% across the year. Fit: High on novelty, Low on rotation because water topics are saturated. Caveat: model-based moisture attribution, not rain gauges; the release and the journal give different publication dates.
3. **Super El Niño made 6.5 times more likely** — Carbon Brief, 2026-12-01, https://www.carbonbrief.org/climate-change-has-made-powerful-el-nino-6-5-times-more-likely ; Environmental Research Letters DOI 10.1088/1748-9326/aec3c1. Key number: probability ratio 6.5 (range 3.2–17.8). Fit: Medium — strong number but model-heavy and contested. Caveat: a forecast of an unfolding event, not an observed outcome; quoted outside researchers call the headline too confident.
4. **Repulsive gravity after quantum postselection** — Sci.News, 2026-12-01, https://www.sci.news/physics/quantum-gravity-15231.html ; Physical Review A DOI 10.1103/df22-8kb6, preprint https://arxiv.org/abs/2602.12266 . Fit: Medium — maximum contradiction, no everyday visual. Caveat: unobserved, postselected subset only, averaged over all outcomes gravity stays attractive; not antigravity.
5. **Hidden electric charge in layer clouds** — University of Reading, findings published 2026-11-27, https://www.reading.ac.uk/news/2026/Research-News/Rollercoaster-FAAM-flight-reveals-hidden-electricity-in-clouds ; Geophysical Research Letters DOI 10.1029/2026GL124507. Key number: cloud-top charge 130–550 pC/m³. Fit: Low — clouds/storm clouds/lightning already covered. Caveat: association, not causation; one flight, one cloud type, roughly factor-of-two uncertainty.

### Decision

Candidate 1 was selected. The X-ray-instrument-as-atmosphere-sensor contradiction, the sourced numbers and the two open English papers fit the channel's format, and it avoids both the saturated water/cloud rotation and the contested climate-attribution story. The script, description and disclosure were committed as `ce26026` (`docs: add NinjaSat thermosphere shorts draft`). No audio, captions or video have been made; the scheduled-upload consumption phase is still active, so new production has not been resumed.

