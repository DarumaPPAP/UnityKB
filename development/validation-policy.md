---
title: "検証・Evidence・性能評価（UnityAgent移植案）"
type: standard
status: draft
source_checked: 2026-11-05
sources:
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/src/unityagent/policy/user/user-policy.yaml
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/AGENTS.md
---

# 検証・Evidence・性能評価（移植案）

## 検証状態を混ぜない

`Source`（一次資料）、`Static`、`Compile`、`Editor`、`Player`、`Device`、`Performance`、`Visual`を**別の確認区分**として残す。

- 未実施は`not_observed`、利用できない環境は`unavailable`。
- Sourceだけ確認してEditor/Device検証済みと書かない。
- Editor検証のPASSをPlayer・実機での動作保証としない。

## 最適化の採用判断

**Goal → Baseline → Hypothesis → 変更1点 → 同条件計測 → Visual/Quality確認 → 判断 → Revert条件**の順で記録する。

最低限の測定メタデータはUnity完全Version、Package Version、Platform/Device、Graphics API、Quality、Build種別、Warm-up、測定回数、CPU/GPU/Memoryの該当指標。改善率の推定と実測を区別する。

## テスト追加方針

実在するInvariantとFailureモードに対応するテストを責務単位でまとめ、関係のない責務まで巨大な1ファイルへ集約しない。テストコードの増加自体を目標にせず、回帰リスクと実行/保守コストで判断する。静的ValidatorとUnityの実機E2Eを同じ検証区分にしない。

UnityKBノート自体の機械検査は[システム仕様11章](../meta/unity-spec.md)に従う。
