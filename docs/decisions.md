# 技術・設計上の決定

最終更新日: 2026-10-18（DEC-069: モバイルUIの全画面スケルトンローディングと白基調Liquid Glassの方針を同期）

この文書は、過去の方針と最新方針を混同しないための決定記録である。旧方針を消さず、何から何へ変更したかを残す。環境構築だけでは判断できない内容は「未確定」とする。

## 状態

- **採用**: 現在の方針として有効
- **暫定採用**: 現在使用しているが、追加判断により変更する可能性がある
- **未確定**: プロダクトまたは運用上の判断が必要
- **廃止**: 以前は採用していたが使用しない
- **置換**: 別の方針に置き換えられた

## 現在有効な主要方針

- 要件ソースの内容: DEC-030
- 要件ソースの参照先・同期: DEC-043
- 製品形態: DEC-044
- 技術構成・API境界: DEC-045
- 配備・配布: DEC-046
- 認証連携・認可実施点: DEC-047（login方式はDEC-033とDEC-057）
- Web技術の扱い: DEC-048
- 開発品質・CI・依存更新: DEC-049
- 初期機能と後続機能: DEC-034
- アカウント種別と権限: DEC-035
- 認証と認可の分離・circle単位membership: DEC-038
- 管理者確認フロー: DEC-039
- 管理者の追加・交代・失効とaccount削除: DEC-040
- 監査ログとservice operator MFA: DEC-041
- Google / email identityの明示link: DEC-042
- 画面・通信状態: DEC-051
- profile・account recovery: DEC-052
- API契約: DEC-053
- 初期DB schema: DEC-054
- 推薦・不正対策: DEC-055（favorite集計のeligible条件・不正検知の段階導入・most_favorited専用の順序とpaginationはDEC-061）
- manager確認の証拠・SLA・保持: DEC-056
- iOS Sign in with Apple: DEC-057
- 非機能目標: DEC-058
- Pull Requestのmerge方式: DEC-059
- commit author email: DEC-060
- most_favoritedの集計対象・段階的不正対策・安定順序・pagination: DEC-061
- サークル評価項目（5項目のrating + 男女比カテゴリ）: DEC-062
- S5検索のrating除外・男女比filterのUI選択肢・離散値chip複数選択: DEC-063
- Claude Codeのsecurity audit skill: DEC-065
- S5検索のエリア段階実装・年間費用・通常タグ検索・活動時間帯: DEC-066（共通仕様は`docs/search-s5-spec.md`）
- FR-005の検索結果0件時UX（通常タグによる再検索導線）: DEC-067（共通仕様は`docs/search-s5-spec.md` 4.5）
- モバイルUIの全画面スケルトンローディングと白基調Liquid Glass（方針のみ。具体設計・実装は未完了）: DEC-069

DEC-001からDEC-043には、検討経緯を残すため旧方針も記録している。状態が「置換」の決定内容や補足は現在の採用方針ではないため、上記の決定と各正式仕様を優先して読む。

## 記録形式

```markdown
## DEC-XXX: タイトル

- 日付:
- 状態:
- 決定内容:
- 決定理由:
- 旧方針:
- 根拠:
```

## DEC-001: 製品の主対象をiOS・Androidアプリとする

- 日付: 2026-07-17までに決定、2026-07-25に再確認
- 状態: 置換
- 決定内容: 主なユーザー向けクライアントをiOS・Androidアプリとする。
- 決定理由: Webではなく両OSのアプリとして初期開発する方針が明示され、Simulator / Emulatorを含む環境も構築済みである。
- 旧方針: Next.js Webアプリ中心の環境構築方針。途中でDEC-015によりWebへ戻したが、DEC-023で再度置換した。
- 根拠: `mobile/`、`docs/development-setup.md`、本workの明示指示。

## DEC-002: モバイルにReact NativeとExpoを使用する

- 日付: 2026-07-17、2026-07-25に再採用
- 状態: 置換
- 決定内容: React Native、Expo、TypeScript、Expo Routerを初期製品のモバイル基盤とする。
- 決定理由: iOS・Androidを共通コードベースで開発でき、Xcode SimulatorとAndroid Emulatorで確認できる環境がある。学生チームが2つのnative codebaseを保守するより負担が小さい。
- 旧方針: DEC-015で将来候補へ変更したが、DEC-023で初期製品へ戻した。
- 根拠: `mobile/package.json`、`mobile/app.json`、`docs/development-setup.md`。

## DEC-003: バックエンドにFastAPI、データベースにPostgreSQLを使用する

- 日付: 2026-07-17、2026-07-25に正式採用
- 状態: 置換
- 決定内容: FastAPI、Pydantic、SQLAlchemy、psycopgとPostgreSQLを使用する。ローカルは現在のPostgreSQL 16を使用する。
- 決定理由: モバイルから独立したAPI契約を提供し、サークル単位の認可、審査、監査をサーバーへ集約できる。SQLiteとの差異も避けられる。
- 旧方針: DEC-017でFastAPIをWeb初期製品から外したが、モバイル初期製品への変更に伴いDEC-024で置換した。
- 根拠: `backend/`、`backend/compose.yaml`、`docs/architecture.md`。

既存コードが存在することだけを採用理由にしない。二言語・別デプロイの負担より、認可を信頼できるAPI境界へ集約する利点を優先した。

## DEC-004: クライアントとバックエンドをHTTP / JSON APIで接続する

- 日付: 2026-07-17、2026-07-25に正式採用
- 状態: 置換
- 決定内容: ExpoアプリはFastAPIのversioned HTTP / JSON APIを利用する。
- 決定理由: iOS・Androidで共通の契約を使え、DBをアプリへ直接公開せずに認証・認可・入力検証を一か所で行える。
- 旧方針: Next.js Server Components / Server ActionsからSupabaseを直接利用するWeb案。
- 根拠: `docs/architecture.md`。

## DEC-005: Next.jsを技術検証用として残す

- 日付: 2026-07-17、2026-07-25に再確認
- 状態: 置換
- 決定内容: ルートのNext.jsはFastAPI接続とサークル・イベント表示を確認する既存技術検証として当面保持する。
- 決定理由: API確認に利用できる一方、製品クライアントへする必要はない。
- 旧方針: DEC-016で製品Web基盤へ昇格したが、DEC-027で再び製品対象外へ変更した。
- 根拠: `app/`、`lib/api.ts`、`docs/architecture.md`。

Next.jsへ初期製品機能を追加しない。削除または別保管する時期は未確定とする。

## DEC-006: Chakra UIを導入しない

- 日付: 2026-07-17までに決定
- 状態: 採用
- 決定内容: 過去の環境構築資料にあるChakra UIを現在の構成へ追加しない。
- 決定理由: 現在の依存関係に含まれず、製品クライアントはReact Native / Expoであるため、要件・design decisionなしにWeb向けUI libraryを追加しない。
- 旧方針: Chakra UI導入手順を含むWeb環境構築案。
- 根拠: ルートと `mobile/` の `package.json`。

## DEC-007: JavaScript依存関係はnpmで管理する

- 日付: 2026-07-17
- 状態: 採用
- 決定内容: ルートと `mobile/` を別々のnpm projectとして管理し、それぞれの `package-lock.json` を使用する。
- 決定理由: 現在のprojectがnpmで生成・導入され、lockfileが存在するため。
- 旧方針: なし。
- 根拠: 2つの `package.json` と `package-lock.json`。

## DEC-008: バックエンド依存関係はDocker内のpipで導入する

- 日付: 2026-07-17
- 状態: 暫定採用
- 決定内容: 現在は `backend/requirements.txt` をDocker build時にpipで導入する。
- 決定理由: 現在のローカル構成を再現できる。
- 旧方針: uvは端末へ導入したが、backend projectの依存管理には未採用。
- 根拠: `backend/Dockerfile`、`backend/requirements.txt`、`docs/development-setup.md`。

現在のversion範囲指定は完全なlockではない。uvへ移行するかpipのlock方式を採用するかは、初期実装workで決定する。

## DEC-009: 認証方式と権限モデルを未確定とする

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: 環境構築時点では認証方式を決めない。
- 決定理由: 認証コードと正式要件がなかったため。
- 旧方針: なし。
- 根拠: 2026-07-25時点の実装監査。

DEC-019のGoogle OAuth案を経て、DEC-025の一般メール＋パスワードとサークル別手動審査へ置換した。

## DEC-010: ホスティング、デプロイ、配布方式を未確定とする

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: 環境構築時点ではAPI、DB、Web、EAS、ストア、CIの採用先を決めない。
- 決定理由: ローカル環境だけが構築されていたため。
- 旧方針: なし。
- 根拠: 2026-07-25時点の実装監査。

Web向けのDEC-020を経て、モバイル配布を含むDEC-026へ置換した。

## DEC-011: 要件文書と認証文書は要件確定workで作成する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: `requirements.md` と `authentication.md` を環境構築情報だけから推測して作らない。
- 決定理由: 要件定義と認証設計はプロダクト判断を必要とするため。
- 旧方針: なし。
- 根拠: 環境構築workの明示指示。

本workで正式文書を作成したため、役割を終えた履歴として残す。

## DEC-012: 初期サービスは法政大学向けとする

- 日付: 2026-07-25
- 状態: 採用
- 決定内容: 初期フェーズの対象大学を法政大学とし、MARCHや大学横断検索は将来拡張とする。
- 決定理由: 1大学へ限定することで、初期データ確認と審査運用を成立させやすい。
- 旧方針: 対象大学を明示しない一般的な大学サークル検索アプリ。
- 根拠: 外部要件定義書、`docs/requirements.md`。

「ホウクル」「マークル」は仮称であり、正式名称ではない。

## DEC-013: 初期実装候補を継続検討する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: ホーム、検索、お気に入り、マイページを初期候補として整理する。
- 決定理由: 過去資料で時期と範囲が一致していなかったため。
- 旧方針: サークル・イベント一覧だけの技術検証。
- 根拠: 外部要件定義書、`docs/requirements-progress.md`。

DEC-021で初期リリース範囲を確定した。

## DEC-014: イベントとチャットの初期採用を未確定とする

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: 過去資料の不一致があるため、イベントとチャットの初期採用を保留する。
- 決定理由: サービス目的には含まれる一方、個別ページでは時期未定だったため。
- 旧方針: イベント一覧の技術検証を製品採用と混同する状態。
- 根拠: 外部要件定義書、現在の `app/events/` と `backend/main.py`。

DEC-021でイベントの閲覧・掲載・審査を採用し、チャットを初期対象外とした。

## DEC-015: 初期製品をレスポンシブWebアプリとする

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: スマートフォンとPCのブラウザで利用するWebを初期製品とし、iOS・Androidアプリを将来候補とする。
- 決定理由: 当時の依頼をWebアプリとして解釈し、ストア対応を減らす判断をした。
- 旧方針: DEC-001のiOS・Android主対象、DEC-002のExpo正式採用。
- 根拠: 旧版 `docs/requirements.md` と `docs/architecture.md`。

この解釈はユーザーの意図と異なっていた。初期からiOS・Androidアプリを開発する明示指示により、DEC-023で置換した。

## DEC-016: Next.jsを製品Web基盤として採用する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: Next.js App Router、React、TypeScript、Tailwind CSSを製品Webに使用する。
- 決定理由: Web前提ではSSRとVercel運用に利点があった。
- 旧方針: Next.jsを技術検証だけにする方針、およびReact + Vite案。
- 根拠: 旧版 `docs/architecture.md`。

製品形態をiOS・Androidへ戻したため、DEC-027で製品構成から外した。Next.jsは既存技術検証としてのみ保持する。

## DEC-017: FastAPIを初期製品構成から外す

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: Web初期リリースではFastAPIと専用API hostingを使用しない。
- 決定理由: Next.js + SupabaseのWeb案では構成要素を減らせたため。
- 旧方針: DEC-003のFastAPI / PostgreSQL構成。
- 根拠: 旧版 `docs/architecture.md`。

モバイルアプリには独立API境界が必要であり、複雑な認可を集約するため、DEC-024でFastAPIを正式採用した。

## DEC-018: SupabaseでPostgreSQL、Auth、Storageを統合する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: Next.jsからSupabase PostgreSQL、Auth、Storageを利用し、ローカルもSupabase CLIへ移行する。
- 決定理由: Web案でDB、認証、画像、RLSを一つのサービスへまとめるため。
- 旧方針: SQLite案、plain PostgreSQL Compose。
- 根拠: 旧版 `docs/architecture.md`。

DEC-024により、Supabase PostgreSQL / Auth / Storageは本番サービスとして継続採用するが、業務データはFastAPI経由とし、ローカルは現在のPostgreSQL 16 Composeを使用する。SQLiteは引き続き不採用である。

## DEC-019: Google OAuthと手動権限審査を採用する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: Supabase Auth経由のGoogle OAuthを一般ログインに使い、サークル権限は手動審査する。
- 決定理由: 独自passwordを持たずに認証する案だったため。
- 旧方針: メール＋password、大学domain一致を重視する案。
- 根拠: 旧版 `docs/authentication.md`。

大学Googleアドレスでの認証は不要という明示指示により、DEC-025の一般メール＋パスワードへ置換した。大学Google Workspaceの利用可否は、初期要件の確認事項からも外した。

## DEC-020: VercelとSupabaseへデプロイする

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: WebをVercel、DB/Auth/StorageをSupabaseへ配置する。
- 決定理由: Next.js Web案の配信先を単純化するため。
- 旧方針: Vercel / Cloudflare、Render、Supabaseを組み合わせる案とデプロイ未決定。
- 根拠: 旧版 `docs/architecture.md`。

Web初期製品を取りやめたため、DEC-026のRender + Supabase + EAS + App Store / Google Play構成へ置換した。Vercelは初期製品で使用しない。

## DEC-021: 初期リリース範囲を検索・掲載・審査へ限定する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: サークル・イベントの一覧、詳細、検索、一般ユーザーのお気に入り・通報、運営者の掲載・変更申請、管理者の審査・非公開化・権限管理を初期範囲とする。
- 決定理由: サービスの中心価値と情報の信頼性を成立させる最小範囲である。
- 旧方針: イベント・チャットの時期が資料間で不一致、個人向けレコメンドを初期実装とする案。
- 根拠: `docs/requirements.md`。

