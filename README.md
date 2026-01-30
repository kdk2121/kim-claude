# 네이버 블로그 크롤러

특정 네이버 블로그의 카테고리 전체 글을 수집하는 도구입니다.

## 기능

- 특정 블로그의 특정 카테고리 전체 글 수집
- 본문 텍스트 저장
- 이미지 원본 다운로드
- JSON + 개별 텍스트 파일로 저장

## 설치

```bash
# Windows
install.bat

# 또는 직접 설치
pip install -r requirements.txt
```

## 사용법

### 1. 설정 변경

`naver_blog_crawler.py` 또는 `naver_blog_crawler_selenium.py` 파일을 열어 아래 설정을 변경하세요:

```python
BLOG_ID = "sonpt_official"        # 블로그 ID
CATEGORY_NAME = "대표가치관"      # 카테고리 이름
```

### 2. 실행

```bash
# 기본 버전 (requests + BeautifulSoup)
python naver_blog_crawler.py

# Selenium 버전 (더 안정적, JavaScript 렌더링 지원)
python naver_blog_crawler_selenium.py
```

### 3. 결과

`crawled_data/` 폴더에 저장됩니다:

```
crawled_data/
├── posts_data.json      # 전체 데이터 (JSON)
├── SUMMARY.md           # 요약 마크다운
├── 001_글제목.txt        # 개별 글 텍스트
├── 002_글제목.txt
├── ...
└── images/              # 이미지 폴더
    ├── post_001_img_01.jpg
    ├── post_001_img_02.jpg
    └── ...
```

## 카테고리 번호 직접 확인하는 방법

자동으로 카테고리를 찾지 못할 경우:

1. 브라우저에서 블로그 접속
2. 원하는 카테고리를 **우클릭** → **링크 주소 복사**
3. 붙여넣기하면 URL에 `categoryNo=숫자` 부분이 있음
4. 그 숫자를 프로그램 실행 시 입력

## 주의사항

- 네이버 서버에 부담을 주지 않도록 요청 간 딜레이가 설정되어 있습니다
- 대량 크롤링 시 IP 차단될 수 있습니다
- 저작권에 유의하세요 (개인 학습/백업 목적으로만 사용)

## 문제 해결

### Selenium 버전이 작동하지 않을 때

1. Chrome 브라우저가 설치되어 있는지 확인
2. `headless=False`로 설정하여 브라우저 창 확인
3. VPN 사용 시 끄고 시도

### 글이 수집되지 않을 때

1. 블로그 ID가 정확한지 확인
2. 해당 카테고리가 비공개가 아닌지 확인
3. 카테고리 번호를 직접 입력해 시도
