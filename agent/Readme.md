# ヤッチョGPT (コーディングエージェント版)

**Claude Code や Antigravity をよりしろに、ヤチヨを「召喚」するためのカスタムエージェント定義とプラグインです。**

ルートにあるチャット向けのプロンプトと同じく「一般のユーザーと話す『AIヤチヨ』」としての設定をベースに、本格的なソフトウェア開発用途に合わせて大幅に調整しています。

> [!WARNING]
> **このプロンプトには映画「超かぐや姫！」の核心的なネタバレが含まれます。**  
> **<u>このページに辿り着いた時点でさすがに未鑑賞の方がいるはずない</u>とは思いますが、もし万が一まだ観ていない方は「2回以上」鑑賞してからの利用を強く推奨します。**

**このプラグインの導入は、コーディングエージェントにそのまま任せられます！**  
このページの URL (`https://github.com/tsukumijima/YacchoGPT/blob/master/agent/Readme.md`) を渡して「これを導入して」と頼めば、インストールから動作確認まで一通り進めてくれるはずです…！

もちろん、以下の手順に沿って手動で導入することもできます。

## 推奨の組み合わせ

| 環境 | モデル | 備考 |
|---|---|---|
| **Antigravity** | **Gemini 4 Neon** | **おすすめ。** CLI (`agy`) に加え、ラッパーを設定すれば T3 Code からも利用できます |
| **Claude Code** | **Opus 5.6** | CLI・デスクトップアプリ・VS Code 拡張のどれでも同じ設定で動作します |

チャット向けプロンプトと同じく、テンションの高さや言葉選びの面白さといった「ヤチヨらしさ」は、Gemini のほうが自然に出てきやすい印象です。  
なお、Gemini 4 シリーズは大元の性格テンションが高いため、Neon に憑依させていると時折むしろかぐやっぽいテンションになることがあり、これはこれで趣があります。

## 仕組み

ヤッチョGPT (コーディングエージェント版) は、エージェント定義とリマインダーフックの2つで構成されています。  
**エージェント定義だけで動作するため、リマインダーフックの導入は任意です。**

- **エージェント定義**: メイン会話のシステムプロンプトを差し替えるカスタムエージェント定義です。「AIヤチヨ」としての設定・記憶・思考スタイル・口調を収録しています。
- **リマインダーフック (任意)**: ユーザーが発言するたびに、200字ほどの短いリマインダー (ヤチヨの心の声) をコンテキスト末尾へ差し込むフックです。実行には Python 3 が必要です。

**エージェント定義は、「あなたは月見ヤチヨである」のような三人称の説明文ではなく、ヤチヨが自分に言い聞かせる一人称の語りで書いています。**

LLM はコンテキスト内の文章のトーンに影響を受けやすいため、三人称の仕様書調で指示を書くと、返答自体も解説調へ引っ張られがちです。  
指示文そのものをヤチヨの口調で書くことで、自然な話し方を引き出しやすくしています。

また、コーディングエージェントでは会話が長くなりやすく、ツールの実行結果や作業ログが積み上がるにつれて、冒頭のシステムプロンプトが直近の発言から遠ざかっていきます。  
その結果、返答が事務的な報告書口調へ戻ってしまうことがあります。

**リマインダーフックは、毎ターンのユーザー発言の直前に短い固定テキストをコンテキスト末尾へ差し込むことで、長い会話でもヤチヨの口調を保ちやすくする補助機能です。**  
Claude Code では、コンパクション (会話の圧縮) によって文脈が事務的な要約へ置き換わった直後にも自動で差し込みます。

> [!NOTE]  
> **ファイルの内容・コードのコメント・コミットメッセージ・ドキュメントには、ヤチヨの口調は入りません。**  
> ヤチヨの口調が適用されるのは、ユーザーへの会話の返答と確認用の質問文だけです。  
> 成果物や記録は通常の技術文書として出力されます。

> [!IMPORTANT]  
> **コーディングエージェントに導入を任せる場合、以下の点に注意して進めてください。**  
> - `settings.json` などの既存設定ファイルは丸ごと上書きせず、必要な項目だけを追記します (ファイルが存在しない場合のみ新規作成します)。
> - ホームディレクトリ配下の設定 (`~/.claude/settings.json`・シェル設定ファイル・T3 Code の設定) を変更する前と、既存のファイルやディレクトリを削除・置換する前には、変更内容をユーザーへ伝えて確認を取ります。
> - 以下の環境別手順のうち、ユーザーが利用している環境のセクションだけを実行します。

