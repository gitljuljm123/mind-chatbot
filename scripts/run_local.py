"""run.bat에서 실행하는 로컬 서버."""
import threading
import webbrowser
from urllib.request import urlopen

import uvicorn

from backend.chatbot.openai_chat import enabled
from backend.main import app
from backend.services.test_catalog import load_tests


def main():
    url = "http://127.0.0.1:8008/"
    if not load_tests():
        raise SystemExit("data/tests 폴더에 테스트 JSON이 없습니다.")
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8008, access_log=False))
    stopped = threading.Event()

    def open_browser():
        while not stopped.wait(0.2):
            if server.started:
                try:
                    with urlopen(url + "api/health", timeout=5) as response:
                        ready = response.status == 200
                    if ready and webbrowser.open(url):
                        print("브라우저 열기 요청 완료", flush=True)
                        return
                except (OSError, webbrowser.Error):
                    pass
                print("브라우저에서 직접 열어 주세요.", url, flush=True)
                return

    print("일반 대화는 OpenAI로 전송되며 비용이 발생합니다." if enabled() else
          "AI 미연결. API 키와 사용 한도 설정을 확인하세요. 언어 분석과 테스트는 이용할 수 있습니다.")
    print("마음의 언어", url, "종료하려면 이 창에서 Ctrl+C를 누르세요.", flush=True)
    threading.Thread(target=open_browser, daemon=True).start()
    try:
        server.run()
    except SystemExit as error:
        if error.code:
            print("8008 포트 사용 여부와 위의 서버 오류를 확인하세요.")
        raise
    finally:
        stopped.set()


if __name__ == "__main__":
    main()
