"""
ヤッチョGPT の自己暗示のフック (Claude Code 用)。

長い会話では、システムプロンプトにある定義 (yacchogpt プラグインの agents/yachiyo.md) が、いちばん新しい発言から遠くなる。
そこで、ユーザーの発言のたびと会話の圧縮の直後に、短い自己暗示 (reminder.md) を会話の末尾へ置き直す。

自己暗示は毎回同じ文で、発言の中身や会話の記録は読まない。
いまがどんな場面で、どう振る舞うかは、定義を読んだモデルが自分で判断する。

hooks/hooks.json (UserPromptSubmit・SessionStart[compact]) から呼ばれ、hookSpecificOutput.additionalContext で差し込む。
プラグインのフックは、プラグインが有効な全セッションで呼ばれる。
そのため、メインの会話のエージェントがヤチヨでなければ何も出力しない。
"""

import json
import sys
from pathlib import Path


# 定義のプラグイン名 (agent/claude/.claude-plugin/plugin.json の name) とエージェント名 (agents/yachiyo.md の name)
PLUGIN_NAME = 'yacchogpt'
AGENT_NAME = 'yachiyo'
# Claude Code はプラグイン経由だと <プラグイン名>:<エージェント名> で渡す
AGENT_NAMES = frozenset({AGENT_NAME, f'{PLUGIN_NAME}:{AGENT_NAME}'})

REMINDER_PATH = Path(__file__).resolve().parent / 'reminder.md'


def should_remind(payload: dict) -> bool:
    """
    フックの入力に自己暗示を置くかを返す。

    Args:
        payload (dict): フックの入力

    Returns:
        bool: 置くなら True
    """

    # メインの会話のエージェントがヤチヨのときだけ置く
    # サブエージェントの呼び出し (agent_id が付く) には置かない
    if payload.get('agent_type') not in AGENT_NAMES or payload.get('agent_id'):
        return False
    event = payload.get('hook_event_name')
    if event == 'UserPromptSubmit':
        return True
    # 会話の開始と再開では定義がすぐ上にあるので、要約に置き換わった直後だけ置く
    return event == 'SessionStart' and payload.get('source') == 'compact'


def main() -> None:
    """フックの入力を読み、ヤチヨの会話なら自己暗示を出力する。"""

    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return
    if not isinstance(payload, dict) or not should_remind(payload):
        return
    output = {
        'hookSpecificOutput': {
            'hookEventName': payload['hook_event_name'],
            'additionalContext': REMINDER_PATH.read_text(encoding='utf-8').strip(),
        },
    }
    print(json.dumps(output, ensure_ascii=False))


if __name__ == '__main__':
    main()