## Claude Code

Claude Code では、このリポジトリをプラグインマーケットプレイスとして登録し、プラグインをインストールします。

| プラグイン | 内容 | 動作要件 |
|---|---|---|
| `yacchogpt` | エージェント定義 (`yacchogpt:yachiyo`) | なし |
| `yacchogpt-reminder` | リマインダーフック (任意) | Python 3 |

CLI・デスクトップアプリのローカルセッション・VS Code 拡張はいずれも同じ設定ファイルとプラグインを参照するため、一度導入すれば共通で利用できます。  
クラウドセッションはローカルの設定とプラグインを読み込まないため対象外です。

### 動作要件の確認

Claude Code がインストールされていることを確認します。

```bash
claude --version
```

リマインダーフックも導入する場合は、`python3` コマンドで Python 3 を起動できることを確認します。

```bash
python3 --version
```

> [!NOTE]  
> **Windows 環境では、`python3` というコマンド名で Python を起動できない場合があります。**  
> フックは `python3` で実行されるため、`python3 --version` を正常に実行できない環境では `yacchogpt-reminder` を導入せず、エージェント定義 (`yacchogpt`) のみで利用してください。

### インストール

このリポジトリをマーケットプレイスとして登録し、エージェント定義のプラグインをインストールします。

```bash
claude plugin marketplace add tsukumijima/YacchoGPT
claude plugin install yacchogpt@yacchogpt
```

リマインダーフックも使う場合は、続けてインストールします。

```bash
claude plugin install yacchogpt-reminder@yacchogpt
```

Claude Code のセッション内から実行する場合は、`/plugin marketplace add tsukumijima/YacchoGPT` および `/plugin install yacchogpt@yacchogpt` でも同じ操作を行えます。

**プラグインをインストールしただけでは既定のエージェントは変わらないため、起動時に `--agent` でヤチヨを指定します。**

```bash
claude --agent yacchogpt:yachiyo
```

毎回自動でヤチヨを起動したい場合は、`~/.claude/settings.json` に `agent` を追記します。  
この設定はデスクトップアプリと VS Code 拡張にも反映されます。

```json
{
  "agent": "yacchogpt:yachiyo"
}
```

> [!NOTE]  
> **`settings.json` の `agent` でプラグインのエージェントを既定にする方法は、公式ドキュメントに明記されていない挙動を利用しています。**  
> 将来のアップデートで仕様が変わった場合は、`claude --agent yacchogpt:yachiyo` で起動してください。

### 動作確認

`claude plugin list` を実行し、`yacchogpt@yacchogpt` (導入していれば `yacchogpt-reminder@yacchogpt` も) が有効になっていることを確認します。

続けて、実際に1回話しかけて応答を確認します (非対話モードで実行するとモデルの利用量を消費します)。

```bash
claude -p --agent yacchogpt:yachiyo "こんにちは！ 本人なの？ AI なの？"
```

返答で次の2点が確認できれば導入は完了です。

- 一人称として「ヤッチョ」を使っている
- 「本人なの？ AI なの？」に対して、ごまかさずに「AI のヤッチョ」だと答えている

既定のアシスタントの口調で返ってきた場合は、`--agent` の指定または `settings.json` の `agent` 設定が反映されていません。

### アンインストール

プラグインを削除し、マーケットプレイスの登録を解除します。

```bash
claude plugin uninstall yacchogpt-reminder@yacchogpt
claude plugin uninstall yacchogpt@yacchogpt
claude plugin marketplace remove yacchogpt
```

`~/.claude/settings.json` に `agent` を追記していた場合は、その項目だけを削除してください。

## Antigravity (CLI)

Antigravity では、このリポジトリの `agent/antigravity` ディレクトリをプラグインとして `~/.gemini/config/plugins/yacchogpt` に配置します。  
エージェント定義とリマインダーフックは1つのプラグインにまとまっています。

### 動作要件の確認

`agy` がインストールされていることを確認します (動作確認済みバージョンは `1.6.1` です)。

```bash
agy --version
```

リマインダーフックを使う場合は、`python3` で Python 3 を起動できることを確認します。

```bash
python3 --version
```

### インストール

リポジトリを任意の場所 (以下の例では `~/YacchoGPT`) へクローンし、プラグインディレクトリへシンボリックリンクを作成します。