チャット、DM、レコメンド、通知、口コミ、参加申込、決済、広告、有料上位表示、複数大学検索は初期対象外とする。旧版にあった「ネイティブアプリは初期対象外」という記述はDEC-023により無効である。

## DEC-022: 承認済み公開版と審査中の変更版を分離する

- 日付: 2026-07-25
- 状態: 採用
- 決定内容: サークル・イベントは不変の本体とrevisionを分け、審査中の変更が承認済み公開版を上書きしない構造にする。
- 決定理由: 更新中に公開情報が消えることと、未承認変更が公開されることを防ぐため。
- 旧方針: `circles` / `events` 自体へ状態を直接持たせる案と、現在の単一行試作。
- 根拠: `docs/requirements.md`、`docs/architecture.md`。

詳細schemaと状態遷移は初期実装workでmigrationとテストを含めて確定する。

## DEC-023: 初期製品をiOS・Androidアプリとして再確定する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: `mobile/` のExpo projectを初期製品とし、最初の機能実装からiOS・Androidを対象にする。
- 決定理由: ユーザーがWebではなくiOS・Androidアプリを希望しており、両OSのSimulator / Emulator環境も構築・確認済みである。
- 旧方針: DEC-015のレスポンシブWeb初期製品。
- 根拠: 本workの明示指示、`docs/development-setup.md`。

サークル検索などを提供する製品Webサイト、Webアプリ、別管理Web画面は初期実装に含めない。ストア必須のPrivacy Policy、Support URL、Universal/App Links検証ファイルを公開する最小限の静的ページは例外とする。

## DEC-024: Expo + FastAPI + PostgreSQLを正式構成とする

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: 製品clientはReact Native / Expo、APIはFastAPI、DBはPostgreSQLとする。開発DBはDocker ComposeのPostgreSQL 16、本番DBはSupabase PostgreSQLとする。
- 決定理由: 両OSを1コードベースで開発し、認証・サークル別認可・審査・監査を独立APIへ集約できる。開発と本番でSQLiteとの差異を持ち込まない。
- 旧方針: Next.js + Supabase + Vercel、React + Vite + FastAPI + SQLite。
- 根拠: `docs/architecture.md`、`docs/development-setup.md`、現在のリポジトリ。

Supabaseへの直接client書込みは初期採用しない。業務データはFastAPIを経由する。

## DEC-025: 一般メール＋パスワード認証と手動運営者審査を採用する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: Supabase Authのメールアドレス＋パスワードとメール確認を採用する。大学Googleアカウント、Google OAuth、大学domain制限は実装しない。サークル権限は管理者が手動審査する。
- 決定理由: 大学accountへの依存をなくし、一般利用者の登録とサークル運営資格を明確に分離できる。パスワード管理はSupabaseへ委ねる。
- 旧方針: DEC-019のGoogle OAuthと、大学Google Workspaceを候補として検証する方針。
- 根拠: 本workの明示指示、`docs/authentication.md`。

`owner`、`editor`、`service_admin` はTOTP MFAを必須とする。

## DEC-026: Render、Supabase、EAS、各ストアへ配備する

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: FastAPIをRender、PostgreSQL/Auth/StorageをSupabase、モバイルbuildと提出をEAS、配布をApp Store / Google Playとする。ストア必須文書とUniversal/App Links検証ファイルはRender Static Siteで公開する。
- 決定理由: FastAPIとExpoを各公式・標準的な配備経路で管理でき、学生チームでも署名・secret・deployを共有しやすい。
- 旧方針: DEC-020のVercel + Supabase Web構成、および配布先未決定。
- 根拠: `docs/architecture.md`、各サービスの2026-07-25時点の公式仕様。

開発は無料枠を利用できる。Render Freeは休止し、Supabase Freeは自動backupがないため、安定公開では有料planを前提とする。具体的なplanと月額上限は未確定である。

## DEC-027: Web技術を製品経路から外す

- 日付: 2026-07-25
- 状態: 置換
- 決定内容: Next.js、Vercel、React + Viteを初期製品の構成に使用しない。Next.jsは既存API確認用の技術検証としてだけ保持する。
- 決定理由: 初期製品はiOS・Androidアプリであり、同時に製品Webを保守すると学生チームの範囲と費用が増える。
- 旧方針: Next.js製品WebとVercel配信、またはReact + Vite製品Web。
- 根拠: DEC-023、`docs/architecture.md`。

Web向け公開ページが将来必要になった場合は、別の要件・decisionとして再評価する。

## DEC-028: 実測済み開発環境の基準を `development-setup.md` とする

- 日付: 2026-07-25
- 状態: 採用
- 決定内容: 開発端末、導入済みtool、Simulator / Emulator、起動・接続確認の事実は `docs/development-setup.md` を基準とする。
- 決定理由: 過去資料の想定構成と実際の環境を混同しないため。
- 旧方針: 要件資料や会話中の構成案を、環境構築済みの事実として扱う状態。
- 根拠: `docs/development-setup.md`。

同文書が示すとおり、ホストの `python3` は3.9.6、`python3.13` はuv管理の3.13.14を指す。現在のFastAPIはDocker内Pythonを使用する。

## DEC-029: 開発情報源とツールの役割を分離する

- 日付: 2026-07-25
- 状態: 採用
- 決定内容: プロダクト要件、タスク、担当、進捗はNotion、技術仕様と開発ルールはリポジトリ文書、実装はGit、議論はSlackで管理する。CodexはNotionとリポジトリの正式情報を確認して作業する。
- 決定理由: Slack上の会話が無承認で仕様へ変わることを防ぎ、要件、技術仕様、実装事実の責任範囲を明確にするため。
- 旧方針: 開発ツール間の正式な情報源と承認フローは未定義。
- 根拠: `docs/development-workflow.md`、`.codex/config.toml`。

Notion MCPの読み取りは通常利用できる設定とし、書き込み相当のtoolはユーザー承認を要求する。SlackとCodex Cloudの直接連携は、GitHubとCodex Cloudの開発運用が安定するまで導入しない。

## DEC-030: 合意済みの第1回要件定義議事録を最優先の要件ソースとする

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: 共同製作者間で合意済みの「第1回要件定義議事録」の内容を正式な製品要件として採用し、過去の議事録、過去版Markdown、過去の会話と相違する場合は同議事録を優先する。現在の参照先と同期手順はDEC-043で定める。
- 決定理由: ユーザーが共同製作者とのconsensusを明示し、同文書の内容で進めることを決定したため。
- 旧方針: repository外の同議事録を作成途中の過去資料として扱い、2026-07-25版 `docs/requirements.md` を優先する方針。
- 根拠: 2026-08-21の明示指示、次のsource snapshot。

同期時点の参照履歴snapshot（一次情報ではない）:

- 会議日: 2026-07-16
- file更新日時: 2026-08-20 15:04:30 +0900
- SHA-256: `0768944180a8db8cea9393df6a7c0606190ec067fdb088eeba7cfee4f7597d84`
- 参照履歴: Notion「アプリ開発プロジェクトWiki」→「議事録」DB→「第1回要件定義議事録」から同期したローカルexport

Notionをproduct requirementsの正式管理先とするDEC-029は維持する。今回使用したCloud上Markdownは、Notionページから同期した時点を識別する参照履歴として残す。正式な参照場所をCloud上MarkdownからNotionページへ明確化する変更はDEC-043に記録する。

## DEC-043: 要件定義の一次情報をNotionの議事録ページとする

- 日付: 2026-08-23
- 状態: 採用
- 決定内容: 今後の正式な要件定義の一次情報を、Notionの「アプリ開発プロジェクトWiki」内にある「議事録」データベースの「第1回要件定義議事録」ページとする。`docs/requirements.md`、`docs/requirements-progress.md`、要件レビュー等のリポジトリ文書は、このページを同期したレビュー用スナップショットとして維持する。
- 決定理由: 共同製作者が合意した要件を、更新・承認状態を含めて共同管理できる場所を将来の参照先として明確にするため。ローカルCloud上のexportだけを一次情報とすると、Notionで更新された内容とのずれや古いコピーを根拠にした実装が起きるため。
- 旧方針: 2026-08-21の同期時点では、Cloud上のMarkdown exportを「現在の要件source」と説明し、そのpathとhashをリポジトリへ記録していた。exportは今回の同期対象を識別する履歴情報へ位置付けを変更する。
- 根拠: 2026-08-23の読み取り確認で、指定ページが「アプリ開発プロジェクトWiki」配下の「議事録」データベースに存在することを確認した。ユーザーによる正式な参照先の指定。

運用上、Notionページを確認してからリポジトリ文書を同期する。Notionページとリポジトリ文書に差異がある場合は、差異・更新日時・実装影響を報告し、同期と承認が済むまで不明な要件を実装しない。Notionが一時的に利用できない場合は最後の同期済みスナップショットを読み取り・診断に限って使用し、要件変更の根拠にはしない。Notionのprivate URLやpage IDは、公開され得るリポジトリ文書へ記録しない。

## DEC-031: 初期製品をレスポンシブWebアプリケーションへ変更する

- 日付: 2026-08-21
- 状態: 置換
- 決定内容: 初期製品をスマートフォンとPCのbrowserで利用するresponsive Web applicationとする。
- 決定理由: DEC-030のsourceが製品をWeb applicationとして定めているため。
- 旧方針: DEC-023のiOS / Android native app initial product、DEC-027のproduct Web除外。
- 根拠: DEC-030、`docs/requirements.md`。

この方針は2026-09-01の共同開発者との再確認によりDEC-044へ置換した。`mobile/` とSimulator / Emulator環境を正式product routeへ戻し、製品WebとPC browser版は初期対象から外した。

## DEC-032: Next.js + Supabase + Vercelを正式構成とする

- 日付: 2026-08-21
- 状態: 置換
- 決定内容: Next.js App Router / React / TypeScript / Tailwind CSSをproduct Web、SupabaseをPostgreSQL / Auth / Storage、Vercelをhostingとする。initial productではFastAPIを使用しない。
- 決定理由: Web要件に一致し、frontendとserver処理をTypeScript projectへまとめ、少人数の学生チームが2言語・2deploy・JWT/API型同期を保守する負担を減らせるため。SupabaseがGoogleとemail/password auth、PostgreSQL、Storageを統合できるため。
- 旧方針: DEC-024のExpo + FastAPI + PostgreSQL、DEC-026のRender / EAS / app store構成。
- 根拠: DEC-031、`docs/architecture.md`、Next.js・Supabase・Vercelの公式仕様。

この方針はDEC-045、DEC-046、DEC-048へ置換した。React + ViteとSQLiteは引き続き不採用とする。

## DEC-033: 初期認証に一般Google loginとemail/passwordを採用する

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: Supabase Authを用い、一般Google accountのGoogle OAuthとemail/passwordをinitial loginにする。一般学生とcircle managerでlogin UIを共通にする。
- 決定理由: DEC-030のsourceに両方式がinitial implementationとして記載され、Supabase AuthがReact Nativeから両方を扱えるため。
- 旧方針: DEC-025のemail/passwordのみ、Google OAuth初期不採用。
- 根拠: DEC-030、`docs/authentication.md`。

大学Google accountを必須にせず、university domain restrictionとuniversity SSOを実装しない。Google account所有だけでcircle managerを自動承認しない。モバイルでのtoken受け渡しとFastAPIでの検証はDEC-047、iOS審査上のlogin選択は同決定のrelease gateに従う。

## DEC-034: initial scopeをhome personalization・search・favorite・my pageとする

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: personalized home、詳細なcircle search、favorite、my page、circle page / card、circle management、report / shareをinitial scopeとする。eventは2026年度内を目標とするが時期未定、chatは時期未定とする。
- 決定理由: DEC-030のsource内の「初期実装」「ホウクルで実装」「実装時期未定」の区分に従うため。
- 旧方針: DEC-021のpersonalization除外とevent initial inclusion。
- 根拠: DEC-030、`docs/requirements.md`。

initial my pageに記載されたevent / chat関連項目は、各機能の提供開始後に有効化する。initialからplaceholderを表示するかは未確定とする。

## DEC-035: account typeとservice operation privilegeを分離する

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: 新規登録時の「guest / manager」は一般学生とcircle manager希望として扱う。circle manager希望は確認待ち状態であり、確認前にedit権限を与えない。service operatorはpublic signupから取得できない。
- 決定理由: sourceの同一login UXとaccount type選択を維持しつつ、service-wide privilegeのself-assignmentを防ぐため。
- 旧方針: source内で「管理者」がcircle managerとservice operatorのどちらか明確でない状態、および旧 `owner` / `editor` / `service_admin` model。
- 根拠: `docs/requirements.md`、`docs/authentication.md`。

circle manager内をowner / editor等へ分けるかは未確定とする。後続のDEC-038で、初期は`manager`だけを採用する方針へ具体化した。

## DEC-036: non-functional requirementの数値を再度未確定とする

- 日付: 2026-08-21
- 状態: 置換（DEC-058）
- 決定内容: authoritative sourceのnon-functional requirements欄が空のため、旧mobile仕様にあった3秒、99.5%、RPO 24時間、RTO 8時間等を合意済み正式値として引き継がない。review候補として再評価する。
- 決定理由: sourceにない数値をconsensus済みとして扱わず、iOS・Androidアプリ、FastAPI、PostgreSQL、ストア配布に合う測定対象・条件を改めて合意するため。
- 旧方針: 2026-07-25版 `docs/requirements.md` のmobile向けnon-functional target。
- 根拠: DEC-030、`docs/requirements-review-2026-08-21.md`。

iOS / Androidの対応OS・端末、アプリ起動・API応答、accessibility、offline / poor network、availability、backup、security、operation、store release、costを別途合意する。

## DEC-037: email address忘れ機能へsecurity gateを設ける

