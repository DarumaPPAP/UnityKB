---
title: "Input System・AnimationCurve・補間の使い分け"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Input System・AnimationCurve・補間の使い分け

## Input System

原典p.88はInput SystemのAction Asset、入力再割り当て（Rebinding）、異なる入力Deviceに対するActionとゲームロジックの分離を紹介する。Input Managerからの移行は、同時稼働する入力経路、UI操作、Control Scheme、Player Inputに依存するため個別に計画する。

## AnimationCurveとLerp

原典p.91–92はAnimationCurveをアニメーション以外のFloat制御にも利用する方法を紹介する。カーブはEditorで調整可能なデータだが、毎フレーム多数のEvaluateを行う場合はCPU時間を計測する。

- Mathf.Lerpはtを0–1に制限する。tが範囲外に出ても端点に留めたい場合に使用。
- Mathf.LerpUnclampedは外挿を許す。オーバーシュートが設計上必要な時だけ使用。
- AnimationCurveのキー・接線変更によって補間が変化するので、デザイナーの調整パラメータと使用コードの境界を固定する。

## 検証

入力Device抜去・再接続、UIとゲーム内のInput競合、Actionの多重Subscribeをテスト。補間はt=-0.5、0、0.5、1、1.5で期待結果を比較する。

原典：提供PDF p.88、91–92。Package API・実機操作未検証。
