---
title: "Awaitable・Enter Play Mode最適化と落とし穴"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/Manual/async-awaitable-introduction.html"
  - "https://docs.unity3d.com/6000.2/Documentation/Manual/configurable-enter-play-mode.html"
  - "https://docs.unity3d.com/Manual/code-reloading-editor.html"
---

# Awaitable・Enter Play Mode最適化と落とし穴

## Awaitable

原典p.75はUnityのAwaitableをasync/awaitに対応する低割当の非同期手段として紹介する。ただし**掲載コードはTask.Delayを使用しており、Awaitable固有の使用方法を実演した例ではない**。機構の詳細はUnity公式資料で確認する。

- Awaitableは内部でプーリングされる。**同じAwaitableインスタンスを複数回awaitしない**。例外やDeadlockにつながる可能性がある。
- 完了時にContinuationを同期的に呼び出す。TaskのSynchronizationContext動作と同一視しない。
- Unity APIを呼ぶ処理はMain Thread条件を守る。BackgroundThreadAsync、MainThreadAsync、NextFrameAsync等は呼び出し可否を公式APIで確認する。
- Awaitableは無条件の高速化ではない。大量の毎フレームawaitや並列に大量生成する設計はCPU/GC/Frame Timeを測定する。

## Enter Play Mode

原典p.80–81はDomain ReloadとScene Reloadを無効化してPlay開始時間を短縮する方法を紹介。Unity公式資料でも**起動速度とPlayer状態の再現性の交換**として位置づける。

| 無効化項目 | 速くなる可能性 | リスク |
| --- | --- | --- |
| Domain Reload | スクリプト状態の作り直し | static、eventの残存、重複Subscribe、状態の持越し |
| Scene Reload | Scene構築時間 | 起動時状態が通常のPlayer動作と異なる |
| 両方 | 最大の時間短縮候補 | 初期化・ライフサイクルの差分が大きい |

## 小規模検証

Play操作を10回実施し、起動時間の中央値・ばらつき、static初期値、event callback回数、Sceneの初期状態を記録。Reload有効時と無効時で同じテスト結果になることを確認。**本番ビルドの正しさをPlay Mode省略設定だけで判定しない**。

原典：提供PDF p.75、80–81。実機/Editor未測定。