- 日付: 2026-08-21
- 状態: 置換（DEC-052）
- 決定内容: nickname、university、birth date一致後にemail addressを表示する合意済み機能は保持するが、追加本人確認、表示方式、rate limit、auditを決定するまで実装しない。
- 決定理由: 3項目だけではaccount所有者を十分に確認できず、完全なemail address表示がaccount列挙と個人情報漏えいにつながり得るため。
- 旧方針: 同3項目の一致だけで完全なemail addressを表示する記述、および過去の同機能を全面除外する方針。
- 根拠: `docs/requirements.md`、`docs/authentication.md`、security review。

この時点ではblockerとして明示した。後続のDEC-052で、完全・一部emailを表示しない安全な回復flowへ置き換えた。

## DEC-038: AuthenticationとAuthorizationを分離し、管理者権限をcircle単位で管理する

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: Googleまたはemail/passwordによるAuthenticationと、特定circleを管理できるAuthorizationを分離する。サークル管理者権限はglobal user roleではなく、`user_id`と`circle_id`のmembershipで管理する。初期のcircle内roleは`manager`だけとし、`active`の複数管理者を許可する。
- 決定理由: Googleログイン成功はGoogle account本人の確認に過ぎず、特定サークルの代表・管理権限を証明しないため。サークル単位で管理すれば、複数circleの担当範囲と解除を明確にできるため。
- 旧方針: DEC-035でcircle manager内の`owner` / `editor`分割を未確定とし、account種別と管理者権限の境界を文書上の整理に留めていた。
- 根拠: `docs/requirements.md`、`docs/authentication.md`、`docs/architecture.md`。

クライアントのrole、Google email、大学domain、user metadataを権限の根拠にしない。2026-09-01以降は、FastAPIがSupabase Auth access tokenを検証し、保護されたDB上のcircle membershipを確認して認可する。旧Web構成のServer Action / Route Handlerを認可実施点にしない。

## DEC-039: サークル管理者の確認は初回手動確認と追加推薦・最終承認の二段階とする

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: 初回管理者は、公開・非公開を問わず、サービス運営者がサークルの存在と申請者の管理権限を確認してから承認する。既存管理者がいる場合の追加管理者は、既存`active`管理者の推薦・招待を受け付けるが、サービス運営者の最終承認後にだけ`active`とする。
- 決定理由: 公式一覧やGoogle accountは団体の存在またはaccount本人を補強しても、申請者がそのcircleを管理できることを単独では証明しないため。初回を手動確認し、追加を推薦＋運営者確認にすることで、学生チームの運用負荷と不正取得リスクを抑えるため。
- 旧方針: DEC-035の「確認待ち」までの整理、および確認証拠・公開／非公開の具体方式が未確定だった状態。
- 根拠: `docs/requirements.md`、`docs/authentication.md`、`docs/requirements-review-2026-08-21.md`。

公開サークルで公式情報がある場合は、団体の存在確認と申請者が団体窓口を管理できることの確認を分ける。公式情報があっても申請者との関係が確認できない場合は権限を付与しない。非公開サークルで既存管理者がいない場合は、サービス運営者による初回個別確認を行い、根拠不足なら承認しない。Google domain一致、共有パスワード、既存管理者だけの承認は単独方式として採用しない。

## DEC-040: 管理者の追加・交代・失効とaccount削除をmembership lifecycleで扱う

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: 管理者membershipに`pending`、`evidence_requested`、`active`、`rejected`、`revoked`、`expired`等の状態を持たせ、`active`だけに編集権限を与える。複数管理者を許可し、交代では後任を先に承認してから旧管理者を解除する。
- 決定理由: 代表者交代やaccount削除でcircleを失わせず、権限のない状態と編集可能な状態を明確に分けるため。
- 旧方針: 管理者の複数登録、交代、最後の管理者、account削除時のmembership処理が未確定だった状態。
- 根拠: `docs/requirements.md`、`docs/authentication.md`、`docs/architecture.md`。

account削除・侵害・規約違反では対象membership、申請、招待を失効させる。他に管理者がいればcircleの公開情報を継続し、最後の管理者がいなくなればcircleを未割当・編集停止としてサービス運営者が再確認する。管理者accountや一人の管理者の操作だけでcircleを自動・即時物理削除しない。

## DEC-041: 管理者権限操作を監査し、service operatorにMFAを要求する

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: 申請、追加情報要求、推薦、招待、承認、却下、解除、交代、公開・非公開化、account削除による失効を監査ログへ記録する。service operatorはMFAと重要操作前の再認証を必須とする。circle managerは初期一律MFAにせず、重要操作の再認証、通知、監査で保護する。
- 決定理由: サービス全体の権限を持つservice operatorと、circle単位のmanagerを同じ負荷で保護せず、少人数チームが継続運用できる範囲で影響の大きい操作を強く保護するため。
- 旧方針: MFAの採否と管理者権限操作の監査が未確定だった状態。
- 根拠: `docs/requirements.md`、`docs/authentication.md`、`docs/architecture.md`、Supabase MFA公式仕様、OWASP Authentication / Authorization guidance。

監査ログには実行者、対象user、対象circle、操作、前後状態、理由、確認根拠の参照、時刻、結果を残す。確認証拠の原本やpassword、provider tokenはログへ保存しない。根拠が弱い初回申請、最後の管理者解除、サービス全体の緊急操作は別担当者の確認を記録する運用を推奨する。

## DEC-042: Googleとemail/passwordのidentity linkingは本人の明示操作だけ許可する

- 日付: 2026-08-21
- 状態: 採用
- 決定内容: 1つのservice accountへGoogle identityとemail/password identityを追加する場合、ログイン済み本人がaccount設定から明示的にlinkする。provider emailが一致するだけの自動mergeは行わない。別accountの統合はsupport対応へ分離する。
- 決定理由: email一致だけでaccountを結合すると、誤結合やaccount takeoverにつながるため。複数login手段を利用したい場合の利便性は、両方の所有確認と明示操作で確保するため。
- 旧方針: Googleとemail/passwordのaccount統合を未確定とし、provider email一致時の扱いを決めていなかった状態。
- 根拠: `docs/requirements.md`、`docs/authentication.md`、Supabase users / identities公式仕様。

link、unlink、mergeの結果がサークルmembershipを別userへ移すことはない。membershipの移譲は、DEC-039とDEC-040の管理者確認・交代フローを別に通す。

## DEC-044: 初期製品をiOS・Android専用アプリとして再確定する

- 日付: 2026-09-01
- 状態: 採用
- 決定内容: 初期製品はiOS・Android向けモバイルアプリだけを提供する。製品Web、PC browser版、別管理Webは初期開発しない。サービス運営者機能も、権限で保護したモバイルアプリ内画面として設計する。
- 決定理由: ユーザーと共同開発者がBefore環境を既に構築しており、両OSアプリだけを開発する製品方針を明示的に再確認したため。環境の存在だけでなく、2名規模でもReact Native / Expoの共通codebaseで両OSを保守できる点を評価した。
- 旧方針: DEC-031のresponsive Web初期製品。DEC-023をいったん置換していたが、本決定でモバイル専用方針を再採用する。
- 根拠: 2026-09-01の明示指示、共同開発者の構築済みBefore環境、`docs/requirements.md`。

Privacy Policy、Support URL、Universal Links / App Linksの検証ファイルなど、ストア審査・OS連携に必要な最小限の静的ページは製品Webとはみなさない。公開機能を持つWebアプリへ拡張する場合は別決定を必要とする。

## DEC-045: Expo + FastAPI + PostgreSQLを正式構成として再採用する

- 日付: 2026-09-01
- 状態: 採用
- 決定内容: `mobile/` のReact Native / Expo / TypeScript / Expo Routerを製品client、`backend/` のFastAPI / Python / Pydantic / SQLAlchemy / psycopgを製品API、PostgreSQLを業務DBとする。mobileとAPIはversioned HTTPS JSON APIで接続し、業務データの読書きはFastAPIを経由する。
- 決定理由: iOS・Androidを1 codebaseで提供しながら、入力検証、circle単位認可、審査、監査を信頼できるserver境界へ集約できるため。既存コードがあることだけではなく、不正な直接書込みを避けられることと、共同開発者が既に再現できる構成であることを評価した。
- 旧方針: DEC-032のNext.js + Supabase直接利用。内容としてはDEC-024を再採用し、現在の要件に合わせてAPI認証境界を明確化する。
- 根拠: `docs/architecture.md`、`docs/development-setup.md`、`docs/authentication.md`。

ローカルDBはDocker ComposeのPostgreSQL 16、本番DBはSupabase PostgreSQLを使用する。Supabase StorageとAuthは採用するが、mobile clientから業務tableへ直接書き込まない。この時点ではAPI version、schema、migration、generated clientの方式を要確認としていた。後続のDEC-050でmigration toolにAlembicを採用し、正式schemaと最初のrevisionは引き続き要確認とした。

## DEC-046: Render、Supabase、EAS、各アプリストアを正式な配備先とする

- 日付: 2026-09-01
- 状態: 採用
- 決定内容: FastAPIはRender、PostgreSQL / Auth / StorageはSupabase、iOS・Android buildとsubmissionはEAS Build / EAS Submit、配布はApp Store / Google Playを使用する。Vercelは初期製品で使用しない。
- 決定理由: Before構成の役割を維持し、API、managed database / auth / storage、両ストア配布を小規模チームが運用可能なサービスへ分けるため。
- 旧方針: DEC-032のVercel + Supabase Web構成。内容としてはDEC-026を再採用する。
- 根拠: `docs/architecture.md`、各サービスの公式仕様。

各service / store accountの所有者、支払責任者、plan、region、budget、staging、EAS project、bundle identifier / package name、署名鍵、release権限は未確定であり、実装・release work前に決定する。

## DEC-047: Supabase Authのmobile sessionをFastAPIで検証し、DB membershipで認可する

- 日付: 2026-09-01
- 状態: 採用
- 決定内容: React NativeアプリはSupabase Authで一般Google OAuthとemail/passwordを扱い、取得したaccess tokenをHTTPSのAuthorization headerでFastAPIへ送る。FastAPIはtokenの署名、issuer、audience、expiry等を検証し、server側DBの`user_id`・`circle_id` membershipと状態を確認して認可する。
- 決定理由: Authenticationとcircle単位Authorizationを分離し、mobile内の表示やprovider metadataを権限根拠にしないため。Google login成功は特定circleの管理権限を証明しない。
- 旧方針: DEC-032 / DEC-038に含まれていたNext.js Server Action / Route HandlerとRLS中心のWeb認可実施点。login方式自体はDEC-033を継続する。
- 根拠: `docs/authentication.md`、`docs/architecture.md`、Supabase Auth / JWT公式仕様。

大学Google account、大学domain制限、大学SSOは実装しない。Apple loginの扱いは、公式条件を再確認した後続のDEC-057でiOS初期要件へ確定した。

## DEC-048: Next.jsとVercelを初期製品経路から外す

- 日付: 2026-09-01
- 状態: 採用
- 決定内容: ルートNext.jsはFastAPI read APIとの接続確認に使った既存technical verificationとしてのみ保持し、製品機能、管理画面、認証、正式デプロイを追加しない。Vercel projectは初期製品向けに作成しない。
- 決定理由: 初期製品がモバイル専用であり、同じ製品機能をWebへ重複実装・保守する必要がないため。既存検証を直ちに削除せず、混同を防いだ上で保管判断を後続へ分ける。
- 旧方針: DEC-031 / DEC-032の製品WebとVercel。
- 根拠: DEC-044、DEC-045、`docs/architecture.md`。

Next.js技術検証をarchive、別branchへ移動、または削除する時期は未確定とする。変更時はユーザーの既存作業を確認し、別決定として記録する。

## DEC-049: コーディング開始用のquality baselineを採用する

- 日付: 2026-09-14
- 状態: 採用
- 決定内容: `mobile/`はExpo SDK 57の公式互換dependency、Jest、`jest-expo`、React Native Testing Libraryを用い、`npm run check`でLint・TypeScript・testを実行する。GitHub Actionsはmobile、FastAPI / PostgreSQL、Next.js technical verificationを別jobで検査する。Dependabotはnpm、pip、Docker、GitHub Actionsを月次で確認する。mobileの公開可能なAPI URLは`EXPO_PUBLIC_API_BASE_URL`とし、secretを置かない。
- 決定理由: 無料かつ可逆的な標準toolで、大学生2人の共同開発でもlocalとPull Requestの検査を揃え、依存更新の通知量を抑えられるため。Expo標準のenvironment variableとtest手順に合わせることで独自仕組みを増やさないため。
- 旧方針: DEC-010でCIを未確定としていた状態、およびmobileでLint・型検査だけを手動実行していた状態。製品技術構成を変更する決定ではない。
- 根拠: Expo environment variable / unit testing公式資料、GitHub Actions公式資料、`docs/coding-readiness.md`。

Expo SDKは同一SDK内の互換patchへ更新した。ルートNext.js technical verificationは16.3.5へ更新し、既知Criticalを解消した。buildにはNext.js公式の`--webpack` optionを使い、制限環境でTurbopackが内部portを作れない問題を製品構成へ持ち込まない。`npm audit fix --force`、Expo major SDK update、native workflow変更は自動適用しない。GitHub ActionsとDependabotはbaselineをcommit・pushして初回実行を確認するまで「GitHub上で稼働済み」とは扱わない。

## DEC-050: AlembicとPython dependency lockを採用する

- 日付: 2026-09-14
- 状態: 採用
- 決定内容: PostgreSQL schema migrationにはAlembicを使用する。Python dependencyは`requirements.txt` / `requirements-dev.txt`を入力とし、uvで生成したruntime / development lockをDockerとCIへpipで導入する。Ruffとpytestをbackendのquality gateへ追加する。
- 決定理由: SQLAlchemyと同じmodel metadataを基準にschema変更をreview可能なrevisionへでき、2人の端末とCIで同じdependency versionを再現できるため。既存のDocker + pip起動方法を維持し、共同開発者の環境変更を最小限にする。
- 旧方針: DEC-008のrange指定requirementsだけをDockerで解決する暫定方針、およびmigration方式を未確定としていた状態。
- 根拠: Alembic、Ruff、pytest、FastAPI testingの公式資料、`backend/`、`docs/coding-readiness.md`。

