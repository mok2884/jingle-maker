# 動作確認のスクリプト

作った人の作業環境で使っていたもの。パス（`/home/claude/...`）や試験用の音声ファイルはこのリポジトリに入っていないので、そのままでは動かない。

- `t41.py` など（Python の Playwright ＋ ヘッドレス Chrome）：HTML 版。フォルダの選択は OPFS に差し替えて試す。偽のマイクは 16bit の WAV でないと無音になる
- `etest*.js`（Node の playwright-core の `_electron`、`xvfb-run` の上）：exe 版。`etest13.js` が通しの確認

## t60.py（v1.5.0）言い直しを探す・USB の書き出し先
- 試験の音声は合成の声：`pip install --break-system-packages espeakng-loader` のあと `python3 mk_retake_wav.py` で `iinaoshi_hard.wav`（4テイク、言い直し 0〜3 回、速さ・高さ・雑音を変えてある）を作る
- オケは仮のサイン波（`oke/sample_oke_14bars_034.2s_-12dB.wav`）を http サーバーの `/oke/` に置く
- 見ること：右ダブルクリック → 言い直しの枠（新しい順の再生）→ いちばん前の枠で「ここから詰める」→「言い直しを解除」、Done の USB（未設定 → 選ぶ／同じ名前は聞かずに上書き／抜けている → 今は選ばない）