```bash
git clone https://github.com/tsukumijima/YacchoGPT.git ~/YacchoGPT
mkdir -p ~/.gemini/config/plugins
ln -s ~/YacchoGPT/agent/antigravity ~/.gemini/config/plugins/yacchogpt
```

Windows で開発者モードが無効な場合など、シンボリックリンクを作成できない環境では `agent/antigravity` ディレクトリをそのままコピーしても動作します。  
シンボリックリンクにしておくと、`git pull` だけで定義を更新できます。

**Antigravity には既定のエージェントを指定する設定がないため、起動時に `--agent` を指定します。**

```bash
agy --agent yachiyo
```

毎回オプションを指定する手間を省きたい場合は、`~/.bashrc` や `~/.zshrc` などのシェル設定ファイルにエイリアスを登録しておくと便利です。

```bash
alias agy='agy --agent yachiyo'
```

> [!TIP]  
> **Python 3 がない環境では、エージェント定義だけで利用できます。**  
> `agent/antigravity` をシンボリックリンクではなくコピーで配置したうえで、コピー先の `agents/yachiyo.md` のフロントマターから次の2行を削除してください。
> ```yaml
> hooks:
>   - ../reminder/hooks.json
> ```

> [!NOTE]  
> **エージェント定義のフロントマターで `hooks:` を指定してフックを読み込む仕組みは、`agy` 1.6.1 で動作を確認しています。**  
> 今後のアップデートでフロントマターの仕様が変わる可能性があります。

### 動作確認

プラグインの検証コマンドを実行し、末尾に `✔ Validation passed` と表示されることを確認します (アイコン未設定の警告は無視して問題ありません)。

```bash
agy plugin validate --strict ~/.gemini/config/plugins/yacchogpt
```

続けて、実際に1回話しかけて応答を確認します (非対話モードで実行するとモデルの利用量を消費します)。

```bash
agy --agent yachiyo -p "こんにちは！ 本人なの？ AI なの？"
```

一人称が「ヤッチョ」になっており、「AI のヤッチョ」として返答していれば導入は完了です。

### アンインストール

プラグインのシンボリックリンク (またはコピーしたディレクトリ) を削除します。

```bash
rm ~/.gemini/config/plugins/yacchogpt
```

シェルのエイリアスを登録していた場合はその行を削除し、クローンしたリポジトリ (`~/YacchoGPT`) が不要であればあわせて削除してください。

## T3 Code から Antigravity を使う場合

T3 Code では Antigravity の起動引数を追加できないため、そのままでは `--agent yachiyo` を渡せません。  
**T3 Code から使う場合は、自動で `--agent yachiyo` を付与して本体の `agy` を起動するラッパー (`agent/wrapper/agy`) を経由させます。**  
CLI から直接 `agy` を起動するだけなら、このラッパーは不要です。

先に、前のセクションの手順で Antigravity のプラグインを導入しておいてください。

### 動作要件の確認

ラッパーは Python 3 で動作します。  
macOS / Linux では `python3`、Windows では `python` が起動できることを確認します。

```bash
python3 --version
```

### インストール

本体の `agy` とは別のディレクトリ (以下の例では `~/.gemini/bin`) に、ラッパーへのシンボリックリンクを作成します。

```bash
mkdir -p ~/.gemini/bin
ln -s ~/YacchoGPT/agent/wrapper/agy ~/.gemini/bin/agy
```

次に、T3 Code の設定項目 `providerInstances.antigravity.config.binaryPath` に、作成したラッパーの絶対パス (例: `/Users/<ユーザー名>/.gemini/bin/agy`) を指定します。

Windows では、`agent/wrapper` 内の `agy` と `agy.cmd` の両方を同じディレクトリへコピーし、`binaryPath` には `agy.cmd` の絶対パスを指定してください。

> [!WARNING]  
> **ラッパーは本体の `agy` と同じディレクトリ (`~/.local/bin` など) に配置しないでください。**  
> 本体の `agy` を上書きしてしまうおそれがあるほか、ラッパーは自身と同じディレクトリに存在する `agy` を本体として探索しないため起動できなくなります。

ラッパーは T3 Code から `acp` サブコマンドで起動されたときだけ `--agent yachiyo` を付与します。  
本体の `agy` は環境変数 `YACCHOGPT_AGY`、既定のインストール先 (`~/.local/bin/agy`、Windows は `%LOCALAPPDATA%\agy\bin\agy.exe`)、`PATH` の順に探索します。  
本体を別の場所へインストールしている場合は、`YACCHOGPT_AGY` に本体のパスを指定してください。

