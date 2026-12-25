---
name: unitydb-result-record
description: UnityのProfilerやGPU/CPU/MemoryのBenchmark、実験のBefore/After比較、再現手順、失敗結果をUnityKBへ検証可能な実験記録として残したいときに使う。実測していない性能値の生成や一般技術記事の登録は担当しない。
---

# UnityKB Result Record

## 適用範囲

- **担当**: 実際に得られた測定値・テスト結果・実験条件を再現可能な`type: experiment`ノートへ記録する。
- **非担当**: 一般資料を要約する`unitydb-entry`、根拠の独立監査`unitydb-evidence-review`、外部Sourceの取得`unitydb-tech-source`。
- **重要**: 測定値が渡されない場合は実験計画・入力待ち項目を作るに留め、「測定成功」「高速化した」等と書かない。

## 入力

目的・仮説、Baselineと変更後のRaw測定値、実験環境、測定方法、可能ならProfiler Capture/スクリーンショット/ログ。ユーザーが測った値と、出典記事の数値と、Agent自身が実行した値を厳密に分ける。

## 手順

1. `AGENTS.md`、`meta/unity-spec.md`、`meta/templates/experiment.md`を確認し、既存実験ノートや関係する技術の正本を検索する。対象分野`domain/<subject>/`に既存実験があれば追記し、安易に`experiments/`フォルダを作らない。
2. **Goal / Hypothesis**: 何の負荷・挙動を改善するかを定義し、測定前の予想と結果を分ける。成功・失敗・効果なしのいずれも記録する。
3. **Environment**: Unity Editorの**完全Version**、対象Package、Render Pipeline、Graphics API、Platform/Hardware、Build Type、Quality、解像度、VSync/Frame Cap、適用した変更（可能ならCommit）を記録。未提供値は`unknown`または未記入にし補完しない。
4. **条件固定**: BaselineとAfterで変えた要因、Warm-up、測定回数、計測シーン・カメラ、Profiler接続有無、データ収集時の負荷、外れ値の扱いを記録する。複数要因が変わっていたら単独原因と断定しない。
5. **データ整理**: CPU Main/Render Thread、GPU Frame/Pass Time、Draw/SetPass、Memory（Managed/Native/Graphics等）、LoadingやAnimationなど**提供された項目のみ**記録する。単位・測定対象・Profilerツールの名称を明示する。
6. **数値処理**: Rawがあるときだけ同じ統計（中央値、p95など）でBefore/Afterを比較する。改善率を示す場合は基準・計算式と有効数字を記載。FPS平均とms平均の単純相互変換を避ける。絶対時間の削減と相対率を分ける。
7. **品質・リスク**: 描画差分、Shader Variant、シーン内容、Loading時のスパイク、Memory増加、Compatibility等の副作用を記録する。改善が見られても実機・別Platformへの外挿はしない。
8. **結論・Revert**: 観測、代替仮説、残る不確実性、採用/保留/不採用の判断、Revert条件を分ける。`status: reviewed`は測定や実機検証の意味ではない。`tested_editor_versions`には**実測した完全Editor Versionのみ**を記録する。
9. 出力は`meta/templates/experiment.md`の見出しをベースに作成し、必要なら環境表・結果表・測定手順を付ける。巨大Profiler Captureや個人情報・秘密情報は恒久Vaultへ無断保存せず、参照先・取得条件を記録する。
10. 認可された変更のみ行い、`git diff --check`、`python meta/tools/check_vault.py`、`python -m pytest -q meta/tools/tests`を実施できる範囲で確認する。

## 複数試行を比較する場合

- 同じシナリオで完了した仕事と出力品質を照合する。例えば、対象Passの時間が短くても描画対象が欠けていれば同等画質での改善とは判定しない。意図した処理削減は、維持できた出力と削減した処理量を分けて示す。
- 対象区間の未実行、計測値の欠落、実測のゼロを区別する。集計対象と除外理由を示し、片方にだけ重い場面の欠測が集中するなど比較を左右する偏りがあれば結論を保留する。
- 反復改善では、試行IDごとに変更点・比較先・結果・採否を既存の結果欄に残す。直前の候補との差と最初のBaselineからの差を区別し、最良の単発値だけを代表値にしない。

## 結果表の例（数値は入力から記入）

| 指標・単位 | Baseline | After | 差分 | 手法 |
| --- | --- | --- | --- | --- |
| CPU Main Thread ms | 未測定 | 未測定 | — | Profiler |
| GPU Frame Time ms | 未測定 | 未測定 | — | GPU Profiler |
| Memory Native MB | 未測定 | 未測定 | — | Memory Profiler |

※「未測定」はテーブルの見本であり実測値ではない。データを受け取ってから必要な項目だけ残す。

## 完了報告

生成・更新した実験ノート、測定環境と有効な実測値、Before/Afterの差、主要な交絡要因、適用限界、採用判断、次の検証、PR状態を示す。Rawが不足する場合は何が不足しているかと実験計画を返す。
