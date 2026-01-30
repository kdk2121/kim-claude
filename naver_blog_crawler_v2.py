"""
네이버 블로그 크롤러 v2
- PC 버전 URL + iframe 처리
- 여러 URL 패턴 시도
"""

import os
import re
import time
import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# 설정
BLOG_ID = "sonpt_official"
CATEGORY_NO = "37"
CATEGORY_NAME = "대표가치관"
OUTPUT_DIR = "crawled_data"
IMAGE_DIR = os.path.join(OUTPUT_DIR, "images")
DELAY = 1.5

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

def setup():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(IMAGE_DIR, exist_ok=True)
    print(f"[INFO] 출력 폴더: {OUTPUT_DIR}")

def get_post_list_method1():
    """방법 1: PC PostList.naver에서 iframe src 추출"""
    posts = []
    page = 1

    while page <= 20:  # 최대 20페이지
        url = f"https://blog.naver.com/PostList.naver?blogId={BLOG_ID}&categoryNo={CATEGORY_NO}&from=postList&currentPage={page}"
        print(f"[방법1] 페이지 {page}: {url}")

        try:
            res = requests.get(url, headers=HEADERS, timeout=30)
            soup = BeautifulSoup(res.text, 'html.parser')

            # iframe src에서 실제 컨텐츠 URL 찾기
            iframe = soup.find('iframe', id='mainFrame')
            if iframe and iframe.get('src'):
                iframe_url = "https://blog.naver.com" + iframe.get('src')
                print(f"  iframe URL: {iframe_url}")

                res2 = requests.get(iframe_url, headers=HEADERS, timeout=30)
                soup2 = BeautifulSoup(res2.text, 'html.parser')

                # 글 링크 찾기
                found = 0
                for a in soup2.find_all('a', href=True):
                    href = a['href']
                    match = re.search(r'/(\d{12,})', href)
                    if match:
                        log_no = match.group(1)
                        post_url = f"https://m.blog.naver.com/{BLOG_ID}/{log_no}"
                        if post_url not in [p['url'] for p in posts]:
                            posts.append({'logNo': log_no, 'url': post_url})
                            found += 1

                print(f"  발견: {found}개 (총 {len(posts)}개)")

                if found == 0:
                    break
            else:
                print("  iframe 없음")
                break

            page += 1
            time.sleep(DELAY)

        except Exception as e:
            print(f"  에러: {e}")
            break

    return posts

def get_post_list_method2():
    """방법 2: 모바일 카테고리 페이지에서 직접 추출"""
    posts = []

    url = f"https://m.blog.naver.com/{BLOG_ID}?categoryNo={CATEGORY_NO}"
    print(f"[방법2] 모바일: {url}")

    try:
        res = requests.get(url, headers=HEADERS, timeout=30)
        soup = BeautifulSoup(res.text, 'html.parser')

        # JSON 데이터에서 글 목록 추출 시도
        scripts = soup.find_all('script')
        for script in scripts:
            text = script.string or ''
            # logNo 패턴 찾기
            matches = re.findall(r'"logNo"\s*:\s*"?(\d+)"?', text)
            for log_no in matches:
                post_url = f"https://m.blog.naver.com/{BLOG_ID}/{log_no}"
                if post_url not in [p['url'] for p in posts]:
                    posts.append({'logNo': log_no, 'url': post_url})

        # HTML에서도 찾기
        for a in soup.find_all('a', href=re.compile(rf'{BLOG_ID}/\d+')):
            match = re.search(rf'{BLOG_ID}/(\d+)', a['href'])
            if match:
                log_no = match.group(1)
                post_url = f"https://m.blog.naver.com/{BLOG_ID}/{log_no}"
                if post_url not in [p['url'] for p in posts]:
                    posts.append({'logNo': log_no, 'url': post_url})

        print(f"  발견: {len(posts)}개")

    except Exception as e:
        print(f"  에러: {e}")

    return posts

def get_post_list_method3():
    """방법 3: PostTitleListAsync API 사용"""
    posts = []
    page = 1

    while page <= 10:
        url = f"https://blog.naver.com/PostTitleListAsync.naver?blogId={BLOG_ID}&categoryNo={CATEGORY_NO}&currentPage={page}&countPerPage=30"
        print(f"[방법3] API 페이지 {page}")

        try:
            res = requests.get(url, headers=HEADERS, timeout=30)
            text = res.text

            # logNo 추출
            matches = re.findall(r'"logNo"\s*:\s*"?(\d+)"?', text)
            found = 0
            for log_no in matches:
                post_url = f"https://m.blog.naver.com/{BLOG_ID}/{log_no}"
                if post_url not in [p['url'] for p in posts]:
                    posts.append({'logNo': log_no, 'url': post_url})
                    found += 1

            print(f"  발견: {found}개 (총 {len(posts)}개)")

            if found == 0:
                break

            page += 1
            time.sleep(DELAY)

        except Exception as e:
            print(f"  에러: {e}")
            break

    return posts