現在のcircle / event modelはtechnical verificationであり、正式な初期migrationへ自動採用しない。この条件はDEC-054で満たし、`app_private`だけを作る初回revisionを追加した。prototypeの起動時`Base.metadata.create_all()`は技術検証に限定して残す。

## DEC-051: mobile画面遷移と通信状態の共通挙動を確定する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: 初期navigationをホーム、検索、お気に入り、マイページの4タブとし、サークル詳細をstack、manager / operator機能をマイページ配下の保護routeにする。300ミリ秒を超える初回取得はskeleton、再取得は正常dataを保持し、offlineではcacheをread-only表示する。重要な書込みはoffline queueから自動送信しない。
- 決定理由: iOS・Androidで同じ受入条件を持ち、通信断時の無限loading、空表示、二重送信、古い権限での操作を避けるため。
- 旧方針: 画面案はあったが、transition、loading / empty / error / offline、retry、timeoutの正式条件が未確定だった状態。
- 根拠: `docs/screen-flow.md`、Android offline-first / startup公式資料、Expo Router公式資料。

GETは対象errorだけ最大2回再試行し、非upload APIは10秒、画像uploadは60秒でtimeoutする。401、403、404、409、422、429、5xxのUI挙動も同文書を正とする。

## DEC-052: 必要最小限のprofileと安全なaccount recoveryへ変更する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: universityとschool yearは任意の自己申告とし、生年月日は初期収集しない。nickname・university・birth date一致からemailを表示する方式と、university・birth dateをpassword reset条件にする方式は採用せず、provider login、利用者が入力したemailへの共通応答reset、確認済みidentityを使うsupportに置き換える。
- 決定理由: 生年月日に初期機能上の必要目的がなく、自己申告profileはaccount所有を証明できないため。完全・masked emailの表示はaccount存在と個人情報を第三者へ漏らし得るため。
- 旧方針: FR-009 / FR-025 / FR-026とDEC-037に残っていた生年月日収集、3項目一致後のemail表示、3項目によるpassword reset、追加security gate未確定状態。
- 根拠: `docs/requirements.md`、`docs/authentication.md`、NIST SP 800-63B、OWASP Forgot Password、個人情報保護委員会Q&A。

passwordは15文字以上・64文字以上を許容し、組合せruleや定期変更を要求しない。reset linkはone-time・30分、存在有無は共通応答、reset後は全sessionを失効する。閲覧履歴は説明後の明示操作で開始し、最大20件または90日とする。

## DEC-053: `/api/v1`と共通API契約を採用する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: 正式APIを`/api/v1`、HTTPS / JSON、camelCase、UUID、UTC RFC 3339とする。正常response envelope、RFC 9457 Problem Details、既定20・最大50の署名付き不透明cursor、重要操作の24時間`Idempotency-Key`、楽観的競合検出を共通契約にする。
- 決定理由: mobile releaseは利用者の更新が遅れるため、error処理、pagination、再送、旧app互換をendpointごとに独自実装しないため。
- 旧方針: 現在のunversioned read APIを技術検証とし、version、response、error、pagination、idempotency、client生成を未確定としていた状態。
- 根拠: `docs/api-contract.md`、RFC 9457、RFC 9745、RFC 8594、FastAPI公式資料。

breaking changeは新major pathへ分け、旧majorは180日または直近30日active端末の95%移行までの長い方を維持する。OpenAPIを機械可読な一次情報とし、TypeScript clientを生成・Git管理する。

2026-09-23補足: owned domainが未確定の間、Problem Detailsのruntime `type`は`about:blank`を維持し、clientの主要machine-readable discriminatorはstable application `code`とする。`type`はstringのopaque metadataとして扱い、単独でbusiness logicを分岐しない。owned domain取得後、最初の外部配布・beta公開前に`https://<owned-apex-domain>/problems/<problem-slug>`へ移行する。slugはlowercase ASCII Englishのkebab-caseとし、version、HTTP status、provider名、`/api/v1/`、原則末尾slashを含めない。移行前に仮domain、example domain、Render / Supabase default domainを正式URIとして使用しない。

## DEC-054: `app_private`正式schemaと初回migrationを採用する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: 正式業務tableをSupabase Data APIへ公開しない`app_private` schemaへ置き、FastAPIだけを業務data境界とする。UUID、UTC日時、JPY整数、`TEXT + CHECK`、公開revisionと審査中revisionの分離を採用する。初回Alembic revisionは正式初期tableだけを作り、prototypeの`public.circles` / `public.events`を削除・移行しない。
- 決定理由: local PostgreSQLとSupabase PostgreSQLで同じmigrationを再現し、mobileからの直接書込み面を減らしながら、既存のread技術検証を破壊しないため。
- 旧方針: DEC-050でAlembicだけを採用し、data dictionaryと最初のrevisionを未確定としていた状態。
- 根拠: `docs/data-dictionary.md`、PostgreSQL 16 constraint / UUID公式資料、Supabase API hardening公式資料。

Supabase Authの`sub`と`accounts.id`を同じUUIDにするが、local DB再現性のため`auth.users`へDB FKを張らず、FastAPIが検証済みtokenとaccount状態を照合する。event、chat、notification、課金、user reviewは初回schemaへ入れない。

## DEC-055: 推薦順序と不正signal除外を確定する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: 閲覧1点、お気に入り5点に、任意の興味category 3点を追加する。閲覧は同一user・circleで30分に1回、最大20件または90日とし、自団体manager / operator、停止account、非公開・削除circleのsignalを公開人気から除外する。上位10件はscore、お気に入り数、公開日時、UUIDで安定sortし、11件目以降はuser・JST日付・filterによる決定的shuffleにする。
- 決定理由: 議事録の推薦意図を維持しつつ、連打による操作、DB都合の同点変動、毎回randomで比較できないUXを避けるため。
- 旧方針: 同点、重複click、random固定期間、履歴保持、異常操作を要確認としていた状態。
- 根拠: `docs/data-dictionary.md`、`docs/requirements.md`。

異常signalはrankingから一時除外し、利用者へは「最近見たカテゴリ」「興味」「人気」等の説明を表示する。将来の有料順位は自然順位へ混ぜず、広告表示と別decisionを必要とする。

### 2026-10-04 clarification（Human Decision）

上記の決定日（2026-09-15）と決定内容は維持し、新しいDEC番号は発行しない。「自団体manager / operator」signalの除外のうち、favorite集計の除外scopeとrole評価時点だけを次のとおり明確化する（Notion DEC-055・FR-002の2026-10-04 clarificationと同期）。

- 対象: 公開人気およびmost_favoritedのfavorite集計。
- Manager（Circle単位）: 対象Circleに対して現在activeなmanagerであるaccountの、当該Circleへのfavoriteだけを集計から除外する。
- Service operator（global）: 現在service operatorであるaccountのfavoriteは、対象Circleにかかわらず全Circleで集計から除外する。
- Role評価時点: manager / service operatorの判定は、favorite登録時点ではなく、ランキング集計時点の現在activeなroleで行う。
- 他Circleのmanager: 担当外のCircleへ行った通常のfavoriteは、service operator等の別除外条件に該当しない限り通常のfavoriteとして集計する。
- 変更しないもの: 推薦score、閲覧・favorite・興味の各点数、30分重複除外、top 10、決定的shuffle、不正signal除外原則、停止account・非公開circle・削除circleの除外。
- 決めないもの（未決）: 閲覧等favorite以外のsignalにおけるmanager / operatorの除外scope、filterの意味、view記録trigger、cold-startの順序、deletion_pending等のfavorite扱い、異常signalの閾値、most_favorited専用tie-break、ranking変動中のcursor挙動、favorite全0時の順序、account削除時のfavorite、most_favoritedのNFR分類。
- 2026-10-04追記（Notion DEC-055の追記と同期）: 上記「決めないもの」のうち、deletion_pending等のfavorite扱い、most_favorited専用tie-break、ranking変動中のcursor挙動、favorite全0時の順序、account削除時のfavoriteは、DEC-061（D1・D3・D4）で決定した。異常signalの閾値は未決のままで、DEC-061（D2）により、初回most_favorited capabilityでは不正検知を実装せず、Home recommendationのproduction-ready扱い前またはexternal beta / production release開始前の早い方より前に別Human Decisionで確定・実装する。閲覧等favorite以外のsignalにおけるmanager / operatorの除外scope、filterの意味、view記録trigger、cold-startの順序、most_favoritedのNFR分類は引き続き未決。本追記は上記A1 clarificationの内容を変更しない。
- 旧記述との関係: 上記favoriteについて、従前の「自団体manager / operator」を担当Circleだけの除外と読む解釈は採用しない。
- Human Decision日: 2026-10-04

## DEC-056: manager確認の証拠、期限、異議申立て、保持を確定する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: 公式確認可能、公開情報はあるが公式確認不可、非公開で既存managerあり、非公開の初回managerの4区分で確認強度を変える。団体存在と申請者権限を別判定し、controlled channelへのone-time challenge、既存manager招待、member 2名確認等を組み合わせる。完全資料から5営業日、追加情報14日、30日無応答で失効、異議申立て30日、回答10営業日とする。
- 決定理由: Google loginや公式掲載だけの低コスト自動承認を避けつつ、全申請へ重い身分証確認を要求せず、学生2名のチームが継続運用できるため。
- 旧方針: 初回手動確認・追加managerの運営最終承認までは決めたが、証拠種類、SLA、appeal、保持期限、複数確認条件が未確定だった状態。
- 根拠: `docs/authentication.md`、`docs/data-dictionary.md`、DEC-039～041。

学生証は標準要件にしない。証拠原本は判断・異議申立て終了から30日、絶対上限90日で削除し、判断metadataと監査は関係終了後365日保持する。非公開等の初回manager、最後のmanager解除、operator権限操作は別担当者確認を記録する。

## DEC-057: Sign in with AppleをiOS初期要件へ変更する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: 一般Google loginを提供するiOS版ではSign in with Appleも初期提供し、release gateとする。Android版はGoogleとemail/passwordを初期提供し、Apple loginを必須にしない。
- 決定理由: App Store Review Guideline 4.8は、primary accountのthird-party loginを提供するappへ同等のprivacy-preserving login optionを求める。本製品は大学発行accountを必須にしないため、教育機関accountの例外を前提にできない。
- 旧方針: DEC-033 / DEC-047でApple loginを将来候補・要確認とした状態。
- 根拠: Apple App Review Guidelines 4.8、`docs/authentication.md`。

Apple identityもAuthenticationだけを行い、circle manager権限は付与しない。private email relayを許容し、実emailの追加提出を強制しない。

## DEC-058: 初期非機能目標値を正式採用する

- 日付: 2026-09-15
- 状態: 採用
- 決定内容: iOS 16.4以上、Android 10 / API 29以上、cold start TTID p75 3.0秒、API GET p95 500ミリ秒、月間availability 99.5%、RPO 24時間、RTO 8時間、WCAG 2.2 AA相当、release時Critical / High脆弱性0件等を、測定条件と段階別gateを含めて正式採用する。
- 決定理由: 「速い」「安全」等の解釈差をなくし、2名規模でも測定・優先順位付けできる現実的な初期基準を置くため。
- 旧方針: DEC-036で旧数値をいったん未確定へ戻し、候補値としてreviewしていた状態。
- 根拠: `docs/non-functional-requirements.md`、Expo、Android、Apple、OWASP、Supabase公式資料。

月額上限額と有料planの契約は支払権限を持つ開発者の決定として残す。一般公開で99.5%と日次backupを満たせない場合は、要件を黙って下げず公開範囲を限定する。

## DEC-059: Pull Requestの標準merge方式をmerge commitとする

- 日付: 2026-09-17
- 状態: 採用
- 決定内容: 通常の製品開発は `branch -> Pull Request -> CI -> review -> human approval -> merge` の順で進め、`main`への直接pushを通常の開発フローにしない。Pull Requestは原則としてGitHubの `Create a merge commit` でmergeする。`Squash and merge` または `Rebase and merge` は対象Pull Requestごとの人間による明示承認を必要とする。CI成功やAI reviewだけではmergeせず、人間が `Files changed` と検証結果を確認して承認する。auto-mergeは標準運用にせず、特定のPull Requestまたは用途で採用する場合は、その都度人間の明示承認を必要とする。
- 決定理由: review済みcommitの境界とSHAを保持すると、意図の追跡、部分的な切り戻し、原因調査を行いやすい。小さく意味のあるcommitへ分割する本repositoryのbaseline運用とも整合し、人間の最終判断を自動化に置き換えないため。
- 旧方針: merge方式と最終承認条件をrepositoryの正式ルールとして明文化していなかった。
- 根拠: PR #1の人間reviewとmerge判断、GitHubのPull Request merge公式仕様、`AGENTS.md`、`CONTRIBUTING.md`、`docs/development-workflow.md`。

## DEC-060: 今後のcommitにGitHub noreply emailを使用する

- 日付: 2026-09-17
- 状態: 採用
- 決定内容: 今後のcommit author emailには、GitHub accountに対応するID-based noreply emailをrepository local Git設定で使用する。実際のaddressは追跡対象fileへ記載せず、共同開発者のglobal Git設定を変更しない。既存commitはemail変更だけを目的に書き換えない。
- 決定理由: GitHub上のauthor attributionを保ちながら、Public repositoryの新しいcommit metadataへ個人用email addressを公開しないため。repository local設定なら適用範囲が明確で、他projectや共同開発者へ影響せず、運用確認も容易である。既存履歴の書換えはcommit SHA、review、参照の安定性を損なうため行わない。
- 旧方針: 開発端末の通常email設定を継承し、repository単位のcommit email方針を定めていなかった。
- 根拠: GitHubのcommit email設定・email address公式仕様、`AGENTS.md`、`CONTRIBUTING.md`、`docs/development-workflow.md`。

## DEC-061: most_favoritedの集計対象・段階的不正対策・安定順序・pagination方針を確定する

