"""
네이버 블로그 카테고리 크롤러
- 특정 블로그의 특정 카테고리 전체 글 수집
- 본문 텍스트 + 이미지 다운로드
"""

import os
import re
import time
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
from datetime import datetime

# 설정
BLOG_ID = "sonpt_official"
CATEGORY_NAME = "대표가치관"  # 찾고자 하는 카테고리 이름
CATEGORY_NO = "37"  # 직접 지정된 카테고리 번호
OUTPUT_DIR = "crawled_data"
IMAGE_DIR = os.path.join(OUTPUT_DIR, "images")
DELAY_BETWEEN_REQUESTS = 1  # 요청 간 딜레이 (초)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://m.blog.naver.com/"
}

def setup_directories():
    """출력 디렉토리 생성"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(IMAGE_DIR, exist_ok=True)
    print(f"[INFO] 출력 디렉토리 생성: {OUTPUT_DIR}")

def get_category_list(blog_id):
    """블로그의 카테고리 목록 가져오기"""
    url = f"https://m.blog.naver.com/{blog_id}"
    print(f"[INFO] 블로그 메인 페이지 접근: {url}")

    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # 카테고리 링크 찾기 (여러 패턴 시도)
        categories = []

        # 패턴 1: 카테고리 메뉴에서 찾기
        category_links = soup.find_all('a', href=re.compile(r'categoryNo=\d+'))
        for link in category_links:
            href = link.get('href', '')
            name = link.get_text(strip=True)
            match = re.search(r'categoryNo=(\d+)', href)
            if match and name:
                cat_no = match.group(1)
                categories.append({
                    'name': name,
                    'categoryNo': cat_no,
                    'url': f"https://m.blog.naver.com/{blog_id}?categoryNo={cat_no}"
                })

        # 중복 제거
        seen = set()
        unique_categories = []
        for cat in categories:
            if cat['categoryNo'] not in seen:
                seen.add(cat['categoryNo'])
                unique_categories.append(cat)

        return unique_categories
    except Exception as e:
        print(f"[ERROR] 카테고리 목록 가져오기 실패: {e}")
        return []

def find_category_no(blog_id, category_name):
    """카테고리 이름으로 번호 찾기"""
    categories = get_category_list(blog_id)

    print(f"\n[INFO] 발견된 카테고리 목록:")
    for cat in categories:
        print(f"  - {cat['name']} (categoryNo={cat['categoryNo']})")
        if category_name in cat['name']:
            print(f"  >>> '{category_name}' 매칭됨!")
            return cat['categoryNo']

    return None

def get_post_list_from_category(blog_id, category_no, max_pages=100):
    """카테고리의 모든 글 목록 가져오기"""
    posts = []
    page = 1

    while page <= max_pages:
        # 모바일 버전 URL 사용
        url = f"https://m.blog.naver.com/PostList.naver?blogId={blog_id}&categoryNo={category_no}&currentPage={page}"
        print(f"[INFO] 글 목록 페이지 {page} 수집 중: {url}")

        try:
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            # 글 링크 찾기 (여러 패턴 시도)
            found_posts = []

            # 패턴 1: logNo가 포함된 링크
            post_links = soup.find_all('a', href=re.compile(rf'{blog_id}/\d+'))
            for link in post_links:
                href = link.get('href', '')
                match = re.search(rf'{blog_id}/(\d+)', href)
                if match:
                    log_no = match.group(1)
                    post_url = f"https://m.blog.naver.com/{blog_id}/{log_no}"
                    if post_url not in [p['url'] for p in found_posts]:
                        found_posts.append({
                            'logNo': log_no,
                            'url': post_url
                        })

            # 패턴 2: PostView 형식
            post_links = soup.find_all('a', href=re.compile(r'logNo=\d+'))
            for link in post_links:
                href = link.get('href', '')
                match = re.search(r'logNo=(\d+)', href)
                if match:
                    log_no = match.group(1)
                    post_url = f"https://m.blog.naver.com/{blog_id}/{log_no}"
                    if post_url not in [p['url'] for p in found_posts]:
                        found_posts.append({
                            'logNo': log_no,
                            'url': post_url
                        })

            if not found_posts:
                print(f"[INFO] 페이지 {page}에서 더 이상 글을 찾을 수 없습니다.")
                break

            # 이미 수집된 글인지 확인
            new_posts = [p for p in found_posts if p['url'] not in [existing['url'] for existing in posts]]
            if not new_posts:
                print(f"[INFO] 페이지 {page}에서 새로운 글이 없습니다. 수집 완료.")
                break

            posts.extend(new_posts)
            print(f"[INFO] 페이지 {page}에서 {len(new_posts)}개 글 발견 (총 {len(posts)}개)")

            page += 1
            time.sleep(DELAY_BETWEEN_REQUESTS)

        except Exception as e:
            print(f"[ERROR] 페이지 {page} 수집 실패: {e}")
            break

    return posts

def get_post_content(post_url, post_index):
    """개별 글의 본문과 이미지 가져오기"""
    print(f"[INFO] 글 {post_index} 수집 중: {post_url}")

    try:
        response = requests.get(post_url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # 제목 추출
        title = ""
        title_selectors = [
            ('span', {'class': re.compile(r'se-fs-')}),
            ('div', {'class': 'se-title-text'}),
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
            ('span', {'class': 'se_publishDate'}),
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
            ('div', {'class': 'se_component_wrap'}),
        ]
        for tag, attrs in content_selectors:
            elem = soup.find(tag, attrs)
            if elem:
                content = elem.get_text(separator='\n', strip=True)
                if content:
                    break

        # 이미지 URL 추출
        images = []
        img_containers = soup.find_all('div', {'class': re.compile(r'se-image|se-imageStrip')})
        for container in img_containers:
            img_tags = container.find_all('img')
            for img in img_tags:
                src = img.get('data-lazy-src') or img.get('src') or ''
                if src and 'blogfiles' in src:
                    # 원본 이미지 URL로 변환
                    if '?type=' in src:
                        src = src.split('?type=')[0]
                    images.append(src)

        # 추가 이미지 찾기
        all_imgs = soup.find_all('img', src=re.compile(r'postfiles|blogfiles'))
        for img in all_imgs:
            src = img.get('data-lazy-src') or img.get('src') or ''
            if src and src not in images:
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

    except Exception as e:
        print(f"[ERROR] 글 수집 실패: {e}")
        return {
            'url': post_url,
            'title': '',
            'date': '',
            'content': '',
            'images': [],
            'error': str(e)
        }

def download_image(image_url, save_path):
    """이미지 다운로드"""
    try:
        response = requests.get(image_url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        with open(save_path, 'wb') as f:
            f.write(response.content)
        return True
    except Exception as e:
        print(f"[ERROR] 이미지 다운로드 실패: {image_url} - {e}")
        return False

def save_post_data(posts_data):
    """수집한 데이터 저장"""
    # JSON으로 전체 데이터 저장
    json_path = os.path.join(OUTPUT_DIR, "posts_data.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(posts_data, f, ensure_ascii=False, indent=2)
    print(f"[INFO] JSON 데이터 저장: {json_path}")

    # 개별 글을 텍스트 파일로 저장
    for i, post in enumerate(posts_data, 1):
        # 파일명에 사용할 수 없는 문자 제거
        safe_title = re.sub(r'[<>:"/\\|?*]', '', post.get('title', f'post_{i}'))[:50]
        txt_path = os.path.join(OUTPUT_DIR, f"{i:03d}_{safe_title}.txt")

        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(f"제목: {post.get('title', '')}\n")
            f.write(f"날짜: {post.get('date', '')}\n")
            f.write(f"URL: {post.get('url', '')}\n")
            f.write(f"이미지 수: {len(post.get('images', []))}\n")
            f.write("=" * 50 + "\n\n")
            f.write(post.get('content', ''))

        print(f"[INFO] 텍스트 저장: {txt_path}")

    # 요약 마크다운 파일 생성
    summary_path = os.path.join(OUTPUT_DIR, "SUMMARY.md")
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(f"# 네이버 블로그 크롤링 결과\n\n")
        f.write(f"- 블로그 ID: {BLOG_ID}\n")
        f.write(f"- 카테고리: {CATEGORY_NAME}\n")
        f.write(f"- 수집 글 수: {len(posts_data)}개\n")
        f.write(f"- 수집 일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("## 글 목록\n\n")

        for i, post in enumerate(posts_data, 1):
            f.write(f"### {i}. {post.get('title', '제목 없음')}\n")
            f.write(f"- 날짜: {post.get('date', '날짜 없음')}\n")
            f.write(f"- URL: {post.get('url', '')}\n")
            f.write(f"- 이미지: {len(post.get('images', []))}개\n\n")

    print(f"[INFO] 요약 저장: {summary_path}")

def main():
    """메인 실행 함수"""
    print("=" * 60)
    print("네이버 블로그 카테고리 크롤러")
    print("=" * 60)

    setup_directories()

    # 1. 카테고리 번호 사용
    category_no = CATEGORY_NO
    print(f"\n[STEP 1] 카테고리 번호 {category_no} 사용 ('{CATEGORY_NAME}')")

    # 2. 글 목록 수집
    print(f"\n[STEP 2] 카테고리 글 목록 수집...")
    posts = get_post_list_from_category(BLOG_ID, category_no)
    print(f"[INFO] 총 {len(posts)}개 글 발견")

    if not posts:
        print("[ERROR] 글을 찾을 수 없습니다.")
        return

    # 3. 각 글의 본문 및 이미지 수집
    print(f"\n[STEP 3] 글 본문 및 이미지 수집...")
    posts_data = []

    for i, post in enumerate(posts, 1):
        post_data = get_post_content(post['url'], i)
        posts_data.append(post_data)

        # 이미지 다운로드
        for j, img_url in enumerate(post_data.get('images', []), 1):
            img_ext = os.path.splitext(img_url.split('?')[0])[1] or '.jpg'
            img_filename = f"post_{i:03d}_img_{j:02d}{img_ext}"
            img_path = os.path.join(IMAGE_DIR, img_filename)

            if download_image(img_url, img_path):
                print(f"  [IMG] {img_filename} 다운로드 완료")

        time.sleep(DELAY_BETWEEN_REQUESTS)

        # 진행률 표시
        if i % 10 == 0:
            print(f"[PROGRESS] {i}/{len(posts)} 완료 ({i/len(posts)*100:.1f}%)")

    # 4. 데이터 저장
    print(f"\n[STEP 4] 데이터 저장...")
    save_post_data(posts_data)

    print("\n" + "=" * 60)
    print("크롤링 완료!")
    print(f"- 수집된 글: {len(posts_data)}개")
    print(f"- 저장 위치: {os.path.abspath(OUTPUT_DIR)}")
    print("=" * 60)

if __name__ == "__main__":
    main()