def get_post_content(post_url, index):
    """글 본문 및 이미지 추출"""
    print(f"[{index}] {post_url}")

    try:
        res = requests.get(post_url, headers=HEADERS, timeout=30)
        soup = BeautifulSoup(res.text, 'html.parser')

        # 제목
        title = ""
        for selector in [
            ('meta', {'property': 'og:title'}),
            ('div', {'class': 'se-title-text'}),
            ('span', {'class': re.compile(r'se-fs-')}),
        ]:
            elem = soup.find(selector[0], selector[1])
            if elem:
                title = elem.get('content', '') or elem.get_text(strip=True)
                if title:
                    break

        # 날짜
        date = ""
        for selector in [
            ('meta', {'property': 'article:published_time'}),
            ('p', {'class': 'blog_date'}),
            ('span', {'class': re.compile(r'date')}),
        ]:
            elem = soup.find(selector[0], selector[1])
            if elem:
                date = elem.get('content', '') or elem.get_text(strip=True)
                if date:
                    break

        # 본문
        content = ""
        for selector in [
            ('div', {'class': 'se-main-container'}),
            ('div', {'id': 'postViewArea'}),
            ('div', {'class': 'post_ct'}),
        ]:
            elem = soup.find(selector[0], selector[1])
            if elem:
                content = elem.get_text(separator='\n', strip=True)
                if len(content) > 50:
                    break

        # 이미지
        images = []
        for img in soup.find_all('img'):
            src = img.get('data-lazy-src') or img.get('data-src') or img.get('src') or ''
            if src and ('blogfiles' in src or 'postfiles' in src or 'pstatic.net' in src):
                if '?type=' in src:
                    src = src.split('?type=')[0]
                if src.startswith('//'):
                    src = 'https:' + src
                if src not in images:
                    images.append(src)

        print(f"    제목: {title[:30]}... | 이미지: {len(images)}개")

        return {
            'url': post_url,
            'title': title,
            'date': date,
            'content': content,
            'images': images
        }

    except Exception as e:
        print(f"    에러: {e}")
        return {'url': post_url, 'title': '', 'date': '', 'content': '', 'images': [], 'error': str(e)}

def download_image(url, path):
    try:
        res = requests.get(url, headers=HEADERS, timeout=30)
        with open(path, 'wb') as f:
            f.write(res.content)
        return True
    except:
        return False

def save_data(posts_data):
    # JSON
    with open(os.path.join(OUTPUT_DIR, "posts_data.json"), 'w', encoding='utf-8') as f:
        json.dump(posts_data, f, ensure_ascii=False, indent=2)

    # 개별 텍스트
    for i, post in enumerate(posts_data, 1):
        safe_title = re.sub(r'[<>:"/\\|?*]', '', post.get('title', f'post_{i}'))[:50]
        with open(os.path.join(OUTPUT_DIR, f"{i:03d}_{safe_title}.txt"), 'w', encoding='utf-8') as f:
            f.write(f"제목: {post.get('title', '')}\n")
            f.write(f"날짜: {post.get('date', '')}\n")
            f.write(f"URL: {post.get('url', '')}\n")
            f.write(f"이미지: {len(post.get('images', []))}개\n")
            f.write("=" * 50 + "\n\n")
            f.write(post.get('content', ''))

    # 요약
    with open(os.path.join(OUTPUT_DIR, "SUMMARY.md"), 'w', encoding='utf-8') as f:
        f.write(f"# 크롤링 결과\n\n")
        f.write(f"- 블로그: {BLOG_ID}\n")
        f.write(f"- 카테고리: {CATEGORY_NAME} (No.{CATEGORY_NO})\n")
        f.write(f"- 글 수: {len(posts_data)}개\n")
        f.write(f"- 일시: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write("## 목록\n\n")
        for i, p in enumerate(posts_data, 1):
            f.write(f"{i}. **{p.get('title', '제목없음')}**\n")
            f.write(f"   - {p.get('date', '')} | 이미지 {len(p.get('images',[]))}개\n\n")

    print(f"\n[저장 완료] {OUTPUT_DIR}/")

def main():
    print("=" * 60)
    print("네이버 블로그 크롤러 v2")
    print(f"블로그: {BLOG_ID} | 카테고리: {CATEGORY_NAME} (No.{CATEGORY_NO})")
    print("=" * 60)

    setup()

    # 글 목록 수집 (여러 방법 시도)
    print("\n[STEP 1] 글 목록 수집")
    posts = []

    posts = get_post_list_method3()  # API 방식 먼저
    if not posts:
        posts = get_post_list_method1()  # iframe 방식
    if not posts:
        posts = get_post_list_method2()  # 모바일 방식

    if not posts:
        print("\n[ERROR] 글을 찾지 못했습니다.")
        print("Selenium 버전(naver_blog_crawler_selenium.py)을 사용해주세요.")
        return

    print(f"\n총 {len(posts)}개 글 발견")

    # 본문 수집
    print("\n[STEP 2] 본문 수집")
    posts_data = []

    for i, post in enumerate(posts, 1):
        data = get_post_content(post['url'], i)
        posts_data.append(data)

        # 이미지 다운로드
        for j, img_url in enumerate(data.get('images', []), 1):
            ext = os.path.splitext(img_url.split('?')[0])[1] or '.jpg'
            img_path = os.path.join(IMAGE_DIR, f"post_{i:03d}_img_{j:02d}{ext}")
            if download_image(img_url, img_path):
                print(f"      [IMG] {os.path.basename(img_path)}")

        time.sleep(DELAY)

        if i % 10 == 0:
            print(f"--- 진행: {i}/{len(posts)} ({i/len(posts)*100:.0f}%) ---")

    # 저장
    print("\n[STEP 3] 저장")
    save_data(posts_data)

    print("\n" + "=" * 60)
    print(f"완료! {len(posts_data)}개 글 수집")
    print("=" * 60)

if __name__ == "__main__":
    main()