- 日付: 2026-10-04
- 状態: 採用
- 決定内容: Human Decision（2026-10-04 JST）。D1〜D4を次のとおり決定する。既存のDEC-055（2026-09-15）と、その2026-10-04 clarification（A1: manager除外は対象Circle単位、service operator除外は全Circle、role判定は集計時点）は変更しない。本DecisionはA1に追加されるmost_favorited contractである。
- 決定理由: most_favorited backend capabilityの実装前に、集計対象・不正対策の段階・完全順序・pagination挙動の解釈差をなくすため。D1はschemaの挙動ではなくHumanが採用したproduct behaviorとして記録する。D2は未承認の閾値を正式仕様にしないため段階導入とし、release gateで実装漏れを防ぐ。D3は新しく公開されたCircleを同数時に優先する。
- 旧方針: deletion_pending等のfavorite扱い、異常signalの閾値、most_favorited専用tie-break、ranking変動中のcursor挙動、favorite全0時の順序、account削除時のfavoriteを未決としていた状態（DEC-055の2026-10-04 clarification）。
- 根拠: Notion DEC-061（意思決定ログ）、FR-002、FR-005、API設計、DEC-055（2026-10-04 clarificationを含む）。

### D1 Account lifecycleとfavorite集計

- 公開人気および`GET /api/v1/circles?sort=most_favorited`のfavorite集計では、favoriteの所有者が現在`active`なaccountであることをeligible条件とする。

| account状態 | favoriteの集計 |
| --- | --- |
| `active` | eligible（集計する） |
| `suspended` | excluded（集計しない） |
| `deletion_pending` | excluded（集計しない） |
| `deleted` | excluded（集計しない） |

- 削除処理が完了する前でも、accountが`deletion_pending`になった時点から、そのaccountのfavoriteを公開人気のsignalとして使用しない。
- accountをphysical deleteした場合、現行schemaの`ON DELETE CASCADE`によりfavoriteもphysical deleteする方式を、初期実装のproduct behaviorとして採用する。schemaの挙動を仕様とみなすのではなく、Human Decisionとして「physical delete + favorite delete」を採用したことを記録する。
- favorite ownerを匿名化してfavoriteだけを保持する方式は、初期実装では採用しない。
- A1の除外条件（対象Circleの現在activeなmanager、現在のservice operator）は、上記eligible条件に加えて引き続き別途適用する。他Circleのmanagerのfavoriteは、別の除外条件に該当しない限りeligibleである。

### D2 Fraud / abnormal favorite signalの段階導入

- DEC-055の「不正signalを公開人気から除外する」原則は維持する。削除も弱体化もしない。
- 初回のmost_favorited backend capabilityでは、fraud / abnormal favorite detectionを実装しない。
- repository文書に存在した候補値（favorite toggleが1日30回を超える場合、24時間のranking除外など）は、Human Approvedな正式閾値として採用しない。
- Release gate（OPEN）: 次のどちらか早い時点より前に、fraud exclusionの具体仕様を別Human Decisionとして確定し、実装する。
  - Home recommendationをproduction-readyとして完了扱いする前
  - external beta / production releaseを開始する前
- 別Human Decisionで最低限決める対象: 検知rule、閾値、観測window、event / data source、除外期間、解除条件、保存期間、query / write-pathの責任境界。本Decisionではこれらの具体値を決めない。

### D3 most_favoritedの完全順序

- 完全順序は`favorite_count DESC, published_at DESC NULLS LAST, id DESC`とする。favorite_countはeligible favorite count（D1とA1による）、idはcircle idである。
- favorite countが同数の場合は、新しく公開されたCircleを優先する。
- favorite countが全Circleで0の場合、結果は実質的に`published_at DESC NULLS LAST, id DESC`となり、既存の`newest`と同じtie-break方向になる。
- この順序はcursor paginationにも使用する。
- この順序は`GET /api/v1/circles?sort=most_favorited`のCircle一覧専用である。FR-002のHome推薦の上位10件のtie-break（score、お気に入り数、公開日時、UUID）は変更せず、両者を同一のsort contractとして扱わない。
- favoriteCountをAPI response fieldとして公開するかは本Decisionで決めない（H10、未決）。

### D4 Mutable rankingのpagination

- most_favoritedでは、初期実装としてlive keyset paginationを採用する。
- cursorは少なくとも`favoriteCount`、`publishedAt`、`circleId`をsort keyとして含む。既存のcursor contract（opaque、signed、sort bound、filter bound、24時間期限）は維持する。
- snapshot rankingは保証しない。page取得の間にfavorite countが変動した場合、順位移動によるskipまたはduplicateが起こりうることを初期contractとして許容する。
- refresh / 明示的な再読み込み時は、既存cursorを破棄して先頭から再取得する。
- 初期実装では、frozen ranking snapshot、ranking version、ranking変動によるcursor invalidationは採用しない。
- cursorが`favoriteCount`を内部のsort keyとして含むことは、`favoriteCount`をAPI response fieldとして公開することを意味しない。

### 本Decisionで決めないもの（未決）

推薦shuffleにおけるfilterの意味、view記録のtrigger、cold-startの順序制御、将来のrolling-window集計、favoriteCountのAPI response公開（H10）、cache / preaggregationのfreshness、most_favoritedのNFR分類（GET p95 500ミリ秒／検索・書込みp95 800ミリ秒のどちらか）、fraud検知の具体rule・閾値（D2のrelease gateで別途決定）、閲覧signalに対するmanager / operatorの除外scope、Home推薦の上位10件のtie-break（FR-002）。本Decisionの順序はCircle一覧の`sort=most_favorited`に適用する。

## DEC-062: サークル評価項目（FR-017）を5項目のrating + 男女比カテゴリに確定する

- 日付: 2026-10-06
- 状態: 採用（Notion意思決定ログ上のステータスは、同DBに「採用」optionがないため既存の完了系option「決定」である）
- 決定内容: Human Decision（2026-10-06 JST、承認者: 一朗、Human Approved: YES）。サークルの評価項目は、5項目のratingと男女比categoryとする。決定するのはratingの保持・表示仕様と男女比のcategory仕様だけであり、5 ratingの検索filter / sort / rankingへの利用は決めない。
- 決定理由: FR-017（8項目）、FR-004および議事録の検索節（6項目）、current repository（5 rating + 男女比category）の3者が不一致だったため、保持・表示仕様を1つに確定する。主観性の高い項目と既存tagと重複する項目を除外し、男女比は段階評価ではなくcategorical valueとして扱う。検索・並び替え・rankingは影響範囲が別であるため本Decisionに混ぜず、別Human Decisionとして分離する。
- 旧方針: Notion FR-017は8項目（飲み会頻度、賑やかさ、仲の良さ、初心者歓迎度、本気度、出席自由度、ガクチカ度、男女比）、Notion FR-004と議事録の検索節は6項目を5段階の検索条件として扱っていた。`docs/requirements.md`は5 ratingを「検索条件として扱う」と記載していた。これらはDEC-062で置換する。
- 根拠: Notion DEC-062（意思決定ログ）、Notion FR-017、Notion FR-004、第1回要件定義議事録（過去記述への`[過去]`置換注記）。本repositoryへの同期は新しいHuman Decisionではない。

### Background / Conflict

- 議事録は雰囲気・特徴を「5段階評価で表現する」とした。評価の主体、尺度、未回答、更新方法はFR-017・FR-004の「対象外・要確認」として未確定だった。
- 本Decision前は、評価項目の定義がNotion FR-017（8項目）、Notion FR-004・議事録の検索節（6項目）、current repository（5 rating + 男女比category）の3か所で一致していなかった。
- W4 Public Circle Sliceは公開read範囲を部分実装済みである。

### 採用するrating（5項目）

1. 飲み会頻度（`drinking_frequency_rating`）
2. 賑やかさ（`liveliness_rating`）
3. 本気度（`commitment_rating`）
4. 出席自由度（`attendance_flexibility_rating`）
5. ガクチカにつながる度（`career_opportunity_rating`）

- 団体による自己申告とする。利用者評価や平均ではない。
- integer 1〜5とする。
- `null`は未回答を表す。`null`を0や3等で補完しない。
- ratingに非公開状態は設けない。

### 男女比はcategorical value

- 男女比はratingではなくcategorical valueとし、`gender_balance_code`は`women_majority`、`balanced`、`men_majority`、`mixed_or_other`、`not_disclosed`のいずれかとする。
- 男女比のcategorical filter化はFR-004に反映された。具体仕様（選択UI、複数選択、`null`と`not_disclosed`の検索上の扱い）は別Human Decisionとする。
- 個人単位のgender情報、男女別人数、割合推定値は収集・保存・表示しない。割合の閾値は決めない。

### nullとnot_disclosedの意味

| 値 | 意味 |
| --- | --- |
| rating `null` | 団体が未回答 |
| `gender_balance_code` `null` | 団体が未回答 |
| `gender_balance_code` = `not_disclosed` | 団体が明示的に非公開を選択した（男女比category専用の値） |
| `gender_balance_code` = `mixed_or_other` | 回答済みのその他・多様な構成 |

`null`と`not_disclosed`は必ず区別し、相互変換しない。`null`を`not_disclosed`へ補完せず、`not_disclosed`を`null`へ変換しない。

### 初期ratingから除外した項目

| 項目 | 除外理由 |
| --- | --- |
| 仲の良さ | 主観性が高く、安定した評価基準を定義しにくい |
| 初心者歓迎度 | 既存の「初心者歓迎」tagと意味が重複する |

再導入するかどうかは本Decisionでは決めない。

### 検索への利用の境界

- 男女比（`gender_balance_code`）: categorical filterとして扱う。
- 5 rating: 検索filter、検索sort、rankingへの利用は**UNRESOLVED**とし、別Human Decisionで決める。`docs/requirements.md`を含む正式文書で、5 ratingを検索条件として確定済みと扱わない。
- [過去] 本Decisionが未決として分離した、男女比categorical filterの具体仕様と5 ratingの検索利用は、DEC-063（2026-10-07）でS5 MVPについて確定した。本Decisionの当時の記述として保持する。

### 既存実装への影響

- W4 Public Circle Sliceはrollbackしない。W4は`COMPLETE`（public read partial implementation）を維持し、FR-017全体は`PARTIAL`を維持する。DEC-062の成立はFR-017全体の完了ではない。
- Notion側の確認時点で、current repositoryはHuman確認済みの範囲で既に5 rating + 男女比category構成である。本Decisionのrepository同期はdocsだけを更新し、code・DB schema・OpenAPI・mobileは変更しない。

### 本Decisionで決めないもの（未決）

5 ratingの検索filter・sort・ranking利用と方式（UNRESOLVED）、男女比categorical filterの具体仕様、ratingの各段階の意味とUI最終文言、manager editとAPI write、実データの投入方法、男女比の割合閾値、ratingの非公開状態、除外項目（仲の良さ・初心者歓迎度）の再導入可否。

## DEC-063: S5検索のrating除外・男女比filter公開範囲・離散filter UIを確定する

- 日付: 2026-10-07
- 状態: 採用（Notion意思決定ログ上のステータスは、同DBに「採用」optionがないため既存の完了系option「決定」である。DEC-062と同じ扱い）
- 決定内容: Human Decision（2026-10-07、承認者: 一朗、Human Approved: YES）。S5検索について、(D1) 5 ratingをS5 MVPのsearch filter / sort / rankingに使わない、(D2) 男女比filterのSearch UI選択肢を回答済み4 categoryに限る、(D3) 合宿・規模・活動頻度のSearch UIを離散値のchip複数選択にする、の3点を確定する。
- 決定理由: rating尺度の具体的意味はprovisional / non-normativeであり、現時点でfilter方式を固定すると将来の尺度確定時にAPI / UI / data semanticsの再設計が発生し得る。回答済み4 categoryと離散値filterは既存backendのfilter contractでそのまま利用できる。
- 旧方針: DEC-062は5 ratingの検索filter / sort / ranking利用を**UNRESOLVED**とし、男女比categorical filterの具体仕様（選択UI、複数選択、`null`と`not_disclosed`の扱い）を別Human Decisionとしていた。第1回要件定義議事録は合宿・規模・活動頻度をレンジスライダーとしていた。これらのS5 MVPにおける扱いはDEC-063で置換する。DEC-062・議事録の当時の記述は履歴として保持する。
- 根拠: Notion DEC-063（意思決定ログ）、Notion FR-004、Notion FR-017（本文変更なし。関連Decision relationのみ追加）、第1回要件定義議事録（`[過去]`注記のみ追加）。本repositoryへの同期は新しいHuman Decisionではない。

### Background

- DEC-062で、5 rating field set、integer 1～5、`null`の意味、団体による自己申告、男女比categoryまでは決定済みだった。
- 次の3点は未決だった。
  - 5 ratingのsearch / filter / sort / ranking利用
  - 男女比categorical filterの具体仕様
  - 合宿・規模・活動頻度のUI形式
- FR-004の監査（Human提供の監査結果）で次を確認済みである。
  - backendには`genderBalanceCode` filterが既に存在する。
  - same-filter OR / different-filter ANDは既存API contractである。
  - 5 rating filterはbackend・mobileとも未実装である。
  - rating尺度はprovisional / non-normativeである。
  - 合宿・規模・活動頻度はbackend側に離散値filterが既に存在する。

### D1: 5 ratingのS5検索利用（HD-S1 = A）

- S5 MVPでは、5 rating（飲み会頻度、賑やかさ、本気度、出席自由度、ガクチカにつながる度）をsearch filter、sort、rankingに使わない。
- ratingは次までとする。
  - 保持
  - Circle Detailでの表示
- rating各段階の具体的尺度とUI最終文言を別Human Decisionで確定した後、検索利用を再検討する。
- 本Decisionは、rating fieldの削除、rating表示の削除、W4 rollbackを意味しない。

### D2: 男女比filter（HD-S2 = C）

- 男女比はcategorical filterとして提供する。
- Search UIで選択できるのは、回答済みの次の4 categoryだけである。

| 値 | UI表示（相当。最終文言は未確定） |
| --- | --- |
| `women_majority` | 女性が多い |
| `balanced` | おおむね均等 |
| `men_majority` | 男性が多い |
| `mixed_or_other` | 多様・その他 |

