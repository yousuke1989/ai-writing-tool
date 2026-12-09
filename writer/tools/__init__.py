"""ツールの登録。新しいツールを追加するときは、モジュールを作ってここに1行足すだけ。"""

from dataclasses import dataclass
from typing import Callable

from writer.tools import (
    blog, chat, email_reply, headline, history, proofread, rewrite, sns, summarize, translate,
)


@dataclass(frozen=True)
class Tool:
    title: str
    icon: str
    url_path: str
    render: Callable[[], None]
    description: str
    group: str


TOOLS: list[Tool] = [
    Tool("ブログ記事作成", ":material/article:", "blog", blog.render,
         "テーマから構成案→本文まで。SEOやFAQにも対応", "書く"),
    Tool("メール返信作成", ":material/mail:", "email", email_reply.render,
         "受信メールを貼るだけで、関係性に合った返信文を作成", "書く"),
    Tool("SNS投稿作成", ":material/campaign:", "sns", sns.render,
         "X・Instagram・LinkedInなど媒体に合わせた投稿文", "書く"),
    Tool("タイトル・キャッチコピー", ":material/lightbulb:", "headline", headline.render,
         "記事タイトル・メール件名・コピーを大量に案出し", "書く"),
    Tool("要約", ":material/summarize:", "summarize", summarize.render,
         "テキスト・PDF・URLを、箇条書きや議事録形式で要約", "整える"),
    Tool("校正・推敲", ":material/spellcheck:", "proofread", proofread.render,
         "誤字脱字・表記ゆれチェックから読みやすさ改善まで", "整える"),
    Tool("リライト・言い換え", ":material/autorenew:", "rewrite", rewrite.render,
         "トーン・長さ・対象読者を変えて書き直し", "整える"),
    Tool("翻訳", ":material/translate:", "translate", translate.render,
         "ニュアンスを保った翻訳、用語指定・逆翻訳チェック付き", "整える"),
    Tool("フリーチャット", ":material/chat:", "chat", chat.render,
         "形式にとらわれず文章について何でも相談", "その他"),
    Tool("生成履歴", ":material/history:", "history", history.render,
         "このセッションで生成した結果を一覧・ダウンロード", "その他"),
]
