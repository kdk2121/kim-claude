"""
네이버 블로그 카테고리 크롤러 (Selenium 버전)
- JavaScript 렌더링 지원
- 더 안정적인 크롤링
"""

import os
import re
import time
import json
import requests
from datetime import datetime
from bs4 import BeautifulSoup

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("[WARNING] Selenium이 설치되지 않았습니다.")
    print("설치 명령어: pip install selenium webdriver-manager")

# 설정
BLOG_ID = "sonpt_official"
CATEGORY_NAME = "대표가치관"
OUTPUT_DIR = "crawled_data"
IMAGE_DIR = os.path.join(OUTPUT_DIR, "images")
DELAY_BETWEEN_REQUESTS = 2

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

class NaverBlogCrawler:
    def __init__(self, blog_id, headless=True):
        self.blog_id = blog_id
        self.driver = None
        self.headless = headless
        self.setup_directories()

    def setup_directories(self):
        """출력 디렉토리 생성"""
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        os.makedirs(IMAGE_DIR, exist_ok=True)

    def init_driver(self):
        """Selenium WebDriver 초기화"""
        if not SELENIUM_AVAILABLE:
            raise ImportError("Selenium이 설치되지 않았습니다.")

        options = Options()
        if self.headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument(f'user-agent={HEADERS["User-Agent"]}')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        print("[INFO] Chrome WebDriver 초기화 완료")

    def close_driver(self):
        """WebDriver 종료"""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def get_category_list(self):
        """블로그의 카테고리 목록 가져오기"""
        url = f"https://blog.naver.com/{self.blog_id}"
        print(f"[INFO] 블로그 메인 페이지 접근: {url}")

        self.driver.get(url)
        time.sleep(3)

        # iframe으로 전환
        try:
            iframe = self.driver.find_element(By.ID, "mainFrame")
            self.driver.switch_to.frame(iframe)
            time.sleep(1)
        except:
            pass

        # 카테고리 찾기
        categories = []
        page_source = self.driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')

        # 카테고리 링크 패턴
        category_links = soup.find_all('a', href=re.compile(r'categoryNo=\d+'))
        for link in category_links:
            href = link.get('href', '')
            name = link.get_text(strip=True)
            match = re.search(r'categoryNo=(\d+)', href)
            if match and name:
                cat_no = match.group(1)
                categories.append({
                    'name': name,
                    'categoryNo': cat_no
                })

        # iframe에서 나오기
        self.driver.switch_to.default_content()

        # 중복 제거
        seen = set()
        unique_categories = []
        for cat in categories:
            key = f"{cat['name']}_{cat['categoryNo']}"
            if key not in seen:
                seen.add(key)
                unique_categories.append(cat)

        return unique_categories

    def find_category_no(self, category_name):
        """카테고리 이름으로 번호 찾기"""
        categories = self.get_category_list()

        print(f"\n[INFO] 발견된 카테고리 목록:")
        for cat in categories:
            marker = " >>> 매칭!" if category_name in cat['name'] else ""
            print(f"  - {cat['name']} (categoryNo={cat['categoryNo']}){marker}")

            if category_name in cat['name']:
                return cat['categoryNo']

        return None

    def get_post_list_from_category(self, category_no, max_posts=200):
        """카테고리의 모든 글 목록 가져오기 (스크롤 방식)"""
        url = f"https://m.blog.naver.com/{self.blog_id}?categoryNo={category_no}"
        print(f"[INFO] 카테고리 페이지 접근: {url}")

        self.driver.get(url)
        time.sleep(3)

        posts = []
        last_count = 0
        scroll_attempts = 0
        max_scroll_attempts = 50

        while scroll_attempts < max_scroll_attempts:
            # 현재 페이지에서 글 링크 수집
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')

            # 글 링크 찾기
            post_links = soup.find_all('a', href=re.compile(rf'{self.blog_id}/\d+'))
            for link in post_links:
                href = link.get('href', '')
                match = re.search(rf'{self.blog_id}/(\d+)', href)
                if match:
                    log_no = match.group(1)
                    post_url = f"https://m.blog.naver.com/{self.blog_id}/{log_no}"
                    if post_url not in [p['url'] for p in posts]:
                        # 제목 추출 시도
                        title = ""
                        parent = link.find_parent(['div', 'li', 'article'])
                        if parent:
                            title_elem = parent.find(['h2', 'h3', 'strong', 'span'], class_=re.compile(r'title|tit'))
                            if title_elem:
                                title = title_elem.get_text(strip=True)
                        if not title:
                            title = link.get_text(strip=True)

                        posts.append({
                            'logNo': log_no,
                            'url': post_url,
                            'title': title
                        })

            current_count = len(posts)
            print(f"[INFO] 스크롤 {scroll_attempts + 1}: {current_count}개 글 발견")

            if current_count >= max_posts:
                print(f"[INFO] 최대 글 수({max_posts})에 도달")
                break

            if current_count == last_count:
                scroll_attempts += 1
                if scroll_attempts >= 3:
                    print("[INFO] 더 이상 새로운 글이 없습니다.")
                    break
            else:
                scroll_attempts = 0
                last_count = current_count

            # 스크롤 다운
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

            # "더보기" 버튼 클릭 시도
            try:
                more_buttons = self.driver.find_elements(By.XPATH, "//*[contains(text(), '더보기') or contains(text(), '더 보기')]")
                for btn in more_buttons:
                    if btn.is_displayed():
                        btn.click()
                        time.sleep(2)
                        break
            except:
                pass

        return posts[:max_posts]

    def get_post_content(self, post_url, post_index):
        """개별 글의 본문과 이미지 가져오기"""
        print(f"[INFO] 글 {post_index} 수집 중: {post_url}")

        self.driver.get(post_url)
        time.sleep(2)

        soup = BeautifulSoup(self.driver.page_source, 'html.parser')

        # 제목 추출
        title = ""
        title_selectors = [
            ('div', {'class': 'se-title-text'}),
            ('span', {'class': re.compile(r'se-fs-')}),
            ('h3', {'class': 'se_textarea'}),
            ('meta', {'property': 'og:title'}),
        ]
        for tag, attrs in title_selectors:
            elem = soup.find(tag, attrs)
            if elem:
                title = elem.get('content') if tag == 'meta' else elem.get_text(strip=True)
                if title:
                    break

        # 날짜 추출
        date = ""
        date_selectors = [
            ('p', {'class': 'blog_date'}),
            ('span', {'class': re.compile(r'date|time')}),
            ('meta', {'property': 'article:published_time'}),
        ]
        for tag, attrs in date_selectors:
            elem = soup.find(tag, attrs)
            if elem:
                date = elem.get('content') if tag == 'meta' else elem.get_text(strip=True)
                if date:
                    break

        # 본문 추출
        content = ""
        content_selectors = [
            ('div', {'class': 'se-main-container'}),
            ('div', {'id': 'postViewArea'}),
            ('div', {'class': 'post-view'}),
            ('article', {}),
        ]
        for tag, attrs in content_selectors:
            elem = soup.find(tag, attrs) if attrs else soup.find(tag)
            if elem:
                content = elem.get_text(separator='\n', strip=True)
                if content and len(content) > 50:
                    break

        # 이미지 URL 추출
        images = []

        # 방법 1: se-image 컨테이너에서 찾기
        img_containers = soup.find_all('div', {'class': re.compile(r'se-image|se-imageStrip')})
        for container in img_containers:
            for img in container.find_all('img'):
                src = img.get('data-lazy-src') or img.get('data-src') or img.get('src') or ''
                if src and ('blogfiles' in src or 'postfiles' in src or 'pstatic' in src):
                    # 원본 URL로 변환
                    if '?type=' in src:
                        src = src.split('?type=')[0]
                    if src not in images:
                        images.append(src)

        # 방법 2: 모든 이미지에서 찾기
        for img in soup.find_all('img'):
            src = img.get('data-lazy-src') or img.get('data-src') or img.get('src') or ''
            if src and ('blogfiles' in src or 'postfiles' in src) and src not in images:
                if '?type=' in src:
                    src = src.split('?type=')[0]
                images.append(src)

        return {
            'url': post_url,
            'title': title,
            'date': date,
            'content': content,
            'images': images
        }

    def download_image(self, image_url, save_path):
        """이미지 다운로드"""
        try:
            response = requests.get(image_url, headers=HEADERS, timeout=30)
            response.raise_for_status()
            with open(save_path, 'wb') as f:
                f.write(response.content)
            return True
        except Exception as e:
            print(f"[ERROR] 이미지 다운로드 실패: {e}")
            return False

    def save_data(self, posts_data):
        """수집한 데이터 저장"""
        # JSON 저장
        json_path = os.path.join(OUTPUT_DIR, "posts_data.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(posts_data, f, ensure_ascii=False, indent=2)
        print(f"[INFO] JSON 저장: {json_path}")

        # 개별 텍스트 파일 저장
        for i, post in enumerate(posts_data, 1):
            safe_title = re.sub(r'[<>:"/\\|?*]', '', post.get('title', f'post_{i}'))[:50]
            txt_path = os.path.join(OUTPUT_DIR, f"{i:03d}_{safe_title}.txt")

            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(f"제목: {post.get('title', '')}\n")
                f.write(f"날짜: {post.get('date', '')}\n")
                f.write(f"URL: {post.get('url', '')}\n")
                f.write(f"이미지 수: {len(post.get('images', []))}\n")
                f.write("=" * 50 + "\n\n")
                f.write(post.get('content', ''))

        # 요약 마크다운
        summary_path = os.path.join(OUTPUT_DIR, "SUMMARY.md")
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(f"# 네이버 블로그 크롤링 결과\n\n")
            f.write(f"- 블로그 ID: {self.blog_id}\n")
            f.write(f"- 카테고리: {CATEGORY_NAME}\n")
            f.write(f"- 수집 글 수: {len(posts_data)}개\n")
            f.write(f"- 수집 일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("## 글 목록\n\n")
            for i, post in enumerate(posts_data, 1):
                f.write(f"### {i}. {post.get('title', '제목 없음')}\n")
                f.write(f"- 날짜: {post.get('date', '')}\n")
                f.write(f"- 이미지: {len(post.get('images', []))}개\n\n")

        print(f"[INFO] 요약 저장: {summary_path}")

    def crawl(self, category_name=None, category_no=None):
        """메인 크롤링 실행"""
        try:
            self.init_driver()

            # 카테고리 번호 확인
            if not category_no:
                if category_name:
                    category_no = self.find_category_no(category_name)
                else:
                    category_no = self.find_category_no(CATEGORY_NAME)

            if not category_no:
                print("[ERROR] 카테고리를 찾을 수 없습니다.")
                manual = input("카테고리 번호 직접 입력 (또는 Enter로 종료): ")
                if manual.strip().isdigit():
                    category_no = manual.strip()
                else:
                    return

            print(f"\n[INFO] 카테고리 번호: {category_no}")

            # 글 목록 수집
            print("\n[STEP 1] 글 목록 수집...")
            posts = self.get_post_list_from_category(category_no)
            print(f"[INFO] 총 {len(posts)}개 글 발견")

            if not posts:
                print("[ERROR] 글을 찾을 수 없습니다.")
                return

            # 본문 수집
            print("\n[STEP 2] 본문 및 이미지 수집...")
            posts_data = []

            for i, post in enumerate(posts, 1):
                post_data = self.get_post_content(post['url'], i)
                posts_data.append(post_data)

                # 이미지 다운로드
                for j, img_url in enumerate(post_data.get('images', []), 1):
                    img_ext = os.path.splitext(img_url.split('?')[0])[1] or '.jpg'
                    img_filename = f"post_{i:03d}_img_{j:02d}{img_ext}"
                    img_path = os.path.join(IMAGE_DIR, img_filename)

                    if self.download_image(img_url, img_path):
                        print(f"  [IMG] {img_filename}")

                time.sleep(DELAY_BETWEEN_REQUESTS)

                if i % 10 == 0:
                    print(f"[PROGRESS] {i}/{len(posts)} ({i/len(posts)*100:.1f}%)")

            # 저장
            print("\n[STEP 3] 데이터 저장...")
            self.save_data(posts_data)

            print("\n" + "=" * 60)
            print("크롤링 완료!")
            print(f"- 수집된 글: {len(posts_data)}개")
            print(f"- 저장 위치: {os.path.abspath(OUTPUT_DIR)}")
            print("=" * 60)

        finally:
            self.close_driver()

def main():
    print("=" * 60)
    print("네이버 블로그 카테고리 크롤러 (Selenium)")
    print("=" * 60)

    if not SELENIUM_AVAILABLE:
        print("\n[ERROR] 필요한 패키지를 먼저 설치하세요:")
        print("pip install selenium webdriver-manager beautifulsoup4 requests")
        return

    crawler = NaverBlogCrawler(BLOG_ID, headless=False)  # headless=False로 브라우저 표시
    crawler.crawl(CATEGORY_NAME)

if __name__ == "__main__":
    main()