- UI表示は「相当」であり、最終表示文言は既存仕様との整合を確認して別途確定する。DEC-062のbalancedの意味記述は「均衡している」であり、上表の「おおむね均等」とは表記が異なる。この差は整合確認の対象であり、本Decisionでは統一しない。
- Search UIのfilter optionに出さない値: `not_disclosed`、`null`。
- `not_disclosed`をenum・API・schemaから削除しない。`null`と`not_disclosed`を統合しない。DEC-062のsemantics（`null` = 団体が未回答、`not_disclosed` = 団体が明示的に非公開を選択、`mixed_or_other` = 回答済みのその他・多様な構成）は変更しない。
- filter未指定時は、`women_majority`、`balanced`、`men_majority`、`mixed_or_other`、`not_disclosed`、`null`のすべてを通常どおり検索対象に含める。`null`と`not_disclosed`のCircleを除外しない。
- filter指定時だけ、選択した回答済みcategoryへ絞る。
- 本Decisionが定めるのはproduct UIの選択肢の公開範囲（UI exposure）である。backend APIが`genderBalanceCode`として受理する値（API capability）は変更しない。`not_disclosed`をAPIが受理できることは、UIに出さないことと矛盾しない。

### D3: 合宿・規模・活動頻度のUI（HD-S3 = A）

- 次のSearch UIは、レンジスライダーではなく離散値のchip複数選択とする。
  - `campFrequencyCode`
  - `memberCountBand`
  - `activityFrequencyCode`
- レンジスライダーはS5 MVPでは採用しない。将来検討する場合は、bandとの対応規則を含めて別Human Decisionとする。
- 複数選択の意味は既存API contractどおり、same-filter OR / different-filter ANDとする。backendの既存離散値filter contractは変更せず、新しいfilter semanticsは作らない。

### Rationale

- D1: rating尺度の具体的意味はprovisional / non-normativeで、2・4等の意味も正式確定していない。現時点でfilter方式を固定すると、将来の尺度確定時にAPI / UI / data semanticsの再設計が発生し得るため、MVP検索から外す。
- D2: 回答済み4 categoryは既存backendの`genderBalanceCode` filterでそのまま利用できる。`null`検索には新API contractが必要になる。`not_disclosed`は団体が非公開を選んだ状態であり、それ自体を利用者向け検索軸にしないが、通常検索からは除外しない。
- D3: backendは既に離散値を受け取る。chip複数選択なら既存のOR / AND contractをそのまま使える。レンジスライダーではbandとの対応規則という追加仕様が必要になるため、S5 MVPでは採用しない。

### Existing Contract Not Re-Decided

次は既存の正式契約であり、本Decisionでは新しく決めていない。`docs/api-contract.md`を変更していない。

- same-filter: OR / different-filter: AND（`docs/api-contract.md`）
- cursor: normalized filter + sort bound、signed、opaque、24時間
- pagination: 既存API contractを維持
- `genderBalanceCode`: backend capability既存
- DEC-062: 5 rating + 男女比category contract（保持・表示）

### S5 Status

- 本Decisionで解消するHuman Decision: HD-S1、HD-S2、HD-S3。
- S5_SEARCH_ENTRY_GATE = **READY_WITH_SCOPE_LIMIT**を維持する。本Decisionだけを理由にS5全体をCOMPLETE / READY_ALLとしない。

### Out of Scope / Follow-up（本Decisionでは決めない）

- rating各段階の正式尺度、rating UI最終文言、ratingの将来のfilter方式、rating sort / rankingの将来仕様
- 男女比の割合閾値
- manager edit、API write、実データ投入
- S5に残る未決事項（FR-004）
  - area structured filter（都道府県・市区町村・沿線・駅）とarea filter API
  - annual cost filterとannual cost filter API
  - tag master endpoint / vocabulary
  - timeBand all_day / irregular semantics
  - [過去] 上記4項目の仕様方針は、DEC-066（2026-10-13）で確定した。DEC-063の当時の記述として保持する。現在有効な仕様はDEC-066と`docs/search-s5-spec.md`を参照する
- 男女比UIの最終表示文言と、DEC-062のbalanced意味記述との整合確認
- 5 ratingの尺度・UI最終文言を確定した後の検索利用の再検討
- personalized Home、recommendation、favorite / view、fraud、release NFR、media、auth、monetization

## DEC-065: Cloudflare security-audit skillをClaude Codeに導入する

- 日付: 2026-10-11
- 状態: 採用
- 決定内容: Cloudflare公式のsecurity-audit skill（https://github.com/cloudflare/security-audit-skill 、MIT）を無改変で `.claude/skills/security-audit/` に同梱し、ローカル・クラウドどちらのClaude Codeでも本repositoryを開けば使える状態にする。取得元commitと更新手順は同ディレクトリの `UPSTREAM.md` に記録する。vendored codeはルートESLintの対象外とする。あわせて、開発者のMacのuser-level（`~/.claude/skills/`）にも導入する。audit結果（脆弱性の詳細）は公開repositoryのcommit・Pull Request・Issueに載せず、本番・共有環境（Supabase / Render等）へのprobeは行わない。
- 決定理由: 脆弱性によるサイバー攻撃被害を防ぐため、実装の各段階でsource-firstのsecurity auditを繰り返し実行できるようにする。repositoryに同梱するとクラウドセッションでもcloneだけで読み込まれ、versionをPull Requestで管理できる。同梱scriptはNode標準moduleだけを使い外部送信がないことを確認した。本repositoryは公開のため、未修正の脆弱性情報を公開しない運用を併せて定める。
- 旧方針: Claude Code用のsecurity audit手順・skillを定めていなかった。
- 根拠: 一朗の依頼と承認（2026-10-11、Claude Projects thread）、PR #38、upstream README・LICENSE。

## DEC-066: S5検索のエリア段階実装・年間費用・通常タグ検索・活動時間帯の仕様を確定する

- 日付: 2026-10-13
- 状態: 採用（Notion意思決定ログ上のステータスは、同DBに「採用」optionがないため既存の完了系option「決定」である。DEC-062〜DEC-065と同じ扱い）
- 決定内容: Human Decision（2026-10-13、承認者: 一朗、ゆうすけ、Human Approved: YES）。HD-2（年間費用）とHD-4（活動時間帯）は先行して一朗が承認済み、HD-1（エリア）とHD-3（タグ）はゆうすけとの協議を経て2026-10-13に正式承認された。次の4領域を確定する。
  - (D1) エリア検索は都道府県・市区町村を先行実装し、沿線・駅を後続段階で実装する（削除ではない）
  - (D2) 年間費用は団体の自己申告による入会初年度の標準的な年間費用とし、検索方式はcontainment、UIは範囲スライダー
  - (D3) 初期は通常タグ検索（7語彙）とし、人気タグの特別扱いは初期実装しない
  - (D4) `TimeBand`の既存値を維持し、`all_day` / `irregular`の検索意味論と、曜日×時間帯の同一activity schedule判定を固定する
- 決定理由: 沿線・駅は路線データ・駅と路線の対応・駅名正規化・外部データ導入・API/UI開発が別途必要なため、要件を削除せず実装順序を分ける。年間費用はcontainmentにより、利用者の予算内に確実に収まるサークルだけを返す。初期のタグ語彙は7種類で一覧から全件選択でき、人気の定義・実データ・運営の選定基準が未整備のため、人気タグの特別扱いは見送る。`TimeBand`の既存enumを変えずに検索上の意味を固定し、誤一致を防ぐ。
- 旧方針: FR-004と第1回要件定義議事録は、エリア4項目（都道府県・市区町村・沿線・駅）、年間費用（0円〜20,000円以上）、人気ハッシュタグ、活動時間帯を定め、DEC-063はこれらをS5のFollow-upとして残していた。人気ハッシュタグは初期リリースでは通常タグ検索に置き換わる。議事録・FR-004の当時の記述は履歴として保持する。
- 根拠: Notion DEC-066（意思決定ログ）、Notion FR-004（完成条件・対象外 / 要確認を更新）、第1回要件定義議事録（変更注記のみ追加）。本repositoryへの同期は新しいHuman Decisionではない。

### Existing Decisions Not Changed

- DEC-062: 5 ratingの保持仕様、男女比category、`null`と`not_disclosed`の区別
- DEC-063: S5 MVPで5 ratingを検索filter / sort / rankingに使わない。男女比Search UIは回答済み4 categoryのみ。`not_disclosed`と`null`はfilter未指定時に除外しない。`campFrequencyCode` / `memberCountBand` / `activityFrequencyCode`は離散値chip複数選択。同一filter OR、異なるfilter AND。W4 COMPLETEに変更なし。FR-017 PARTIALを維持
- API Contract: `/api/v1`、camelCase、cursor pagination、filter / sort binding、HMAC署名cursor、24時間のcursor期限、Problem Details、正規化したfilterに基づくcursor binding

### D1: エリア検索（HD-1）

- 実装範囲: 初期段階は都道府県・市区町村、後続段階は沿線・駅。沿線・駅は削除した要件ではなく、実装を後続段階へ移す要件である。
- 同一filter内はOR、異なるfilter間はAND。
- 都道府県と市区町村は、同一の活動場所レコードで一致を確認する。別々の活動場所レコードの値を組み合わせて誤一致させない。
- オンラインのみの活動場所は地理的filterに一致させない。ただし地理的filter未指定時に除外しない。
- 完了状態: 都道府県・市区町村の実装だけで、元のエリア検索Must要件をCOMPLETEにしない。沿線・駅が実装されるまでは元要件に対してPARTIALである。
- 未決: 後続の具体的な開発日、リリース日、鉄道マスターの提供元、ライセンス、費用。推測で設定しない。

### D2: 年間費用（HD-2）

- 定義: 団体が自己申告する「入会初年度の標準的な年間費用」。通常の活動参加に必要な費用を対象とし、必須の入会費・会費等を含め、任意イベント等の費用を除く。詳細費用項目からの自動合算は行わない。
- データの意味: 確定額（下限と上限が同額）、金額範囲（下限と上限が異なる）、未回答（0円とは区別）、上限不明（下限は分かるが上限を保証できない）、0円（費用がかからないと団体が回答）。
- 検索方式: containment。サークルの年間費用範囲全体が、利用者の指定予算範囲内に収まる場合だけ一致する。例: 予算0〜10,000円のとき、5,000〜8,000円は一致、5,000〜30,000円は不一致、上限不明は有限予算には不一致、未回答は0円として扱わない。
- UI: 0円〜20,000円以上を扱う範囲スライダー。「20,000円以上」の上端は単なる20,000円の固定上限ではない。DEC-063のレンジスライダー不採用は、合宿・規模・活動頻度の3 filterだけに適用し、年間費用のスライダーは不採用にしない。
- 設計課題（本Decisionでは決めない）: 既存の`circle_revisions.annual_cost_min_yen` / `annual_cost_max_yen`はともにnullableである。既存の費用明細`circle_costs.amount_max_yen`のNULLには別の意味が存在し得る。既存の費用明細のNULL意味論は変更しない。年間summaryの意味との違いは設計課題として残す。

### D3: タグ検索（HD-3）

- 初期の通常タグ（7種類）: 初心者歓迎、留学生歓迎、兼サーOK、途中入部歓迎、友達作り、少人数、大会あり。複数選択でき、同一filter内はOR、異なるfilter間はAND。
- 選択肢はモバイルにUUIDをハードコードせず、公開タグ一覧APIを設計・提供する。有効なタグを`display_order`順に提示し、非アクティブなタグは表示しない。既存の`tagId` filterを利用する方向とする。endpoint名、response形式、seed方法、非アクティブタグと既存revisionの関係は、既存API契約・DB設計を調べて実装段階で定める。
- 人気タグ: 初期実装では、運営指定の人気タグの特別管理、人気タグ専用の検索UI、人気度による特別なランキング、人気判定のための新規集計を行わない。タグ検索自体の取りやめではない。
- タグマスターと、Circle側のfeatured tag（サークルが自分のページでfeaturedにするタグ）を混同しない。運営者が全体の人気タグとして指定する機能とは別概念である。
- 要件定義書との差分: FR-004の「人気ハッシュタグ」は、初期リリースでは通常タグ検索に置き換え、人気タグの特別扱いは初期スコープから除外する。再導入の時期は未決。人気タグ機能を提供しないまま、元の「人気タグ」要件をCOMPLETEにしない。

### D4: 活動時間帯（HD-4）

- `TimeBand`の既存値（`morning`、`daytime`、`evening`、`night`、`all_day`、`irregular`）を維持する。`afternoon`等のenum値を追加しない。
- `all_day`の活動枠は、午前・昼・夕方・夜の各時間帯検索に一致する。
- `irregular`は通常の4つの時間帯検索に一致しない。ただし時間帯filter未指定時に、`irregular`のサークルを除外しない。
- 曜日と時間帯が同時に指定された場合は、同一のactivity scheduleレコードで条件を確認する。例: 「月曜日・朝」と「火曜日・夜」の予定を持つサークルは、「月曜日 かつ 夜」の検索に一致しない。`all_day`と曜日の組合せでも同じ原則とする。

### 現在の実装状態との関係（事実の記録。本Decisionと本repositoryの同期は実装を行わない）

- [過去] 公開Circle一覧filter（`backend/circles/repository.py`）は、`weekday`と`timeBand`を独立した存在判定で評価しており、D4の同一activity scheduleレコード判定を満たしていない。`all_day`の各時間帯への展開もない。D4の実装には別のimplementation PRが必要である。
  - 【2026-10-18 追記】D4実装PRで、`weekday`と`timeBand`を公開revisionの同一`activity_schedules`レコードに対する1つの存在判定へ変更し、通常4時間帯の指定で`all_day`も一致させた（`all_day` / `irregular`の単独指定は明示一致のまま）。API parameter・enum・response・cursor仕様は変更していない。本追記は実装事実の記録であり、D4の決定内容は変更しない。mobileのUIとS5の他領域は未実装である。
- 年間費用filter、都道府県・市区町村の構造化filter、公開タグ一覧APIは存在しない。`tagId` filterは存在する。
- `tags`テーブルには、初回migration（revision `20260915_0001`）で`is_active`列（BOOLEAN、NOT NULL、server default true）が定義済みである。ただしbackendのORM（`backend/app_private/models.py`の`Tag`）には未マッピングで、API・mobileはこの列を参照していない。実DBへの適用状態は未確認である。（事実訂正: 以前の記述「active / inactiveを表す列がない」は誤記だった。DEC-068で指摘し、Notion DEC-066の同記述も訂正済み）

