# Target Profile: Go (`go`)

- **ターゲットバージョン**: `1.0`
- **対象システムの性質（ADR 0008）**: スタンドアロン CLI バイナリ（非対話・引数入力・stdout/stderr 出力）
- **採用言語・固定ツール一式（ADR 0007）**:
  - 言語 / コンパイラ: Go 1.24（標準ライブラリのみ、外部依存ゼロ）
  - 静的検査・単体テスト: `go vet ./...` / `go test ./...`
  - ビルド: `go build -o calc ./cmd/calc`
- **設計イディオム**:
  - `internal/lexer`, `internal/parser`, `internal/eval`, `cmd/calc` の4パッケージに分離し、ユニット境界をそのままパッケージ境界とする。
  - エラーは明示的な `error` 戻り値で伝播し、panic しない。
- **Layer 4 検証ハーネスと検証境界（ADR 0008）**:
  - 静的検査（`go vet`）＋ Go ユニットテスト（`go test`）＋ 共通 Conformance Test（`specs/conformance/cases.json` をビルド済み `calc` バイナリへ実行）。
  - 検証境界: IEEE 754 float64 の有限値・CLI 入出力契約を対象とする。
- **デフォルト再生成戦略（ADR 0009）**: `patch`（必要に応じてユニット単位 `clean` を実行。常に Clean Rebuild 可能性を維持）。
