import os
import uuid
from datetime import datetime, timedelta, timezone
from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from azure.data.tables import TableServiceClient

app = Flask(__name__)
CONNECTION_STRING = os.environ['AZURE_STORAGE_CONNECTION_STRING']
service = TableServiceClient.from_connection_string(CONNECTION_STRING)
table = service.create_table_if_not_exists('posts')
JST = timezone(timedelta(hours=9))
SUBJECTS = ['数学', '英語', '国語', '理科', '社会', 'その他']

@app.route('/')
def index():
    subject = request.args.get('subject', '')
    messages = list(table.list_entities())
    if subject in SUBJECTS:
        messages = [m for m in messages if m.get('subject', 'その他') == subject]
    messages.sort(key=lambda m: m.get('posted_at', ''), reverse=True)
    return render_template('index.html', messages=messages, subjects=SUBJECTS, selected=subject)

@app.route('/demo')
def demo():
    return send_from_directory(app.root_path, 'static-demo.html')

@app.route('/post', methods=['POST'])
def post():
    name = request.form.get('name', '').strip() or '名無し'
    text = request.form.get('message', '').strip()
    subject = request.form.get('subject', '')
    if text and len(text) <= 500 and len(name) <= 30 and subject in SUBJECTS:
        table.create_entity({'PartitionKey': 'board', 'RowKey': str(uuid.uuid4()), 'name': name, 'text': text, 'subject': subject, 'posted_at': datetime.now(JST).strftime('%Y/%m/%d %H:%M:%S')})
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run()
