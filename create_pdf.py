#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# 한글 폰트 등록
pdfmetrics.registerFont(TTFont('Korean', '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'))

# 문서 생성
doc = SimpleDocTemplate(
    '/home/user/kim-claude/CLAUDE_CODE_GUIDE.pdf',
    pagesize=A4,
    rightMargin=20*mm,
    leftMargin=20*mm,
    topMargin=20*mm,
    bottomMargin=20*mm
)

# 스타일 정의
styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    'Title',
    fontName='Korean',
    fontSize=22,
    textColor=HexColor('#003366'),
    alignment=TA_CENTER,
    spaceAfter=5*mm
)

subtitle_style = ParagraphStyle(
    'Subtitle',
    fontName='Korean',
    fontSize=12,
    textColor=HexColor('#808080'),
    alignment=TA_CENTER,
    spaceAfter=10*mm
)

chapter_style = ParagraphStyle(
    'Chapter',
    fontName='Korean',
    fontSize=14,
    textColor=HexColor('#0066CC'),
    spaceBefore=8*mm,
    spaceAfter=3*mm
)

section_style = ParagraphStyle(
    'Section',
    fontName='Korean',
    fontSize=11,
    textColor=HexColor('#333333'),
    spaceBefore=3*mm,
    spaceAfter=2*mm
)

body_style = ParagraphStyle(
    'Body',
    fontName='Korean',
    fontSize=10,
    textColor=HexColor('#000000'),
    leading=14,
    spaceAfter=3*mm
)

code_style = ParagraphStyle(
    'Code',
    fontName='Korean',
    fontSize=9,
    textColor=HexColor('#3C3C3C'),
    backColor=HexColor('#F5F5F5'),
    leftIndent=5*mm,
    rightIndent=5*mm,
    spaceBefore=2*mm,
    spaceAfter=3*mm,
    leading=12
)

highlight_style = ParagraphStyle(
    'Highlight',
    fontName='Korean',
    fontSize=10,
    textColor=HexColor('#0066CC'),
    spaceAfter=3*mm
)

# 내용 구성
story = []

# 제목
story.append(Paragraph('클로드 코드 효과적 활용 가이드', title_style))
story.append(Paragraph('최선의 결과물을 이끌어내는 질문법', subtitle_style))
story.append(Spacer(1, 10*mm))

# 1. 단계별로 명확하게 요청하기
story.append(Paragraph('1. 단계별로 명확하게 요청하기', chapter_style))
story.append(Paragraph('❌ 안 좋은 예:', section_style))
story.append(Paragraph('유튜브 채널 만들어줘', code_style))
story.append(Paragraph('✅ 좋은 예:', section_style))
story.append(Paragraph('''1단계: 이 블로그(sonpt_official)의 "대표가치관" 카테고리 글 전체를 크롤링해줘<br/>
2단계: 크롤링한 내용을 분석해서 유튜브 콘텐츠 기획안을 만들어줘<br/>
3단계: 최신 유튜브 트렌드 100개 이상 분석해서 기획안을 보완해줘''', code_style))
story.append(Paragraph('→ 단계를 나누면 각 단계에서 피드백을 줄 수 있고, 방향 수정이 가능합니다.', highlight_style))

# 2. 구체적인 숫자와 기준 제시하기
story.append(Paragraph('2. 구체적인 숫자와 기준 제시하기', chapter_style))
story.append(Paragraph('❌ 안 좋은 예:', section_style))
story.append(Paragraph('트렌드 분석해줘', code_style))
story.append(Paragraph('✅ 좋은 예:', section_style))
story.append(Paragraph('''유튜브 트렌드 100개 이상 분석해줘<br/>
2025-2026 알고리즘 변화, 피트니스 채널 성공 전략 포함해서''', code_style))
story.append(Paragraph('→ "많이", "충분히" 대신 숫자로 기준을 명시하세요.', highlight_style))

# 3. 최종 산출물 형태를 명확히 하기
story.append(Paragraph('3. 최종 산출물 형태를 명확히 하기', chapter_style))
story.append(Paragraph('❌ 안 좋은 예:', section_style))
story.append(Paragraph('유튜브 대본 써줘', code_style))
story.append(Paragraph('✅ 좋은 예:', section_style))
story.append(Paragraph('''시리즈 1 전체 대본 작성해줘<br/>
- 각 회차별 상세 스크립트 (시간 표시 포함)<br/>
- 쇼츠 12개 대본<br/>
- 썸네일 가이드<br/>
- 제작 체크리스트''', code_style))
story.append(Paragraph('→ 어떤 파일들이 어떤 형식으로 나와야 하는지 명시하세요.', highlight_style))

# 4. 참고할 자료/맥락 제공하기
story.append(Paragraph('4. 참고할 자료/맥락 제공하기', chapter_style))
story.append(Paragraph('❌ 안 좋은 예:', section_style))
story.append(Paragraph('내 블로그 분석해줘', code_style))
story.append(Paragraph('✅ 좋은 예:', section_style))
story.append(Paragraph('''블로그 ID: sonpt_official<br/>
카테고리: 대표가치관 (categoryNo=37)<br/>
목표: 78개 글 + 이미지 전체 수집<br/>
용도: 유튜브 콘텐츠 기획 소스로 활용''', code_style))
story.append(Paragraph('→ URL, ID, 카테고리 번호 등 기술적 정보를 정확히 제공하세요.', highlight_style))

