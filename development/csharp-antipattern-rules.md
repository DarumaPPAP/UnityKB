---
title: "C# Anti-pattern Rules"
type: standard
status: draft
source_checked: "2026-11-05"
sources:
  - "https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/CSHARP_ANTIPATTERN_RULES.md"
---

# C# Anti-pattern Rules

## Correctness and contracts

- CS-API-001: Public API or serialized contract changed without compatibility plan.
- CS-NULL-001: Nullable or collection return contract is ambiguous.
- CS-EX-001: Empty/swallowed catch or exception used as ordinary control flow.
- CS-EX-002: `throw ex;` destroys the original stack trace.
- CS-ASYNC-001: Public `async void` outside event/Unity callback.
- CS-ASYNC-002: `.Result`, `.Wait()` or `.GetAwaiter().GetResult()` blocks normal flow.

### 対比例：Correctness and contracts

各Findingの対象条件に限定したコード断片または検証記録の対比例。必要なメンバー・型・環境は前提として存在する。置き換えで既存契約を変えず、静的な例を実機検証の代わりにしない。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| CS-API-001 | `[SerializeField] private int _newId;` （旧名を無条件に変更） | `[SerializeField] private int _id;` （既存名を保持） | 改名要求がある場合は互換性を検討。 |
| CS-NULL-001 | `return null;` と `return results;` を空集合契約の同一APIで混在 | `return Array.Empty<Entry>();` （該当要素がない分岐） | 空集合を返す契約の場合。存在する結果はそのまま返す。未取得と空集合が異なるなら区別。 |
| CS-EX-001 | `int.Parse(input)` をcatchで通常分岐 | `int.TryParse(input, out int count)` | 入力不正の場合。[Runtime safety](coding-standards.md#runtime-safety)参照。 |
| CS-EX-002 | `throw ex;` | `throw;` | 同じcatchで再throwする必要がある場合。不要なcatchは追加しない。 |
| CS-ASYNC-001 | `async void LoadAsync()` | `async Task LoadAsync()` | 通常の非同期APIでは完了・失敗を呼出側で観測可能にする。Callback例外を維持。 |
| CS-ASYNC-002 | `var value = task.Result;` | `var value = await task;` | 非同期の呼出経路が前提。同期契約を無断変更しない。 |

## Unity runtime

- CS-UNITY-001: `Update` or per-frame callback does work whose frequency can be reduced.
- CS-UNITY-002: Repeated `GetComponent`, `Find`, `Camera.main` or hierarchy search in a hot path.
- CS-UNITY-003: `Renderer.material` creates unintended material instances.
- CS-UNITY-004: Editor behavior is treated as Player/IL2CPP proof.

### 対比例：Unity runtime

各Findingの対象条件に限定したコード断片または検証記録の対比例。必要なメンバー・型・環境は前提として存在する。置き換えで既存契約を変えず、静的な例を実機検証の代わりにしない。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| CS-UNITY-001 | `Update()` でButton操作を毎Frame監視 | `_button.onClick.AddListener(Confirm);` | 既存Eventを使用し購読解除も行う。[Lifecycle](architecture-decision-policy.md#対比例unity-lifecycle-first)参照。 |
| CS-UNITY-002 | `GetComponent<Camera>().fieldOfView` を毎Frame評価 | `_camera.fieldOfView` | 同一CameraのLifetimeと変更条件が明確な場合だけ取得結果を保持。 |
| CS-UNITY-003 | `renderer.material.color = color;` （無自覚なMaterial生成） | `renderer.SetPropertyBlock(properties);` | 個別Property設定済みBlock。SRP Batcher等との相性を比較。Material Instanceが必要なら所有・解放を明示。 |
| CS-UNITY-004 | Editor成功なのでIL2CPPもPASS | Editor: PASS / Player・IL2CPP: NOT RUN | Player・実機の証拠がなければ未検証。 |

## Allocation and performance

- CS-PERF-001: LINQ, closure, iterator, array, collection or string allocation in a measured hot path.
- CS-PERF-002: Boxing through interface/object/enum/params usage in a hot path.
- CS-PERF-003: Repeated enumeration or avoidable collection copying.
- CS-PERF-004: Expensive log argument construction when logging is disabled or filtered.

### 対比例：Allocation and performance

計測でHot Pathと確認された場合の例。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| CS-PERF-001 | `var result = items.Where(IsValid).ToArray();` | `foreach (var item in items)` 内で `if (IsValid(item))` の場合に `Consume(item);` | 結果配列が不要でその場で消費する場合。評価順・複数回利用・出力契約を維持。 |
| CS-PERF-002 | `object boxed = count;` | `int value = count;` | objectとして扱う必要がない経路。実際のBoxingを確認。 |
| CS-PERF-003 | `var copy = new List<int>(ids);` を毎Frame生成し読取 | `foreach (int id in ids)` で直接読取 | Snapshotが不要で列挙中の変更がない場合。 |
| CS-PERF-004 | `Debug.Log(BuildDiagnosticMessage());` （無効ログ用の高価な文字列生成） | `if (Debug.unityLogger.logEnabled)` の内側で `Debug.Log(BuildDiagnosticMessage());` | ログ無効時の生成を省略。LogTypeフィルタも必要なら確認。安価なログまで無条件にGuardしない。 |

## Structs

- CS-STRUCT-001: Mutable struct with unclear identity/value semantics.
- CS-STRUCT-002: Large struct copied repeatedly or passed through interfaces/object.
- CS-STRUCT-003: Struct default value is invalid or surprising.
- CS-STRUCT-004: Defensive copies caused by readonly/interface/property access.

A struct is not automatically a problem. Evaluate value semantics, size, immutability, default validity, copying, boxing and Burst/Jobs constraints.

### 対比例：Structs

各Findingの対象条件に限定したコード断片または検証記録の対比例。必要なメンバー・型・環境は前提として存在する。置き換えで既存契約を変えず、静的な例を実機検証の代わりにしない。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| CS-STRUCT-001 | `S_PLAYER_STATE copy = player;` の変更がplayerへ反映されると仮定 | `PlayerState state = player;` （共有参照が要求のClass） | 値コピーが仕様ならStructでよい。共有可変IdentityならClassを先に評価。 |
| CS-STRUCT-002 | `Process(sample);` （大きなreadonly値を値渡し） | `Process(in sample);` （対応するin契約） | 読取専用の大きな値のコピーが実測で問題の場合。小さい型や防御的コピーも評価。 |
| CS-STRUCT-003 | `default(S_RANGE)` を空範囲扱いするがdefaultで契約破綻 | `beginIndex == endIndex` を空範囲とする値設計 | defaultのゼロ初期化が意味のある状態になる場合。必須初期化型はClass等を評価。 |
| CS-STRUCT-004 | `public int Length => _length;` （mutable structの非readonlyメンバー） | `public readonly int Length => _length;` | readonly参照から呼ぶ副作用のないgetter。実際の防御的コピーとコンパイラ条件を確認。 |

## AOT, reflection and jobs

- CS-AOT-001: Reflection/dynamic/runtime generic construction without IL2CPP stripping plan.
- CS-JOB-001: Managed object/array/string enters Burst or Job code.
- CS-JOB-002: NativeContainer ownership or dependency completion is unclear.
- CS-JOB-003: Job is completed too early, destroying parallelism, or too late, risking correctness.

### 対比例：AOT, reflection and jobs

各Findingの対象条件に限定したコード断片または検証記録の対比例。必要なメンバー・型・環境は前提として存在する。置き換えで既存契約を変えず、静的な例を実機検証の代わりにしない。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| CS-AOT-001 | `Activator.CreateInstance(type)` （型の保持・Player検証計画なし） | `new EnemyState()` | 生成型が既知の場合。Reflectionが要求ならIL2CPP/stripping対応とPlayer検証。 |
| CS-JOB-001 | `string[] labels` をBurst JobのFieldに格納 | `NativeArray<int> labelIds` | JobにIDだけが必要な場合。文字列はManaged側で解決しNativeContainer所有権を管理。 |
| CS-JOB-002 | `JobHandle handle = job.Schedule();` → `positions.Dispose();` | `JobHandle handle = job.Schedule();` → `handle.Complete();` → `positions.Dispose();` | このJobだけが利用し、この地点が解放時点の場合。複数Job依存やDispose(JobHandle)も評価。 |
| CS-JOB-003 | `JobHandle handle = job.Schedule();` の直後に `handle.Complete();` （待つ必要なし） | `JobHandle handle = job.Schedule();` → 独立処理 → `handle.Complete();` | 結果利用・解放前に完了。独立処理と並列化できる条件で比較。 |

## Design

- CS-DESIGN-001: Mutable static state, static event, Singleton or Service Locator introduces hidden lifetime.
- CS-DESIGN-002: Manager/Controller/Util/Common/Helper has no precise responsibility.
- CS-DESIGN-003: Unrequested abstraction, cache, pool, fallback or debug system increases complexity.

Each finding must include severity, confidence, affected path, conditions, safe-fix level and required evidence.

### 対比例：Design

各Findingの対象条件に限定したコード断片または検証記録の対比例。必要なメンバー・型・環境は前提として存在する。置き換えで既存契約を変えず、静的な例を実機検証の代わりにしない。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| CS-DESIGN-001 | `public static int CurrentHealth;` | `public int CurrentHealth { get; private set; }` | 個々の戦闘Instanceが所有する場合。共有が明示仕様なら初期化・Reset・Lifetimeを確認。 |
| CS-DESIGN-002 | `Utils.Play(clip);` （単なる転送） | `_audioSource.PlayOneShot(clip);` | 既存Componentで成立する局所処理。 |
| CS-DESIGN-003 | `new ObjectPool<Enemy>(...)` を負荷根拠なく追加 | `Instantiate(_enemyPrefab);` （低頻度・既存契約を満たす） | Poolは生成破棄の負荷、最大負荷、Memory・初期化・Resetの代償で評価。 |

