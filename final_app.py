import os
import google.generativeai as genai
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

# --- 設定 ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
AUDIO_FILE = "meeting_sample.mp3"
SCOPES = ['https://www.googleapis.com/auth/documents', 'https://www.googleapis.com/auth/drive.file']

def run_all():
    try:
        if not GEMINI_API_KEY:
            print("エラー: .envファイルに APIキーが設定されていません。")
            return

        print("AIが音声内容を分析中（gemini-flash-latest を使用）...")
        genai.configure(api_key=GEMINI_API_KEY)
        
        # 修正ポイント：あなたの環境の「利用可能リスト」に載っていた正確な名前です
        model = genai.GenerativeModel('gemini-flash-latest')
        
        audio_file = genai.upload_file(path=AUDIO_FILE)
        
        response = model.generate_content([
            audio_file, 
            "この会議音声を分析し、1.議題、2.決定事項、3.ネクストアクションの形式で日本語の議事録を作成してください。"
        ])
        summary_text = response.text

        # 2. Googleドキュメントに保存
        print("分析完了！Googleドキュメントに保存を開始します...")
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        service = build('docs', 'v1', credentials=creds)
        
        doc = service.documents().create(body={'title': '【AI自動生成】会議議事録'}).execute()
        doc_id = doc.get('documentId')
        
        requests = [{'insertText': {'location': {'index': 1}, 'text': summary_text}}]
        service.documents().batchUpdate(documentId=doc_id, body={'requests': requests}).execute()

        print("\n" + "★"*20)
        print("お待たせしました！ついに成功です！")
        print(f"議事録URL: https://docs.google.com/document/d/{doc_id}/edit")
        print("★"*20)

    except Exception as e:
        print(f"エラーが発生しました: {e}")

if __name__ == "__main__":
    run_all()