### S5 Status

- 本Decisionで解消するHuman Decision: HD-1、HD-2、HD-3、HD-4（`S5_DECISIONS = HUMAN_APPROVED`）。
- `S5_SEARCH_ENTRY_GATE = READY_WITH_SCOPE_LIMIT`を維持する。`S5_IMPLEMENTATION = NOT_COMPLETE`であり、S5全体のCOMPLETE / READY_ALLとしない。
- 共通仕様は`docs/search-s5-spec.md`を参照する。

### Out of Scope / 未決（本Decisionでは決めない）

- 沿線・駅の開発日、リリース日、鉄道マスターの提供元、ライセンス、費用。エリアfilterのAPI parameter名、endpoint、DB schema
- 年間費用の上端（20,000円以上）を超える値の扱い、上限不明・未回答データと無制限予算との一致条件、入力・表示・NULLのDB詳細
- 公開タグ一覧APIのendpoint名、response形式、seed方法、非アクティブタグと既存revisionの関係。人気タグを再導入する時期と方式
- FR-005の「0件のときの人気タグへの導線」とD3の関係（未確認）
- [過去] 上記のうち、FR-005の0件時導線との関係はDEC-067（2026-10-15）で、年間費用の上端の意味・上限不明 / 未回答と無制限予算の一致条件、非アクティブタグと既存revisionの関係、市区町村filterの選択粒度（政令指定都市・東京都特別区）はDEC-068（2026-10-18）で決定した。DEC-066の当時の記述として保持する。現在の未決は`docs/search-s5-spec.md` 8節を参照する

## DEC-067: FR-005の検索結果0件時UXを、通常タグによる再検索導線に確定する

- 日付: 2026-10-15
- 状態: 採用（Notion意思決定ログ上のステータスは、同DBに「採用」optionがないため既存の完了系option「決定」である。DEC-062〜DEC-066と同じ扱い）
- 決定内容: Human Decision（2026-10-15、承認者: 一朗、Human Approved: YES）。FR-005の検索結果0件時UXについて、案A「通常タグによる再検索導線」を採用する。
  - (D1) 0件表示は通信成功で該当なしの場合に限る。通信失敗・未取得・権限不足は0件として表示しない。検索条件なし・公開サークル0件の画面は新しく定めず既存仕様を維持する
  - (D2) 0件画面に「検索条件を見直す」「検索条件をすべて解除」を設ける。「検索条件を見直す」の実装方式は後続の実装PRで決める
  - (D3) 見出し「タグから探し直す」で通常タグ（DEC-066 D3の初期語彙7種類）を提示し、選択前に「選択すると現在の条件を解除し、そのタグだけで検索します」と説明する。選択時はキーワードとすべての絞り込み条件を解除して選択タグだけで再検索し、並び順は維持する。導線から選べるのは1回の操作につき1つのタグで、追加選択は通常のタグfilterで行う。「人気タグ」という表現は使わない
  - (D4) 公開タグ一覧APIが利用できない・取得に失敗した場合は、タグ導線のみ表示せず、見直し・解除は使える。API未実装の期間は現行の0件画面を暫定的に利用するが、D2〜D5が実装済みであることを意味せず、タグ導線を実装完了扱いにしない
  - (D5) タグによる置換後に、直前の検索条件（キーワード、各filter、並び順）へ戻す操作を提供する。アプリ内の一時状態で管理し、サーバー保存や新しい個人情報の収集は行わない。復元可能期間とUIの具体設計は実装時に提案する
- 決定理由: タグfilterはキーワードおよびほかのfilterとAND結合される。既存のタグが選択されている場合は、同一filter内のORによって別のタグを追加すると結果が広がる可能性がある。一方、ほかの絞り込み条件やキーワードが残っている場合は、それらとのAND条件によって0件が解消しない可能性がある。そのため、タグ選択時はキーワードとすべての絞り込み条件を解除し、選択したタグだけで検索する。この置換は利用者の条件を失う操作なので、選択前の説明と直前条件へ戻す操作を設ける。人気の定義・実データ・運営の選定基準が未整備のため、人気タグ導線は設けない（DEC-066 D3）。
- 旧方針: FR-005は「0件の場合は条件を減らす案内と人気タグへの導線を表示する」と定めていた。DEC-066 D3が人気タグの特別扱いを初期スコープから除外したため、この導線との関係は未確認だった。FR-005と第1回要件定義議事録の当時の記述は履歴として保持する。
- 根拠: Notion DEC-067（意思決定ログ）、Notion FR-005（完成条件・対象外 / 要確認を更新）、Notion FR-004（相互参照の注記のみ）、第1回要件定義議事録（変更注記のみ追加）。本repositoryへの同期は新しいHuman Decisionではない。

### Existing Decisions Not Changed

- DEC-066 D3: 通常タグ検索（7語彙、同一filter内OR・異なるfilter間AND）、公開タグ一覧API、人気タグの特別管理・専用検索UI・人気度ランキング・新規集計を初期実装しないこと、再導入時期が未決であること
- DEC-062、DEC-063、DEC-066のその他の項目（D1・D2・D4）
- DEC-061: `sort=most_favorited`の順序・pagination方針
- API Contract（`/api/v1`、filter集合、cursor binding、Problem Details）

### 実装状態の区分（事実の記録。本Decisionは実装を行わない）

- 仕様上の初期スコープ（承認済み。実装済みを意味しない）: D1〜D5の全項目
- 暫定的に利用する現行画面（公開タグ一覧API未実装の期間）: 現行mobileの検索画面は、条件ありの0件で「条件に合うサークルが見つかりません」と、キーワードと現行の全filterを解除する「検索条件を解除」を表示する。この条件解除と、0件と通信エラーの分岐（loading → error → empty）は実装済みである。ただしD2〜D5を満たすものではなく、暫定的に利用するだけである
- 未実装部分:
  - 「検索条件を見直す」という独立した操作（D2）と、名称「検索条件をすべて解除」への変更（現行ラベルは「検索条件を解除」）
  - 「タグから探し直す」導線と選択前の説明文（D3）
  - 公開タグ一覧API（未実装）。`tags`テーブルには初回migration（revision `20260915_0001`）で`is_active`列（BOOLEAN、NOT NULL、server default true）が定義済みだが、backendのORM（`Tag`）には未マッピングで、API・mobileは参照していない。実DBへの適用状態は未確認（事実訂正: 以前の記述「active / inactiveを表す列がない」は誤記だった。DEC-068で指摘し、Notion DEC-067の同記述も訂正済み）
  - mobileのタグ検索。API query型（`ListCirclesQuery`）と`CircleListFilters`は、生成OpenAPI型の既存`tagId` filterに対応している（backendの`tagId` filterも存在する）。ただし、検索画面（`SearchScreen`）は`tagId`を検索条件に設定・送信する処理とタグ選択UIを実装していない
  - タグ一覧APIが使えない場合の分岐（D4）
  - 直前の検索条件へ戻す操作（D5）

### Status

- 本Decisionで解消するもの: FR-005の「0件時の人気タグ導線」とDEC-066 D3の関係
- FR-005の0件時の完成条件は、公開タグ一覧APIとタグ導線が実装されるまでPARTIAL。FR-005全体、S5全体をCOMPLETE / READY_ALLとしない
- `S5_SEARCH_ENTRY_GATE = READY_WITH_SCOPE_LIMIT`、`S5_IMPLEMENTATION = NOT_COMPLETE`を維持する

### Out of Scope / 未決（本Decisionでは決めない）

- 公開タグ一覧APIのendpoint名、response形式、seed方法、非アクティブタグと既存revisionの関係（DEC-066で未決のまま）
  - [過去] 非アクティブタグと既存revisionの関係はDEC-068 H5（2026-10-18）で決定した。DEC-067の当時の記述として保持する。endpoint名、response形式、seed方法は引き続き未決
- 「検索条件を見直す」の具体的な実装方式。直前条件へ戻す操作のUIと復元可能期間
- 見出し・説明文・ボタンの最終文言のアクセシビリティ確認（VoiceOver / TalkBack実操作は未確認）
- タグ置換後も0件だった場合の画面。検索条件なし・公開サークル0件の画面の新しいUX
- タグごとの該当件数の表示（新APIが必要で未承認。行わない）
- 人気タグの再導入時期と方式（DEC-066で未決のまま）

## DEC-068: S5検索の残課題：年間費用上端・無制限予算・非アクティブタグ・行政区粒度を確定

- 日付: 2026-10-18
- 状態: 採用（Notion意思決定ログ上のステータスは、同DBに「採用」optionがないため既存の完了系option「決定」である。DEC-062〜DEC-067と同じ扱い）
- 決定内容: Human Decision（2026-10-18、Human Approved: YES。Notion DEC-068の記載では、承認者は承認時のチャットのユーザー本人）。Claudeの技術設計提案とCodexの独立レビューを確認したうえで、推奨案H1・H2・H5・H7を一括承認した。DEC-066・DEC-067の既存承認を維持し、未決部分だけを補完する。
  - (H1) 年間費用の範囲スライダー上端「20,000円以上」は予算上限なしを意味し、有限上限20,000円として扱わない。サークルの実額は20,000円で切り捨てない
  - (H2) 費用filterを指定し予算上限なしの場合、下限既知・上限不明のサークルは、既知下限が利用者の予算下限以上なら一致する。未回答は不一致。有限上限では上限不明は不一致。費用filter無指定なら、未回答・上限不明を費用条件だけで除外しない
  - (H5) 通常タグの非アクティブ化は、新規選択肢から除外する意味とする（R1）。既存の公開revisionのタグ表示、既存`tagId`による検索、タグ名キーワード検索は維持する。モデレーション目的の公開抑制は別仕様とする
  - (H7) 初期検索の選択粒度は、政令指定都市は市単位（行政区単位では検索させない）、東京都23特別区は各区単位とする。後続の行政区検索に備え、元の区情報・コードを失わないデータ設計とする。沿線・駅は後続段階
- 決定理由: H1は、上端20,000円を固定上限と誤認させず、年会費の実額も切り捨てないため。H2は、有限予算のcontainmentと上限なしの予算を区別し、未回答を0円扱いしないため。H5は、既存revisionと保存済み検索の意味を保ち、非アクティブタグの新規選択だけを止めるため。H7は、初期のマスター・UI開発負担を抑えつつ、東京23特別区の粒度と、後続での政令指定都市の行政区対応の余地を維持するため。
- 不採用の選択肢: H1の20,000円超の有限値を別入力する案。H2の上限不明・未回答を両方除外する案。H5のR2（全表示・検索を抑制する案）。H7の政令指定都市の行政区まで初期実装する案。
- 旧方針: DEC-066は、年間費用の上端超過値の扱い、上限不明・未回答データと無制限予算との一致条件、非アクティブタグと既存revisionの関係を未決とし、市区町村filterの選択粒度を定めていなかった。DEC-066・DEC-067の当時の記述は履歴として保持する。
- 根拠: Notion DEC-068（意思決定ログ。関連要件FR-004・FR-005、関連議事録は第1回要件定義議事録）、Notion FR-004・FR-005（完成条件・対象外 / 要確認にDEC-068の注記を追加）。本repositoryへの同期は新しいHuman Decisionではない。

### Existing Decisions Not Changed

- DEC-062・DEC-063: rating検索除外、男女比filter、合宿・規模・活動頻度のchip選択
- DEC-066: containment、通常タグの初期7語彙、曜日・活動時間帯の同一schedule一致、エリアの段階実装（都道府県と市区町村は同一活動場所で一致、同一filter OR・異なるfilter AND、オンラインのみの場所の除外）
- DEC-067: 0件UXにおける通常タグ再検索・直前条件の復元
- API契約（camelCase、cursor pagination、Problem Details）、W4のCOMPLETE

### H1: 年間費用スライダーの上端

- 「20,000円以上」の上端選択は予算上限なしと解釈する。20,000円を有限上限として扱わない。
- サークル側が申告した20,000円を超える実額・上限を20,000円へ切り詰めない。
- 予算下限は範囲スライダーの指定値として引き続き有効である。費用filterを指定しない状態と、上限なしを含む範囲を指定した状態は区別する。
- 上端の内部表現・API parameter形式は技術設計 / 実装PRで決める。

### H2: 上限なしの予算と欠損値

- 有限上限の予算では、DEC-066のcontainmentを維持する。上限不明・未回答は一致しない。
- 上限なしの予算では、年間費用の下限が既知で上限不明のサークルは、既知下限が利用者の指定下限以上の場合に一致する。
- 未回答（費用の下限・上限とも不明）は、費用filterが有効な場合は一致しない。0円として解釈しない。
- 費用filter無指定の場合、未回答・上限不明を費用条件だけで除外しない。
- 既存の`circle_costs`費用明細のNULL意味論は変更しない。DBの具体的な符号化・CHECK・migrationは技術設計 / PRレビューの対象である。

### H5: タグの非アクティブ化（R1）

- 非アクティブの通常タグは、新規のタグ選択肢（公開タグ一覧API）には表示しない。
- 既存の公開revisionに紐付いたタグの表示、既存の`tagId` filterによる検索、キーワードによるタグ名検索は維持する。
- 既存revisionを自動的に書き換えない。人気タグの特別管理やランキングは、DEC-066どおり初期スコープ外である。
- 不適切なタグを公衆から非表示にするモデレーション操作は、この非アクティブ化とは別仕様とし、今回自動実装しない。

### H7: 政令指定都市の行政区と東京都特別区

- 初期の選択UI・検索条件は、政令指定都市は市単位とし、行政区単位の検索は後続の検討とする。
- 東京都の23特別区は各区単位で選択・検索できる。
- 後続で行政区単位を追加できるように、既存の行政区名・元データ・コード情報を失わない設計とする。存在しないコードや由来を推測で補完しない。
- 都道府県と市区町村は、DEC-066の同一活動場所での一致、同種OR・異種AND、オンライン専用の除外を維持する。
- 沿線・駅は後続段階であり、FR-004全体をCOMPLETEにしない。

