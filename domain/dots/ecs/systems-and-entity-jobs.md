---
title: "ISystem・SystemAPI.Query・IJobEntity・IJobChunk"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/optimize-structural-changes.html"
tested_editor_versions: []
---

# ISystem・SystemAPI.Query・IJobEntity・IJobChunk

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.15, 18–19。Unity 6000.3 / Entities 1.5の下記公式資料を2026-11-07に照合。

## 概要

原典p.18は`ISystem`内の`SystemAPI.Query<RefRW<LocalTransform>, RefRO<Velocity>>()`によるEntityの一括更新を説明し、p.19で`IJobEntity` / `IJobChunk`を使うJob実行へ拡張する。Entityはデータ、Componentは状態、Systemは処理を担当する。

## 方式を選ぶ

| 手法 | 向いた用途 | 注意 |
| --- | --- | --- |
| `SystemAPI.Query` | System内の直接反復、単純なデータ更新 | `OnUpdate`が軽くてもMain Thread実行なら並列化ではない |
| `IJobEntity` | Entity単位の共通処理をJob化 | データの依存/ReadWrite、Job粒度・同期点を確認 |
| `IJobChunk` | Chunk単位の低レベル処理や細かなアクセス制御 | TypeHandle/Enable Maskの取扱いなど実装が複雑 |
| `ISystem` / `SystemBase` | System Update、Job Scheduling、依存管理 | Managed要件やBurst対象で選択（単にクラスをStructへ変えない） |

## 原典コードの誤記

p.19の`Execute(ref LocalTransform, in Velocity)`には**仮引数名が無い**のに本文で`transform.Position`、`velocity.Value`を使用している。これはそのままコンパイルできない。正しい意図は以下の形式だが、`Velocity`は利用者側のComponent定義が必要。

```csharp
// 引数名の補正を示す最小断片。単独ではコンパイル・実機未検証。
public void Execute(ref LocalTransform transform, in Velocity velocity)
{
    transform.Position += velocity.Value * DeltaTime;
}
```

この補正は**原典本文のコードではなく読解上の補足**。独自システムへの実装はEntities Package 1.5の実際の型定義とAsmdefを照合する。

## Job化の注意点

- Jobを`ScheduleParallel`しても、すぐ`Complete`すればCPU待機が増える。依存関係を連鎖させ、必要時のみ同期。
- `IJobEntity`の抽象化より`IJobChunk`が必ず速いわけではない。Schedule Overhead、処理量、Chunk数で変わる。
- Componentの読み書き範囲を狭くし、Jobの競合を減らす。`RefRO`／`RefRW`を正しく宣言。
- Structural Changeは反復途中に直接行わず、`EntityCommandBuffer`等の適切な実行境界を使う。

## 計測

Main Thread、Worker、`JobHandle.Complete`の待機、QueryのChunk数、GC/Native Memoryを同時記録。10, 100, 1000, 10000 Entity等で**スケーリング曲線**を取り、特定の規模だけ速い設計を過大評価しない。

関連：[Job System](../jobs/job-system-and-dependencies.md) / [Chunk](archetypes-chunks-and-queries.md) / [Structural Change](structural-changes-and-fragmentation.md)


## 検証範囲

- Source：原典PDFとPropertiesの公式資料を照合。eBookにない補足は「Entities 1.5資料」と明記。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。
