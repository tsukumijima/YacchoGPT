"""
ヤッチョGPT の自己暗示のフック (Antigravity 用)。

長い会話では、システムプロンプトにある定義 (agents/yachiyo.md) が、いちばん新しい発言から遠くなる。
そこで、ユーザーの発言のたびに、短い自己暗示 (reminder.md) を会話の末尾へ置き直す。

自己暗示は毎回同じ文で、発言の中身や会話の記録は読まない。
いまがどんな場面で、どう振る舞うかは、定義を読んだモデルが自分で判断する。

Antigravity のフックの入力にはエージェント名が含まれない。
そのためフックの定義 (このフォルダの hooks.json) をプラグイン直下に置かず、エージェント定義 (agents/yachiyo.md) のフロントマターの hooks から読ませている。
こうすると、ヤチヨが選ばれた会話でだけこのフックが呼ばれる (agy 1.6.1 で確認)。
コマンドは hooks.json のあるフォルダ (このフォルダ) を作業フォルダにして実行される。

PreInvocation で injectSteps.systemMessage を返して差し込む。
差し込まないときも、空の JSON オブジェクトを返す必要がある。
"""

import json
import sys
from pathlib import Path


REMINDER_PATH = Path(__file__).resolve().parent / 'reminder.md'


def should_remind(payload: dict) -> bool:
    """
    フックの入力に自己暗示を置くかを返す。

    Args:
        payload (dict): フックの入力

    Returns:
        bool: 置くなら True
    """

    if payload.get('hookEventName') != 'PreInvocation':
        return False
    # 利用者の発言の直後と、サブエージェントの返信を受けて再開した直後 (どちらも invocationNum == 0) に置く
    # ツール呼び出しの合間 (invocationNum >= 1) には置かない
    if payload.get('invocationNum') != 0:
        return False
    # ヤチヨ自身がサブエージェントとして呼ばれた会話には置かない
    # サブエージェントでは rootConversationId が親の会話を指し、conversationId と一致しない
    root_conversation_id = payload.get('rootConversationId')
    return not root_conversation_id or root_conversation_id == payload.get('conversationId')


def main() -> None:
    """フックの入力を読み、自己暗示を置くなら injectSteps を、置かないなら空の JSON オブジェクトを出力する。"""

    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = None
    output: dict = {}
    if isinstance(payload, dict) and should_remind(payload):
        reminder = REMINDER_PATH.read_text(encoding='utf-8').strip()
        output = {'injectSteps': [{'systemMessage': {'systemMessage': reminder}}]}
    print(json.dumps(output, ensure_ascii=False))


if __name__ == '__main__':
    main()