### 残る技術設計と状態（Notion DEC-068の記載）

- H3（下限包含）・H8（同一場所のAND）・H10（特殊時間帯）は、既存承認の範囲内で解釈する。
- H6（地域マスターの取得元・利用条件・更新方式）とH9（オンライン併用データの判別 / 移行基準）は、技術設計・PRレビューで具体化する。
- H4（年間費用のカード・レスポンス表示）は今回は未決で、後続に保留する。
- タグ一覧APIは、既存collection response契約に従う技術設計を推奨する（推奨であり、endpoint名・response形式は未決）。seedの衝突、down migration、安全性は実装PRで検証する。
- `tags.is_active`は初回migrationで定義済みだがORMに未マッピングである。Notion・repository文書の一部にあった「列がない」は事実誤記であり、Notion DEC-066・DEC-067とrepository docsで訂正した。実DBへの適用状態は未確認である。
- `S5_SEARCH_ENTRY_GATE = READY_WITH_SCOPE_LIMIT`、`S5_IMPLEMENTATION = NOT_COMPLETE`を維持する。製品仕様の承認、Notion記録、docs同期、コード実装完了はそれぞれ別の状態である。FR-004・FR-005、S5全体をCOMPLETE / READY_ALLとしない。共通仕様は`docs/search-s5-spec.md`を参照する。

## DEC-069: モバイルUIに全画面スケルトンローディングと白基調Liquid Glassを採用する

- 日付: 2026-10-18
- 状態: 採用（Notion意思決定ログ上のステータスは、同DBに「採用」optionがないため既存の完了系option「決定」である。DEC-062〜DEC-068と同じ扱い）
- 決定内容: Human Decision（2026-10-18、Human Approved: YES）。Notion DEC-069の記載では、承認はユーザー本人が今後の実装要件として明示したものである。次の2要件を承認する。
  - (1) 全画面スケルトンローディングを導入する
  - (2) Liquid Glass UIを使用し、色は白をベースとする
  - iOS・Android共通のホウクルのUI方針として保持する。ネイティブLiquid Glassの利用可否に応じたfallback、適用画面・状態、色token、アクセシビリティ等の詳細は、後続のUI設計で具体化する
- 決定理由: 今後の製品モバイル画面に求めるローディング表現とビジュアルデザインについて、ユーザーが明示指示した。Notion DEC-069の記載では、実装方法やOS互換方式まで承認したものではない。
- 旧方針: 白基調・Liquid Glass・全画面Skeletonについて、承認済みの方針はなかった。`docs/ui-design-guidelines.md`は色値・design tokenを未採用としており、`docs/screen-flow.md` 5.1は300ミリ秒を超える初回取得で実レイアウトに近いskeletonを表示すると定めていた。これらの当時の記述は履歴として保持する（下記「既存決定との整合」）。
- 根拠: Notion DEC-069（意思決定ログ）。本repositoryへの同期は新しいHuman Decisionではない。

### 後続の技術設計事項（本Decisionでは決めない）

Notion DEC-069が「今回のHuman Approvalの範囲外」とした項目である。AIが独断でHuman Approvedへ変更しない。

- 全画面Skeletonの対象（初回画面ロード、遷移中、再検索、部分更新、オフライン時など）と、300ミリ秒閾値、shimmerの有無・Reduce Motion、VoiceOver / TalkBackへの通知
- 白を基調とするdesign token（背景・表面・テキスト・コントラスト・アクセント・skeleton）
- Liquid Glassの対象component（tab、navigation、sheet、buttonsなど）と詳細な外観
- ネイティブLiquid Glassを使えない環境（旧iOS、Android）のfallbackとAndroidの白基調UI・操作部の表現
- Dark Mode方針と、透過軽減設定（Reduce Transparency等）への対応
- iOS・Androidの実機・Simulator検証と、UI/UXの独立レビュー
- 実装開始時の、Notion要件 / 決定とGitHub docsのPRでの同期

### 既存決定との整合

- DEC-051（画面・通信状態）: `docs/screen-flow.md` 5.1の状態契約（300ミリ秒以内は不要な全画面ローディングを行わない、初回一覧・詳細は実レイアウトに近いskeleton、再取得時は正常データを保持、screen readerへの通知）を変更しない。「全画面Skeleton」は、すべての通信で全画面を強制的に覆う仕様ではない。
- DEC-044（製品形態）、DEC-045（技術構成）、DEC-047（認証連携・認可）、DEC-053（API契約）、DEC-058（非機能目標）: 変更しない。accessibility（WCAG 2.2 AA相当、44pt / 48dp）、対象OS（iOS 16.4以上、Android 10以上）の要件を下げる根拠にしない。
- `docs/ui-design-guidelines.md`: 「色値・design tokenは未採用」という記述と矛盾しない。白基調という方向性は承認済みだが、具体的なカラーコード・tokenは未確定である。
- S5検索（DEC-062・063・066〜068）: 変更しない。S5の実装状態（`S5_IMPLEMENTATION = NOT_COMPLETE`）にも影響しない。Notion DEC-069は、進行中のS5 D4 Backend PR-1の実装範囲を変更しないと記載している。

### 実装状態の区分（事実の記録。本Decisionは実装を行わない）

- 承認済み（実装済みを意味しない）: 全画面Skeletonの導入、白基調のLiquid Glass UI
- 現在のmobile（コード確認）: Home・検索・サークル詳細に、300ミリ秒後に表示する一覧型のSkeleton（`mobile/src/components/circle-list-skeleton.tsx`）がある。`mobile/src/components/theme.ts`に暫定の色・spacing定数がある。`mobile/package.json`には`expo-glass-effect`が含まれる（Expo SDK 57）が、`mobile/src`はまだ使っていない。これらはDEC-069の実装済みではない
- 未実装: 全画面Skeletonの全画面への適用、白基調のdesign token、Liquid Glassの適用、fallback

### Status

- `MOBILE_UI_VISUAL_DIRECTION = HUMAN_APPROVED`
- `MOBILE_UI_DESIGN_DETAILS = PENDING_TECHNICAL_DESIGN`
- `MOBILE_UI_IMPLEMENTATION = NOT_COMPLETE`
- `S5_D4_BACKEND_SCOPE = UNCHANGED`（Notion DEC-069の記載）

## DEC-070: モバイルのicon setにSF Symbols（iOS）とMaterial Symbols（Android）を採用する

- 日付: 2026-11-11
- 状態: 採用（Notion意思決定ログ上のステータスは、同DBに「採用」optionがないため既存の完了系option「決定」である。DEC-062〜DEC-069と同じ扱い）
- 決定内容: Human Decision（2026-11-11、承認者: 一朗、Human Approved: YES）。製品モバイルclientのicon setとして、iOSはSF Symbols、AndroidはMaterial Symbolsを採用する。実装には導入済みの`expo-symbols`を使う。最初の適用対象は下部4タブ（ホーム・検索・お気に入り・マイページ）とする。
  - 未選択のタブは線（outline）アイコンを使う。
  - 選択中のタブは、platformの慣例に従い塗り（fill）のアイコンを使う。
- 決定理由: 4タブに`tabBarIcon`の指定がなく、React Navigationのアイコン未指定時のplaceholderが四角として表示されていた。`docs/ui-design-guidelines.md`はiOSでApple HIG、AndroidでMaterial Design 3を第一参照とするため、各platform標準のsymbol setを使う。`expo-symbols`は`mobile/package.json`に導入済みで、依存の追加がない。
- 旧方針: icon setを正式採用していなかった（`docs/ui-design-guidelines.md` 8節）。
- 根拠: 一朗の依頼と承認（2026-11-11、Claude Projects thread）、Notion DEC-070（意思決定ログ、2026-11-11登録）、PR #51。

### 8節が求める判断の記録

- 依存追加: なし。`expo-symbols`（MIT）と、その依存である`@expo-google-fonts/material-symbols`を使う。`mobile/package.json`と`mobile/package-lock.json`は変更しない。
- 両platform対応: iOSはOS内蔵のSF Symbolsを使う。AndroidはMaterial Symbolsのfont（400Regular）をアプリに同梱して表示する。
- アプリサイズ: Androidではfont 1ファイル（`node_modules`上で約1.1MB）が加わる。実際のbuildでの増加量は未計測である。
- 保守: iOSのタブアイコンは `TAB_ICONS`、Androidの素材は未選択を `ANDROID_DEFAULT_TAB_ICONS`、選択中を `ANDROID_SELECTED_TAB_ICONS` で管理する。素材の出典とライセンスは [`mobile/src/assets/tab-icons/android/README.md`](../mobile/src/assets/tab-icons/android/README.md) に記録する。

### 実装状態と未決事項（事実の記録）

- iOS: 選択中はホーム`house.fill`、お気に入り`heart.fill`、マイページ`person.fill`を使う。検索の`magnifyingglass`はSF Symbolsに塗りのvariantがないため、選択中も同じアイコンを使う。
- Android（2026-12-01、一朗の承認）: 未選択の線アイコンには従来どおり `expo-symbols` を使う。選択中のホーム・お気に入り・マイページは Google 公式の Material Symbols Outlined の塗り（`FILL=1`）素材をローカル画像として使う。検索は `FILL=0` と `FILL=1` が同じ形のため、選択中のみ公式の太線（`wght=700`）で区別する。依存追加やネットワーク取得はなく、色・読み上げ・選択状態は既存のタブで維持する。
- Android（2026-12-02、PR #51追加修正）: 未選択の線アイコンも、同じ固定版の Google 公式 Material Symbols Outlined（`FILL=0`、`wght=400`）のローカル画像に置き換え、Androidでは`expo-symbols`のfontを使わない。`expo-symbols`のAndroid実装はglyphをTextとして描くため、隠したwrapperの中にあっても、タブ選択時のTalkBackの選択変更告知（`TYPE_VIEW_SELECTED`）にglyphが混入した（隔離Emulatorの実TalkBackで確認）。塗り・太線・色・サイズ・遷移・読み上げ・選択状態とiOSは変更しない。タブ選択時に名称を2回告知する現象は、アイコン追加前のmainでも同じく発生しており、本修正の対象外である。
- Android（2026-12-02、PR #51名称重複の修正）: タブ選択時の名称2回告知（アイコン追加前のmainから既存）は、tab buttonとその子のlabel Textがそれぞれ選択の告知を送るためだった。Androidだけ、label Text（React Navigation既定の`Label`と同じ文字サイズ・font・色・文字拡大）を`accessible={false}`・`importantForAccessibility="no"`とし、tab側に同じ名前を`tabBarAccessibilityLabel`で付けた。隔離Emulatorの実TalkBackで、通常tap・TalkBackのdouble tapとも名称1回、再選択は"selected"のみ、focus読み上げは不変であることを確認した。iOSは変更しない。
- 4タブ以外の画面・componentでどのsymbolを使うかは、本Decisionでは決めない。
- DEC-069のLiquid Glassをtab barへ適用するかは、DEC-069の後続技術設計事項のままである。本Decisionは変更しない。
- iOS Simulator・Android Emulator・実機での表示確認は、PR #51作成時点で未実施である。

## 要確認・次workへ引き継ぐ項目

- サービスの正式名称、大学名・公開情報の利用確認
- Googleとemail/passwordのidentity linkingのUI、重複accountのsupport手順
- categories / tagsの初期seed語彙と表記review
- service operatorの実在担当者、当番、初期付与、緊急連絡先
- eventの2026年度内release時期とlife cycle
- chat、notification、auto deletion、monetizationの個別要件
- Render / Supabase / EAS / Apple Developer / Google Play Console / Google Cloudのowner、budget、region、staging
- bundle identifier / package name、署名鍵、EAS project、store submission権限と復旧手順
- Privacy Policy、Support URL、store privacy申告の公開文面と必要に応じた法務確認
- custom SMTP、monitoring、analyticsのservice選定と費用
- Next.js technical verificationのarchiveまたは削除時期
- Notionの議事録ページ更新をrepository docsへ同期する担当、確認頻度、差分レビューの運用
- fraud / abnormal favorite exclusionの具体仕様（別Human Decision。DEC-061 D2のrelease gate: Home recommendationのproduction-ready扱い前またはexternal beta / production release開始前の早い方より前）
- favoriteCountのAPI response公開（H10）、cursor payloadの機密性（現行codecは署名のみでpayloadはclientから読める。`docs/api-contract.md`参照。DEC-061では決めていない、別Human Decision候補）、most_favoritedのNFR分類
- 5 ratingの検索利用の将来方式（S5 MVPでは使用しない。DEC-063）、ratingの各段階の意味とUI最終文言、評価項目のmanager edit・API write、実データの投入方法
- S5検索の残課題: 男女比UIの最終表示文言とDEC-062のbalanced意味記述の整合確認。area / annual cost / tag / timeBandの仕様方針はDEC-066（2026-10-13）で確定済み。年間費用の上端・上限なし予算と欠損値、非アクティブタグ、市区町村の選択粒度はDEC-068（2026-10-18）で確定済み。残る未決は`docs/search-s5-spec.md` 8節を参照（沿線・駅の時期とデータ提供元、地域マスターの取得元・利用条件・更新方式、オンライン併用データの判別 / 移行基準、年間費用の上端の内部表現・DB符号化・カード / response表示、タグ一覧APIのendpoint・response形式・seed、人気タグの再導入時期など）。FR-005の0件時の導線はDEC-067（2026-10-15）で確定済みだが、公開タグ一覧APIとタグ導線は未実装

- モバイルUIの具体設計（DEC-069の後続技術設計事項）: 全画面Skeletonの対象・閾値・shimmer、白基調のdesign token、Liquid Glassの対象componentと外観、旧iOS・Androidのfallback、Dark Mode、透過軽減設定、iOS・Androidの実機 / Simulator検証。方針（白基調・Liquid Glass・全画面Skeleton）は承認済みだが、具体設計と実装は未完了

大学Google Workspace限定OAuthの検証は引き継がない。一般Google OAuthとiOSのSign in with Appleはinitial認証として実装対象である。