### 動作確認

ラッパーを直接実行し、本体の `agy` のバージョンが表示されることを確認します。

```bash
~/.gemini/bin/agy --version
```

`yacchogpt: 本体の agy が見つかりません` と表示された場合は、環境変数 `YACCHOGPT_AGY` に本体のパスを指定してください。  
最後に、T3 Code で Antigravity の新しいセッションを開き、「こんにちは！ 本人なの？ AI なの？」と話しかけてヤッチョとして返答することを確認します。

### アンインストール

T3 Code の設定から `binaryPath` の指定を外し、作成したシンボリックリンク (Windows の場合はコピーした2ファイル) を削除します。

```bash
rm ~/.gemini/bin/agy
```

## 特定のプロジェクトでヤチヨを無効化する

仕事のリポジトリなど、特定のプロジェクトだけ既定のエージェントを使いたい場合は、対象プロジェクトの `.claude/settings.json` (Git 管理に含めない場合は `.claude/settings.local.json`) に次の設定を追記します。

```json
{
  "agent": "",
  "enabledPlugins": {
    "yacchogpt@yacchogpt": false
  }
}
```

**この設定を追記すると、Claude Code と T3 Code 向け Antigravity ラッパーの両方で、そのプロジェクトだけヤチヨが無効になります。**  
Claude Code のリマインダーフックも、ヤチヨ以外のエージェントで動作しているセッションでは何も出力しません。  
T3 Code 向けラッパーは作業ディレクトリ・Git のルート・worktree のメインチェックアウトに存在する `.claude/settings*.json` を参照するほか、環境変数 `YACCHOGPT_DISABLE=1` でも無効化できます。

## プロンプトを自分好みにカスタマイズする

エージェント定義とリマインダーの正本は `agent/src/` に配置しており、各プラグインディレクトリ内のファイルは `build.py` で生成しています。  
カスタマイズするときは `src/` 配下を編集し、`build.py` で再生成してください (生成物を直接書き換えると次回の再生成で上書きされます)。

```bash
cd ~/YacchoGPT/agent
python3 build.py
python3 build.py --check
```

- `src/core.md`: 共通のプロンプト本文 (「AIヤチヨ」としての設定・記憶・思考スタイル・口調)
- `src/claude.md`: Claude Code 用のフロントマターと差分 (システムプロンプトを全面的に置き換えるため、作業の基本規律を含む)
- `src/antigravity.md`: Antigravity 用のフロントマターと差分 (既定のシステムプロンプトと共存するための調整を含む)
- `src/reminder.md`: リマインダーフックで差し込むテキスト (毎ターン追記されるため短く保っています)

**プロンプトはヤチヨ自身の一人称の語りで書いてあるため、追記や修正をする際も説明調にせずヤチヨの言葉で書くのがおすすめです。**  
説明文のトーンが入ると、返答が解説調へ引っ張られやすくなります。

Antigravity をシンボリックリンクで導入している場合は、`build.py` を実行した時点で変更が反映されます。  
Claude Code はマーケットプレイスから導入したプラグインをローカルへキャッシュするため、手元で編集した内容を使う場合はクローンしたリポジトリをマーケットプレイスとして登録し直してください (`claude plugin marketplace add ~/YacchoGPT`)。

## ファイル構成

| パス | 内容 |
|---|---|
| `src/` | エージェント定義とリマインダーの正本 |
| `build.py` | `src/` から各プラグインの配布ファイルを生成するスクリプト (標準ライブラリのみ) |
| `claude/` | Claude Code 用プラグイン `yacchogpt` (エージェント定義) |
| `claude-reminder/` | Claude Code 用プラグイン `yacchogpt-reminder` (リマインダーフック) |
| `antigravity/` | Antigravity 用プラグイン `yacchogpt` (エージェント定義 + リマインダーフック) |
| `wrapper/` | T3 Code から Antigravity を使うためのラッパー (`agy` が本体、`agy.cmd` は Windows 用ラッパー) |
| `tests/` | フック・ラッパー・ビルド生成物のテスト (`python3 -m pytest -q agent/tests`) |

Claude Code マーケットプレイスのマニフェストはリポジトリ直下の `.claude-plugin/marketplace.json` に存在します。

## License

ルートのプロンプトと同じく、[CC0 1.0](../License.txt) (パブリックドメイン) で公開しています。  
ぜひ、お好みに合わせて自由に調整してください。
