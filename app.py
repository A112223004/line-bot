from flask import Flask, request, abort, send_from_directory
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import (
    MessageEvent, TextMessage, TextSendMessage, 
    FlexSendMessage, ButtonsTemplate, URITemplateAction, 
    TemplateSendMessage
)
import json
import os

app = Flask(__name__)

# ✅ 改成讀 Render 環境變數
LINE_CHANNEL_ACCESS_TOKEN = os.environ.get('zolzwzdnEq1Wg8XAOojwl3VJZf5mJipFdh/HVf9vIbPRWjPLx3kS6usL2gfHiJHf2g+JoWZHXgVDLwLQunoO2PzJiu76RQGNxAN58N6/+bNUzECgOWruoD3T/otlo8ysRfYwRTFXHoOGFkY4Gzm/rwdB04t89/1O/w1cDnyilFU=')
LINE_CHANNEL_SECRET = os.environ.get('99132d2167bc1ba0fad07b7c15445421')

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)

# ✅ Render 用這個網址
@app.route("/webhook", methods=['POST'])
def callback():
    signature = request.headers.get('X-Line-Signature')
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)

    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_msg = event.message.text.strip()

    if user_msg in ["目錄", "下單", "產品"]:
        json_path = "flex_templates/mango_card.json"
        
        if os.path.exists(json_path):
            with open(json_path, "r", encoding="utf-8") as f:
                flex_contents = json.load(f)
            line_bot_api.reply_message(
                event.reply_token,
                FlexSendMessage(alt_text="炎果 YANGAO 產品目錄", contents=flex_contents)
            )
        else:
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text="目錄準備中，請稍後再試！")
            )

    elif user_msg == "芒果乾":
        buttons_template = ButtonsTemplate(
            title='炎果 - 手作芒果乾',
            text='選用自家果園完熟芒果',
            thumbnail_image_url='https://hotsy.tw/image/catalog/logo.png',
            actions=[
                URITemplateAction(label='直接購買', uri='https://hotsy.tw/index.php?route=product/catalog'),
                URITemplateAction(label='看更多介紹', uri='https://hotsy.tw/index.php?route=information/information&information_id=8')
            ]
        )
        line_bot_api.reply_message(
            event.reply_token, 
            TemplateSendMessage(alt_text='芒果乾介紹', template=buttons_template)
        )

    elif user_msg == "芒果青":
        with open("flex_templates/green_mango.json", "r", encoding="utf-8") as f:
            flex_contents = json.load(f)
        line_bot_api.reply_message(
            event.reply_token,
            FlexSendMessage(alt_text="芒果青介紹", contents=flex_contents)
        )

    else:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="您好！這裡是炎果農場，輸入「目錄」查看商品 🥭")
        )

# ❗Render 必加（不然會掛）
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)