# 페이지 나누기
story.append(PageBreak())

# 5. 검토와 수정을 요청하기
story.append(Paragraph('5. 검토와 수정을 요청하기', chapter_style))
story.append(Paragraph('✅ 좋은 패턴:', section_style))
story.append(Paragraph('''기획안 V1 만들어줘 → 확인 →<br/>
트렌드 분석 반영해서 V2로 수정해줘 → 확인 →<br/>
진정성 버전으로 대본 스타일 조정해줘''', code_style))
story.append(Paragraph('→ 한 번에 완벽을 기대하지 말고, 반복적으로 다듬으세요.', highlight_style))

# 6. 문제 상황에서의 질문법
story.append(Paragraph('6. 문제 상황에서의 질문법', chapter_style))
story.append(Paragraph('기술적 장애물 만났을 때:', section_style))
story.append(Paragraph('''WebFetch로 네이버 블로그 접근이 안 되네. 다른 방법 있어?<br/>
→ API 방식으로 우회 → 성공''', code_style))
story.append(Paragraph('결과물이 기대와 다를 때:', section_style))
story.append(Paragraph('''대본이 너무 딱딱해. 더 자연스럽고 진정성 있게 수정해줘<br/>
블로그 원문의 따뜻한 어투를 살려서''', code_style))

# 7. 효과적인 요청 패턴 표
story.append(Paragraph('7. 실제 효과적이었던 요청 패턴', chapter_style))
story.append(Spacer(1, 3*mm))

table_data = [
    ['요청 유형', '효과적인 패턴'],
    ['크롤링', '블로그ID + 카테고리 + 수집 범위 명시'],
    ['분석', '분석 포인트 개수 + 포함해야 할 관점 지정'],
    ['기획', '시리즈/회차 구조 + 타겟 독자 + 차별점 명시'],
    ['대본', '길이(분) + 구조(훅/본론/CTA) + 톤앤매너 지정'],
    ['수정', '기존 버전 참조 + 변경 포인트 구체화'],
]

table = Table(table_data, colWidths=[35*mm, 120*mm])
table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), 'Korean'),
    ('FONTSIZE', (0, 0), (-1, -1), 10),
    ('BACKGROUND', (0, 0), (-1, 0), HexColor('#0066CC')),
    ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#FFFFFF')),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('ALIGN', (0, 0), (0, -1), 'CENTER'),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#CCCCCC')),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#F5F5F5'), HexColor('#FFFFFF')]),
    ('TOPPADDING', (0, 0), (-1, -1), 4),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
]))
story.append(table)

# 페이지 나누기
story.append(PageBreak())

# 8. 핵심 원칙 3가지
story.append(Paragraph('8. 핵심 원칙 3가지', chapter_style))
story.append(Spacer(1, 3*mm))

story.append(Paragraph('1) 맥락을 충분히 제공할 것', section_style))
story.append(Paragraph('클로드는 당신의 블로그, 비즈니스, 타겟 고객을 모릅니다. 배경 정보가 많을수록 결과물이 정확해집니다.', body_style))

story.append(Paragraph('2) 단계별로 확인하며 진행할 것', section_style))
story.append(Paragraph('복잡한 작업은 중간중간 확인하면서 방향을 조정하세요. 한 번에 다 시키면 엉뚱한 결과가 나올 수 있습니다.', body_style))

story.append(Paragraph('3) 구체적인 예시나 기준을 줄 것', section_style))
story.append(Paragraph('"좋게 만들어줘" 보다 "피지컬갤러리 스타일로 해줘" 또는 "8-12분 분량으로 해줘"가 훨씬 효과적입니다.', body_style))

# 실전 템플릿
story.append(Spacer(1, 8*mm))
story.append(Paragraph('실전 템플릿', chapter_style))
story.append(Paragraph('''[목표]<br/>
- 무엇을 달성하고 싶은지<br/><br/>
[배경/자료]<br/>
- 참고할 URL, 파일, 데이터<br/><br/>
[산출물 형식]<br/>
- 어떤 형태로 결과물을 받고 싶은지<br/>
- 파일명, 구조, 포함할 섹션 등<br/><br/>
[제약/기준]<br/>
- 분량, 개수, 스타일 등 구체적 기준<br/><br/>
[참고 사례] (선택)<br/>
- 비슷한 예시나 벤치마킹 대상''', code_style))

# 마무리
story.append(Spacer(1, 10*mm))
summary_style = ParagraphStyle(
    'Summary',
    fontName='Korean',
    fontSize=11,
    textColor=HexColor('#0066CC'),
    alignment=TA_CENTER,
    leading=16,
    backColor=HexColor('#F0F8FF'),
    leftIndent=10*mm,
    rightIndent=10*mm,
    spaceBefore=5*mm,
    spaceAfter=5*mm,
)

story.append(Paragraph('''<b>핵심 요약</b><br/><br/>
클로드 코드는 맥락이 많을수록, 기준이 명확할수록, 단계가 나뉠수록 더 좋은 결과를 냅니다.<br/><br/>
"대충 알아서 해줘"가 아니라<br/>
"이런 조건으로, 이런 형식으로, 이만큼 해줘"라고 요청하세요.''', summary_style))

# PDF 생성
doc.build(story)
print('PDF 생성 완료: CLAUDE_CODE_GUIDE.pdf')
