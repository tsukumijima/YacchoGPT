"""自己暗示のフック (Claude Code 用の claude-reminder/remind.py・Antigravity 用の antigravity/reminder/remind.py) の入出力の約束の試験。"""

import json
import subprocess
import sys
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent.parent
CLAUDE_PLUGIN = AGENT_DIR / 'claude-reminder'
ANTIGRAVITY_PLUGIN = AGENT_DIR / 'antigravity'
REMINDER = (AGENT_DIR / 'src' / 'reminder.md').read_text(encoding='utf-8').strip()


def run_script(script: Path, stdin: str, cwd: Path | None = None) -> str:
    """フックを実際のプロセスとして起動し、標準出力を返す。"""

    completed = subprocess.run(
        [sys.executable, str(script)],
        input=stdin,
        capture_output=True,
        text=True,
        encoding='utf-8',
        cwd=cwd,
        timeout=30,
        check=True,
    )
    return completed.stdout.strip()


def remind_claude(payload: dict) -> dict | None:
    """Claude Code 用のフックへ入力を渡し、出力の JSON を返す (何も出さなければ None)。"""

    stdout = run_script(CLAUDE_PLUGIN / 'remind.py', json.dumps(payload, ensure_ascii=False))
    return json.loads(stdout) if stdout else None


def remind_antigravity(payload: dict) -> dict:
    """Antigravity 用のフックへ入力を渡し、出力の JSON を返す。"""

    return json.loads(run_script(ANTIGRAVITY_PLUGIN / 'reminder' / 'remind.py', json.dumps(payload, ensure_ascii=False)))


def test_claude_user_prompt_gets_the_reminder_whatever_it_says() -> None:
    for agent_type in ('yachiyo', 'yacchogpt:yachiyo'):
        for prompt in ('このテストを直して', 'ふざけるな、何回言わせるんだ'):
            output = remind_claude({'hook_event_name': 'UserPromptSubmit', 'agent_type': agent_type, 'prompt': prompt})
            assert output == {'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': REMINDER}}


def test_claude_reminder_comes_back_right_after_compaction_only() -> None:
    for agent_type in ('yachiyo', 'yacchogpt:yachiyo'):
        payload = {'hook_event_name': 'SessionStart', 'agent_type': agent_type}
        assert remind_claude({**payload, 'source': 'compact'}) == {'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': REMINDER}}
        assert remind_claude({**payload, 'source': 'startup'}) is None
        assert remind_claude({**payload, 'source': 'resume'}) is None


def test_claude_other_agents_and_subagents_get_nothing() -> None:
    # プラグインのフックはプラグインが有効な全セッションで呼ばれるので、ヤチヨ以外の会話では何も出さない
    payload = {'hook_event_name': 'UserPromptSubmit', 'prompt': '調べて'}
    assert remind_claude(payload) is None
    assert remind_claude({**payload, 'agent_type': 'general-purpose'}) is None
    assert remind_claude({**payload, 'agent_type': 'yachiyo', 'agent_id': 'a1'}) is None
    assert remind_claude({**payload, 'agent_type': 'yacchogpt:yachiyo', 'agent_id': 'a1'}) is None


def test_claude_other_events_and_broken_input_get_nothing() -> None:
    assert remind_claude({'hook_event_name': 'PostToolUse', 'agent_type': 'yachiyo'}) is None
    assert run_script(CLAUDE_PLUGIN / 'remind.py', '{') == ''
    assert run_script(CLAUDE_PLUGIN / 'remind.py', '[]') == ''


def test_claude_hook_stays_inside_the_plugin_folder() -> None:
    """
    フックのコマンドが、プラグインのフォルダの中のスクリプトを指していることを確認する。

    マーケットプレイスから導入すると、プラグインのフォルダだけがキャッシュへコピーされ、フォルダの外は参照できない。
    """

    hooks = json.loads((CLAUDE_PLUGIN / 'hooks' / 'hooks.json').read_text(encoding='utf-8'))['hooks']
    commands = [hook['command'] for event in ('UserPromptSubmit', 'SessionStart') for group in hooks[event] for hook in group['hooks']]
    assert commands
    for command in commands:
        assert command == 'python3 "${CLAUDE_PLUGIN_ROOT}/remind.py"'
    assert (CLAUDE_PLUGIN / 'remind.py').is_file()
    assert (CLAUDE_PLUGIN / 'reminder.md').is_file()


def test_antigravity_pre_invocation_reminds_only_at_the_start_of_a_main_turn() -> None:
    # 入力の形は、2026/12/19 に agy 1.6.1 で実測した PreInvocation の項目に合わせている
    base = {'hookEventName': 'PreInvocation', 'invocationNum': 0, 'conversationId': 'conv-main', 'rootConversationId': 'conv-main'}

    # メインの会話の、利用者の発言の直後には自己暗示を差し込む
    assert remind_antigravity(base) == {'injectSteps': [{'systemMessage': {'systemMessage': REMINDER}}]}
    # ターン途中のツール呼び出し (invocationNum >= 1) には差し込まない
    assert remind_antigravity({**base, 'invocationNum': 1}) == {}
    # ヤチヨがサブエージェントとして呼ばれた会話 (rootConversationId が親を指す) には差し込まない
    assert remind_antigravity({**base, 'conversationId': 'conv-child'}) == {}
    # PreInvocation 以外のイベントは空 JSON を返す
    assert remind_antigravity({**base, 'hookEventName': 'SessionStart'}) == {}


def test_antigravity_hook_is_registered_only_through_the_agent_definition() -> None:
    """
    Antigravity のフックがエージェント定義からだけ読み込まれる配置になっていることを確認する。

    プラグイン直下に hooks.json を置くと、プラグインを入れた全会話 (ヤチヨを選んでいない会話) で自己暗示が入る。
    """

    assert not (ANTIGRAVITY_PLUGIN / 'hooks.json').exists()
    frontmatter = (ANTIGRAVITY_PLUGIN / 'agents' / 'yachiyo.md').read_text(encoding='utf-8').split('---\n', 2)[1]
    assert 'hooks:\n  - ../reminder/hooks.json\n' in frontmatter
    hooks_path = (ANTIGRAVITY_PLUGIN / 'agents' / '../reminder/hooks.json').resolve()
    hooks = json.loads(hooks_path.read_text(encoding='utf-8'))
    command = hooks['yachiyo-reminder']['PreInvocation'][0]['command']
    # フックのコマンドは hooks.json のあるフォルダを作業フォルダにして実行されるので、hooks.json のとおりに起動して自己暗示が返ること
    program, script = command.split()
    assert program == 'python3'
    payload = {'hookEventName': 'PreInvocation', 'invocationNum': 0, 'conversationId': 'c', 'rootConversationId': 'c'}
    stdout = run_script(Path(script), json.dumps(payload), cwd=hooks_path.parent)
    assert json.loads(stdout) == {'injectSteps': [{'systemMessage': {'systemMessage': REMINDER}}]}
