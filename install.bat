@echo off
echo ========================================
echo 네이버 블로그 크롤러 설치
echo ========================================
echo.

echo [1/2] Python 패키지 설치 중...
pip install -r requirements.txt

echo.
echo [2/2] 설치 완료!
echo.
echo 사용법:
echo   기본 버전: python naver_blog_crawler.py
echo   Selenium 버전: python naver_blog_crawler_selenium.py
echo.
pause
