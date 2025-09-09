import time
import google.generativeai as genai
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

# --- 설정 부분 ---
# 사용자의 Gemini API 키를 여기에 입력하세요.
GEMINI_API_KEY = 'AIzaSyCrrBqnnk0TrpZMYOlfMlguiRLU9q342n4'
# Chrome WebDriver의 전체 경로를 지정하세요.
CHROME_DRIVER_PATH = '/Users/mac/Downloads/chromedriver-mac-arm64/chromedriver'
# 네이버 아이디를 입력하세요.
NAVER_ID = 'slwhpddl'
# --- 설정 끝 ---


def generate_post_with_gemini(api_key, topic):
    """
    Gemini API를 사용하여 블로그 제목과 본문을 생성합니다.
    """
    print(f"Gemini API를 사용하여 '{topic}'에 대한 블로그 글을 생성합니다...")
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        
        prompt = f"""
        블로그 포스트를 작성해 줘.
        주제: {topic}
        
        요구사항:
        1. 블로그 제목과 본문을 생성해 줘.
        2. 제목은 1~2 문장으로 매력적이고 검색에 잘 걸리도록 만들어 줘.
        3. 본문은 서론, 본론, 결론의 구조를 갖추고, 여러 문단으로 구성해 줘.
        4. 독자가 읽기 쉽도록 줄 바꿈을 적절히 사용하고, 이모티콘도 한두 개 추가해 줘.
        5. 마지막에는 "---" 구분선을 사용해서 제목과 본문을 명확히 분리해 줘. 
        
        예시 출력 형식:
        [제목]
        여기에 생성된 제목
        ---
        [본문]
        여기에 생성된 본문
        """
        
        response = model.generate_content(prompt)
        
        # 응답 텍스트에서 제목과 본문 분리
        parts = response.text.split('---')
        title = parts[0].replace('[제목]', '').strip()
        content = parts[1].replace('[본문]', '').strip()
        
        print("AI가 블로그 글 생성을 완료했습니다.")
        return title, content
        
    except Exception as e:
        print(f"Gemini API 연동 중 오류가 발생했습니다: {e}")
        return None, None

def main():
    """
    메인 함수
    """
    # 1. AI를 사용하여 콘텐츠 생성
    blog_topic = input("블로그 글의 주제를 입력해주세요 (예: 오늘 날씨): ")
    if not blog_topic:
        print("주제가 입력되지 않았습니다. 프로그램을 종료합니다.")
        return

    title, content = generate_post_with_gemini(GEMINI_API_KEY, blog_topic)
    
    if not title or not content:
        print("글 생성에 실패하여 자동화를 시작할 수 없습니다.")
        return
        
    print("\n--- 생성된 글 미리보기 ---")
    print(f"제목: {title}")
    print(f"본문: {content[:100]}...") # 본문 일부만 표시
    print("------------------------\n")
    
    proceed = input("위 내용으로 블로그에 글을 작성할까요? (y/n): ")
    if proceed.lower() != 'y':
        print("작업을 취소했습니다.")
        return

    # 2. 셀레니움으로 블로그 자동화 시작
    options = Options()
    # options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    service = Service(CHROME_DRIVER_PATH)
    driver = webdriver.Chrome(service=service, options=options)

    print("네이버 로그인 페이지로 이동합니다.")
    driver.get('https://nid.naver.com/nidlogin.login')

    print("로그인 페이지에 접속했습니다. 직접 로그인해주세요.")
    print("로그인이 완료되면 Enter 키를 눌러주세요...")
    input()

    print("로그인 완료. 자동화를 계속 진행합니다.")
    
    write_url = f"https://blog.naver.com/{NAVER_ID}?Redirect=Write"
    print(f"블로그 글쓰기 페이지로 이동합니다: {write_url}")
    driver.get(write_url)

    try:
        WebDriverWait(driver, 10).until(
            EC.frame_to_be_available_and_switch_to_it((By.ID, "mainFrame"))
        )
        print("스마트에디터 iframe으로 성공적으로 전환했습니다.")
    except Exception as e:
        print(f"iframe을 찾거나 전환할 수 없습니다: {e}")
        driver.quit()
        return

    try:
        title_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".se-title-text .se-text-paragraph"))
        )
        print(f"제목을 입력합니다...")
        actions = ActionChains(driver)
        actions.move_to_element(title_input).click().send_keys(title).perform()
        time.sleep(1)
    except Exception as e:
        print(f"제목 입력란에 ActionChains를 사용하여 입력할 수 없습니다: {e}")
        driver.quit()
        return

    try:
        content_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".se-module-text .se-text-paragraph"))
        )
        print(f"본문을 입력합니다...")
        actions = ActionChains(driver)
        # 본문은 여러 줄일 수 있으므로, 줄바꿈을 처리하며 입력합니다.
        for line in content.split('\n'):
            actions.send_keys(line).send_keys('\n')
        actions.perform()
        time.sleep(1)
    except Exception as e:
        print(f"본문 입력란에 ActionChains를 사용하여 입력할 수 없습니다: {e}")
        driver.quit()
        return

    print("\n자동 입력이 완료되었습니다.")
    print("브라우저를 종료하지 않습니다. 내용을 확인하고 직접 [발행] 버튼을 눌러주세요.")


if __name__ == '__main__':
    main()