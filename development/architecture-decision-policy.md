---
title: "Unity Architecture Decision src/unityagent/policy"
type: standard
status: draft
source_checked: "2026-11-05"
sources:
  - "https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/ARCHITECTURE_DECISION_POLICY.md"
---

# Unity Architecture Decision src/unityagent/policy

## 1. Purpose

Unityの設計をMVP、Clean Architecture、Controller、ScriptableObject、ECS等の名称から開始せず、問題の規模、所有権、Lifetime、変更軸、データ配置、実行方式から決定する。

このPolicyは、必要な責務境界を決定し、過剰分割・過剰統合・不要な抽象化を防ぎながら、問題規模に応じて設計の深さを切り替えるための判断契約である。

設計原則のCanonical Sourceは`development/engineering-design-principles.md`とする。

## Engineering Principles Gate

設計原則の[Core Decision Order](engineering-design-principles.md#3-core-decision-order)に従い、責務・所有権・変更軸を先に特定する。既存OwnerやUnity APIの利用、KISS / YAGNI、条件付きの抽象化は、その責務境界を満たす候補に対して判断する。

Feature / Systemの構造を決める前に、[Architecture Standards](architecture-standards.md)の関連する責務・File / Folder粒度を確認する。型の役割と構造が決まった後に[Type Naming Standards](type-naming-standards.md)を適用する。設計のみの依頼でも適用する。

## 2. Default: Minimum Cohesive Solution First

小規模な機能は、ファイル数を減らすことではなく、ユーザー要求を満たす最小の凝集した解決から開始する。

これは`ENGINEERING_DESIGN_PRINCIPLES.md`におけるKISSのUnity実装規則であり、YAGNIと組み合わせてSpeculative Structureを抑止する。

```text
Local Behavior
└── 必要なUnity Component / Lifecycleだけで解決
```

次を必要性なしに追加しない。

- Target Object
- Watcher / Trigger
- Previous State / Initialized Flag
- Manager / Controller / Service
- Profile / ScriptableObject
- Interface
- Event relay
- Update Polling

次の理由だけでは分割または一般化しない。

- Single Responsibility Principleという名称
- Architecture Patternへの適合
- 将来再利用される可能性
- Mockを作成できる可能性
- DIへ対応できる可能性
- ファイル行数
- MonoBehaviourを薄く見せたい

責務を一つにすることと、型や状態を細分化することは同義ではない。

## 3. Scope classification and design depth

### Local Behavior

一つのGameObjectまたはComponent内で完結する挙動。

既定候補:

- Single MonoBehaviour
- Unity Lifecycle
- 既存Unity Component / API
- Primary Typeと同一ファイル内のprivate補助型

Local Behaviorは後述のFast Pathを使用し、成立する場合はSystem級Architecture分析を省略する。

### Small Feature / Feature

一つのユーザー機能またはゲーム機能。

既定候補:

- MonoBehaviour
- 必要時のみPlain C# Logic
- 独立Assetとして価値がある場合のみScriptableObject

Feature内の独立した責務・Change Axis・Owner・Lifetimeに応じて型を分離する。単一の凝集した責務は既存ComponentまたはPlain C# Typeで解決し、必要な管理・制御Typeは採用する。

### System

複数Feature、Scene、Resource、外部入力を調停する。

管理・制御・調停が必要なSystemでは、§11に従いManager / Controller / Coordinator等へその責務を割り当てる。System全体を所有することと、各機能の内部ルールを一つのTypeで実装することは区別する。

### Project Infrastructure

Save、Network、Asset、Scene、Platform SDK等のProject横断境界。

Ports and Adapters、Backend Interface、Composition Rootを必要性に応じて使用する。

### Data-parallel Simulation

多数の同質データへ同一処理を適用する。

Jobs、Burst、ECS、Hybrid GameObject + ECSを積極評価する。

## 4. Local Behavior Fast Path

Local Behaviorでは、次の順序だけを先に確認する。

1. **Requirement Surface** — ユーザーが明示したGameObject、Component、Assetだけで成立するか。
2. **Unity Lifecycle** — `Awake`、`OnEnable`、`Start`、`OnDisable`、`OnDestroy`等で直接解決できるか。
3. **Existing Callback / API** — Unity標準Callbackや既存Component APIで解決できるか。
4. **Source of Truth** — Unityまたは既存Domain Objectが必要な状態をすでに保持していないか。
5. **Extra State Check** — 状態Cache、監視対象、Watcher、Triggerが本当に必要か。
6. **Polling Check** — `Update`やCoroutine Pollingを使わずに成立するか。
7. **File Check** — 1 Primary Unity Typeで成立するか。

上記で成立した場合は、次を省略する。

- 2～4 Architecture候補の比較
- Change Axis列挙
- System級Ownership表
- 将来利用を想定した抽象化
- 不要なFile Plan拡張

Local Behaviorの出力は原則次だけでよい。

1. Goal
2. Attachment Target
3. Lifecycle / Callback
4. State / Resource
5. Side Effect / Restore
6. Validation

## 5. Unity Lifecycle First

Unity Componentの有効化、無効化、生成、破棄、Scene境界などに直接対応する処理は、次の優先順で解決する。

```text
Unity Lifecycle
↓
Existing Unity Callback / Event
↓
Existing project event
↓
Explicit custom event
↓
Coroutine / Timer
↓
Update / Polling
```

`Update`は常時監視が要件そのものである場合、または上位手段で状態変化を検出できない場合にのみ採用する。

### 対比例：Unity Lifecycle First

要求：このComponentの有効期間中だけ、既存Buttonの決定操作を受け取る。_buttonとConfirmは既存メンバー。

**Bad Code**

```csharp
/// <summary>
/// 決定操作を監視する。
/// </summary>
private void Update()
{
	if (Input.GetKeyDown(KeyCode.Return))
	{
		Confirm();
	}
}
```

**Good Code**

```csharp
/// <summary>
/// 有効期間だけ決定操作を購読する。
/// </summary>
private void OnEnable()
{
	_button.onClick.AddListener(Confirm);
}

/// <summary>
/// 無効期間の決定通知を防止する。
/// </summary>
private void OnDisable()
{
	_button.onClick.RemoveListener(Confirm);
}
```

BadはButtonのクリック・標準Submit契約をキー監視で代替している。Goodは既存ButtonとLifecycleを利用する。EventSystemと入力設定はScene側で構成済みとする。連続入力等が要件ならUpdateを評価する。

## 6. Requirement Surface Lock

ユーザーが具体的な対象を指定している場合、その対象を最小Requirement Surfaceとして保持する。

例:

```text
「MainCameraに付ける」
```

から、再利用性だけを理由に次を追加してはならない。

- 任意のTarget GameObject
- 別Trigger Component
- Profile Asset
- Watcher
- Manager

一般化が必要な場合は、現在要求を満たすための実在理由を示す。

## 7. No Extra State

Unity APIまたは既存Domain ObjectがSource of Truthを持つ場合、同じ意味の状態をprivate fieldへ複製しない。

状態Cacheを許可する代表例:

- 変更検出に前回値が必要
- 取得コストを避ける必要がある
- 履歴自体が仕様
- 非同期またはFrame境界をまたぐSnapshotが必要

`_initialized`、`_previousState`、`_hasState`等は「安全そう」という理由だけで追加しない。

### 対比例：対象範囲と状態

既存Componentが対象・状態を保持する場合。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| Requirement Surface（同じGameObjectのCamera） | `[SerializeField] private Camera _target;` と任意Target選択を新設 | `Camera camera = GetComponent<Camera>();` | 同じGameObjectのCameraが必須なら直接取得。別GameObject指定が要求ならSerialized参照を評価。 |
| No Extra State（現在の有効状態） | `bool isVisible = _cachedActive;` | `bool isVisible = gameObject.activeInHierarchy;` | 親を含む現在の有効状態はUnityが正本。履歴や差分取得には別の保持理由がある。 |

## 8. File Split Reasons

Typeの責務境界を先に決定し、独立したTypeを配置するFileの粒度を選ぶ。新しいC#ファイルには次のような実在理由が必要である。

- 独立した凝集責務またはChange Axisを持つ

- Unity上で独立してアタッチするMonoBehaviour
- 独立して生成または参照するScriptableObject
- RuntimeとEditorの分離
- ManagedとBurst / Jobの分離
- GameObject AuthoringとECS Runtimeの分離
- ownerが異なる
- lifetimeが異なる
- AssemblyまたはPackage依存が異なる
- 外部Systemとの独立契約
- 複数Featureから実際に共有される
- 単独で置換するBackend
- 独立テスト価値の高い複雑なロジック
- 独立した性能計測またはJob依存を持つ

分割理由のないFeature-local補助型は、Primary Typeと同一ファイルに配置できる。Typeの責務まで統合する場合は同一の凝集責務であることを確認する。独立した責務をFile数削減だけのために一つのTypeへ統合しない。

## 9. One Primary Unity Type per File

Unity上で独立してアタッチ、生成、参照される次の型は、原則として1 File 1 Primary Typeとする。

- MonoBehaviour
- ScriptableObject
- EditorWindow
- CustomEditor
- ScriptedImporter
- RendererFeature

次は無条件に別ファイルへ分離しない。

- private enum
- private class
- private readonly struct
- Feature-local Result
- Feature-local Comparer
- Feature-local Job
- ECS Component
- ECS Tag Component
- ECS Aspect
- System専用Job
- RenderGraph PassData
- 小規模な内部State

複数のpublic Unity Object型を一つのファイルへ詰め込むことを推奨する規則ではない。

## 10. Structure Review

File数・行数は規模を把握するための情報であり、合否や追加承認の閾値にしない。Local Behaviorの単一Component候補はFast Pathとして維持する。Feature / Systemの構成は実際の責務と依存関係から決める。

設計時に、異なる変更理由を一つの型に集約していないか、同一の凝集責務を無用に細分化していないか、Folderが機能・契約の境界と対応しているかを確認する。同一Featureで抽象的なRole名が増え、各型を名前から識別しにくい場合は、命名変更より先に型の必要性、責務の重複、転送層、Ownership、Lifetime、凝集性を再評価する。単語や個数だけで型を廃止・追加・改名しない。

### 対比例：FileとScope

File配置例。型名やFile数自体を採用基準にしない。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| Local Behavior | `CameraFovController.cs` / `CameraFovSettings.cs` / `ICameraFov.cs` | `CameraFovOverride.cs` | 一つのCameraへ局所値を適用・復元するだけなら一つのComponentで成立する。 |
| 独立したOwner/Lifetime | `Hud.cs` に戦闘状態・UI・終了判定を集約 | `BattleState.cs` / `BattleHud.cs` | 独立テストする戦闘状態とScene上の表示を分ける。 |
| Primary Unity Type | `Actors.cs` に独立Attachする `PlayerMovement` と `EnemyMovement` | `PlayerMovement.cs` / `EnemyMovement.cs` | 独立Componentは各Primary TypeのFileへ。Feature-local Enum等は同居可能。 |

### Reviewの判定と収束

- 現行設計が要求・適用規約・既存契約を満たすかを評価する。別の成立する設計が存在すること、依存先が多いこと、複数の変更例を挙げられることだけを修正必須の根拠にしない。具体的な責務の逸脱、変更影響、契約の不整合と、修正の利益・代償を比較する。
- 指摘を、修正必須の欠陥・規約違反、仕様上の未決定、実装時に判断する事項、任意の改善候補、実測を要する事項に区別する。未決定事項は現在の設計の成立を妨げる場合だけ、その影響と必要なDecisionを明示する。仮案を確定仕様に変えない。
- 独立Reviewでは現行成果物を先入観なく評価したうえで、採用済みDecision・過去の指摘と対応理由・有効なEvidenceを照合する。確定済みDecisionを変更する提案には、新たに確認した根拠と現行案との比較を示す。以前のReviewと異なる判断をする場合は相違理由を明示する。
- 修正は根拠のある問題の範囲に限定する。要求・規約・契約を満たし、未解決の修正必須事項がなければ合格とする。任意の改善候補や実装・実測段階の判断だけを理由に再設計を繰り返さない。

**対比例**：HUDが必要な読み取り値を各Ownerから直接取得する案と、進行側が値を渡す案はどちらも条件次第で成立する。直接参照を減らすために進行側へ表示項目固有の処理を移し、次のReviewで逆方向へ戻すことを繰り返さない。依存の種類、表示変更の影響範囲、既存の接続契約を比較し、現在の要求を満たす案を選ぶ。

## 11. Controller, Manager and Service

現在の要求に管理・制御・調停・機能提供の責務がある場合、その責務に適したRoleを採用する。名称や型の存在自体を抑制しない。Stateや複数参加者の存在、性能実測をすべてのRoleの必須条件にしない。

| Role | 責務と採用条件 |
| --- | --- |
| Manager | 管理対象の登録・解除、複数Instance・Resource・状態の管理、管理対象のLifetimeや整合性の所有。 |
| Controller | 入力・Commandに基づく対象の挙動制御、Flow・実行順序・状態遷移の制御。単一対象の制御でも独立した責務があれば成立する。 |
| Coordinator | 独立した機能・Subsystem間の順序・協調・整合性を担う。 |
| Service | 明確なApplication / Feature境界を跨ぐCapabilityを提供する。 |
| System | ECSまたはProjectで定義された処理体系・Subsystemの実行責務。 |

Manager / Controllerが管理対象自身の固有ルールや表示、保存方式などまで引き受ける必要はない。単純な転送だけのRole、同じ責務の重複、名前やPatternだけを理由とした層は追加しない。状態を保持しないことだけを理由に実際の制御・調停責務を否定しない。

例: Playerの入力と移動制御を担うPlayerController、敵の登録・解除と出現管理を担うEnemyManagerは、該当要求があれば正当な設計候補である。責務に応じたRoleの命名は[Type Naming Standards](type-naming-standards.md#11-manager--controller--service--system)を適用する。

### 対比例：調停者

既存機能を利用できる場合。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| 単純転送 | `_audioManager.Play(clip);` がAudioSourceへの転送のみ | `_audioSource.PlayOneShot(clip);` | 独立した状態・順序・Resourceを所有しない層は不要。 |
| 複数参加者の順序 | `_menu.SetActive(true);` だけで戦闘停止完了とする | `_battle.Pause();` → `_menu.SetActive(true);` | 戦闘停止と表示を一つのFlowで調停する要件なら、そのOwnerで順序を明示する。 |

## 12. Interface

Interfaceを許可する条件:

- 実在する複数実装
- PlatformまたはBackend切替
- 外部SDK境界
- Package間Public Contract
- 外部I/Oのテスト置換
- 実装とConsumerでLifetimeが異なる

禁止:

- 実装が一つでVariation Axisがない
- Mock可能性だけが理由
- DI形式を整えるだけ
- 将来必要になる可能性だけ
- 一つのメソッドを転送するだけ

Interface採用時はImplementations、Consumer、Variation Axis、Concrete dependencyでは不足する理由を記録する。

### 対比例：Interface

単一具体型への転送と、実在するBackend切替に対する契約の比較は[設計原則のSOLID対比例](engineering-design-principles.md#対比例solidを適用する境界)を参照する。

## 13. ScriptableObject

積極採用条件:

- 複数Instanceで共有
- 複数Profileの差し替え
- Stage、Platform、Character等のVariation
- Prefabから独立したAuthoring
- Designerが独立Assetとして編集
- Addressables等で独立配信
- Asset Identity自体に意味がある
- DefinitionまたはStrategy Asset

非採用条件:

- 一つのMonoBehaviourだけが使う少数の値
- SerializeFieldで十分
- MonoBehaviourを薄く見せたいだけ
- 一つしかProfileがない
- Runtime Stateの保存だけ
- Global Mutable Stateとしての利用

提案時はAuthoring Data、Shared Immutable Configuration、Profile、Definition Asset、Strategy Asset、Runtime Set、Event Channel、Mutable Runtime Stateのどれかを明示する。

Runtime Set、Event Channel、Mutable Runtime StateはOwner、初期化、解除、Domain Reload、Editor Asset汚染を追加確認する。

### 対比例：設定AssetとRuntime State

要求：複数の武器Instanceが共有定義を参照し、個別の発射待機時間を持つ。

**Bad Code**

```csharp
// 共有定義に個体固有の時刻を書き込む。
_definition.NextFireTime = Time.time + _definition.CooldownSeconds;
```

**Good Code**

```csharp
// 各武器InstanceのFieldに次の発射時刻を保持する。
_nextFireTime = Time.time + _definition.CooldownSeconds;
```

設定の共有と個別Runtime Stateを分ける。独立Assetの必要性がなければSerializeFieldで十分な場合もある。意図的なRuntime SetやEvent Channelを一律禁止しない。

## 14. Presentation Architecture

### Direct View Logic

画面が小さく、状態と入力が局所的で、Presenterが転送層になる場合に使用する。

### MVP

uGUI、複数入力、複雑なView State、Presentation Logicの独立テスト価値がある場合に候補とする。

### MVVM

UI Toolkit Runtime Data Binding、多数Fieldの同期、明確なViewModel単位があり、Binding管理コストを上回る規模で候補とする。

MVPまたはMVVMをProject全体の標準にはしない。

### 対比例：PresentationとAuthoring

要求：固定メニューをデザイナーがScene/Prefabで編集し、既存Buttonで再開する。

**Bad Code**

```csharp
// 固定レイアウトを起動時に専用コードで組み立てる。
GameObject button = new GameObject("Resume", typeof(RectTransform));
RectTransform rect = button.GetComponent<RectTransform>();
rect.SetParent(_menu, false);
rect.anchoredPosition = new Vector2(0, -120);
rect.sizeDelta = new Vector2(300, 60);
// 表示・当たり判定・入力処理も独自に作成する。
```

**Good Code**

```csharp
[SerializeField] private UnityEngine.UI.Button _resumeButton;
```

Goodは既存uGUI ButtonをScene/Prefabに配置し、外観・NavigationをEditorで調整する。購読の例は[Unity Lifecycle First](#対比例unity-lifecycle-first)参照。動的な項目数や特殊描画が要求ならRuntime生成や独自Controlも候補。必要性・Authoring・保守・実測で比較し、MVP/MVVMや特定構造を強制しない。

## 15. ECS, Jobs and Burst

### Opportunity Check

次のうち3項目以上が成立する場合、ECSまたはJobs/Burst案を候補から除外しない。

- 多数対象へ同一処理
- 高頻度更新
- 同質データ
- 並列化可能
- unmanaged化可能
- Queryで更新対象を表現可能
- GameObject参照をHot Path外へ分離可能
- 将来的な対象数増加が要件として確定

### Active evaluation targets

- Projectile
- Crowd
- NPC群の簡易Simulation
- Status Effect Tick
- Visibility / Distance
- Spatial Partition
- Voxel / Chunk
- Environment Instance
- LOD評価
- GPU Driven用データ生成
- Procedural Simulation
- 大量MarkerまたはIndicator

### Caution targets

- 少数の固有Character
- AnimatorまたはTimelineへの高頻度Bridge
- GameObject参照を大量に持つ
- Entityごとに大きく異なる処理
- 高頻度Structural Change
- Managed ComponentがHot Pathに残る
- Authoring Costが利益を上回る小規模機能

### ECS file granularity

ECSでは1型1ファイルを要求しない。

```text
EnemyMovementAuthoring.cs
  MonoBehaviour Authoring
  Baker

EnemyMovementEcs.cs
  Components
  Tags
  Aspect
  System
  System-local Job
```

分離単位はFeature、Query、System Group、Package依存、Public Contractとする。

### Production evidence

本番採用では可能な範囲で次を比較する。

- GameObject Baseline
- Jobs / Burst Variant
- ECS Variant
- Main Thread Time
- Worker利用率
- Total CPU Time
- Chunk Utilization
- Archetype数
- Structural Change
- Sync Point
- GC Allocation
- Native Memory
- Baking Cost
- GameObject Bridge Cost
- Player / IL2CPP
- Target Device
- DebugとAuthoring Cost

性能ArchitectureはBefore / AfterとRevert条件なしに採用確定しない。

### 対比例：Data-parallel Simulation

処理方式の候補を比較する。性能優位を断定する例ではない。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| 少数の局所挙動 | `new NativeArray<Vector3>(count, Allocator.Persistent)` を根拠なく追加 | `transform.position += velocity * deltaTime;` | 少数Componentの局所挙動ではNativeContainer管理の追加理由がない。 |
| 大量・同質の更新 | `target.position += velocity * deltaTime;` のGameObject個別更新だけを唯一の候補にする | `positions[index] += velocities[index] * deltaTime;` （データ更新案） | Job/Burst・ECSとGameObject Baselineを比較。移行・依存・Baking・Bridge・実機計測を評価。 |

## 16. Architecture Decision output

Local Behavior Fast Pathで完結しないFeature / System以上のArchitecture判断では次を含む。構造設計のみの依頼では、要求と責務、型、File / Folder配置、主要依存、重要な判断を提示し、依頼範囲外の実装・実行検証・検証基盤を追加しない。

1. Goal
2. Scope
3. Confirmed src/unityagent/context
4. Ownership and Lifetime
5. Change Axes
6. Candidate Architectures
7. Selected Architecture
8. Rejected Alternatives
9. Type / File / Folder Plan
10. Types Kept in the Same File
11. Intentionally Not Created Types
12. Dependency Direction
13. Data and Execution Flow
14. Serialization Contracts
15. Validation Plan
16. Re-evaluation Conditions

Type / File / Folder Planでは、各型の責務・配置・主要依存と、重要な分割・統合理由を示す。Owner、Lifetime、Consumers等は判断に関係する範囲で明確にする。既存の設計書や回答にまとめ、同じ判断のためだけに別資料を要求しない。
