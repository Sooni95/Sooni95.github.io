# 플랜빗 사이트 원본과 빌드

`/planbit/` 아래 페이지는 이 폴더의 원본으로 만든다. 페이지 HTML을 직접 고치지 말고 원본을 고친 뒤 빌드한다.

```
python3 _planbit/build.py          # 다시 만들기 (파이썬 3.8 이상, 설치할 것 없음)
python3 _planbit/build.py --check  # 바뀔 파일만 확인
```

## 폴더

- `content/site.json`: 사이트 주소(`base_url`), 카카오톡·네이버 주소, 메뉴, 첫 화면 문구, 서비스, 자주 묻는 질문, 글 묶음, 사업자 정보. 한국어(`ko`)와 일본어(`ja`)가 같이 있다.
- `content/posts/<slug>.ko.html`, `<slug>.ja.html`: 글 본문. 맨 위 주석에 글 정보를 적는다.
- `content/llms-head.md`: `planbit/llms.txt` 맨 윗부분.
- `build.py`: 위 원본으로 아래 파일을 만든다.
  - `planbit/index.html`, `planbit/ja/index.html`
  - `planbit/posts/*.html`, `planbit/ja/posts/*.html`
  - `planbit/llms.txt`, `planbit/sitemap.xml`
  - 도메인 맨 위 `sitemap.xml` 안의 플랜빗 주소, 맨 위 `llms.txt`의 "플랜빗 (Planbit) 상세" 아래 부분 (나머지는 건드리지 않는다)
- 디자인: `planbit/assets/site.css`. 예전 `planbit/styles.css`는 쓰지 않지만 지우지 않았다.

## 새 글 올리기

1. `content/posts/<slug>.ko.html`(와 일본어판 `<slug>.ja.html`)을 만든다. slug는 영문 소문자와 `-`만 쓴다.
2. 맨 위에 아래 주석을 넣고, 그 아래에 본문 HTML을 넣는다. 이미지는 `planbit/images/`에 두고 한국어 글은 `../images/파일`, 일본어 글은 `../../images/파일`로 건다.

```
<!--
title: 글 제목
description: 검색 결과에 보일 1~3문장 요약 (문장으로 끝나게)
category: 분류
date: 2026-12-20
modified: 2026-12-20
tags: 태그1, 태그2, 태그3
naver: https://blog.naver.com/planbit_kr/글번호
related: 다른-slug, 다른-slug, 다른-slug
summary: 핵심 요약 한 문장 (3줄)
q: 독자가 물을 만한 질문 (2~3쌍)
a: 첫 문장에 결론이 오는 답
-->
<p class="lead">첫 문단</p>
<h2>소제목</h2>
<p>본문</p>
```

3. `content/site.json`의 `groups` 중 알맞은 묶음의 `posts`에 slug를 넣는다. 넣지 않아도 첫 화면 맨 위 "새 글"에 나온다.
4. `python3 _planbit/build.py`를 실행하고, 바뀐 파일을 함께 커밋한다.
5. main에 올린 뒤 `python3 _planbit/build.py --ping HEAD~1`로 바뀐 페이지를 IndexNow(Bing, 네이버 등)에 알린다. 보내지 않고 목록만 보려면 `--ping-dry HEAD~1`.

`summary:`는 글 위 "핵심 요약" 상자와 Article의 abstract, `llms.txt`의 요약 줄이 된다. `q:`/`a:`는 글 끝 "이 글의 질문과 답"과 FAQPage 구조화 데이터, `llms.txt`의 Q/A 줄이 된다. AI 검색이 그대로 인용하는 부분이라 본문에 있는 사실만 쓴다.

## 서비스 페이지

`content/site.json`의 `lang.<ko|ja>.services` 항목마다 `planbit/services/<slug>.html`과 `planbit/ja/services/<slug>.html`이 만들어진다. 항목의 `lead`(한 줄 소개), `includes`(하는 일), `qa`(이 서비스만의 질문), `faq_ref`(첫 화면 FAQ 중 함께 보일 번호), `posts`(관련 글 slug)를 고치면 된다. 상담 순서는 `process`에 있다. 가격이나 실적처럼 확인이 필요한 내용은 사실이 확인된 뒤에만 넣는다.

## IndexNow 키

`site.json`의 `indexnow_key`와 `planbit/<키>.txt`는 한 쌍이다. 빌드가 키 파일을 만든다. 둘 다 바꾸거나 지우지 않는다.

본문에서 쓸 수 있는 모양: `p.lead`(첫 요약), `ul.checklist`(체크리스트), `ol`(순서), `div.table-wrap > table`(표), `figure`/`figure.card`(이미지), `p.cite`(출처), `p.cta-line`(상담 버튼, `{{kakao_label}}`이 버튼 글자로 바뀐다). 본문 맨 앞에 설명 없는 이미지가 2장 이상이면 카드뉴스 넘김으로 묶인다. 소제목(`h2`)이 3개 이상이면 목차가 자동으로 생긴다.

## 문의 폼 (`planbit/inquiry/`, `planbit/ja/inquiry/`)

카카오톡으로 문의한 고객에게 보내는 링크다. 빌드로 만들지 않고 직접 고치는 파일이며, 빌드와 저녁 자동 업데이트는 이 폴더를 건드리지 않는다.

- `planbit/inquiry/index.html`, `planbit/ja/inquiry/index.html`: 틀과 검색·미리보기 태그.
- `planbit/inquiry/inquiry.js`, `inquiry.css`: 두 언어가 함께 쓴다. 질문과 선택지 문구는 `inquiry.js` 맨 위 `TEXT`에 있다. 고친 뒤에는 두 `index.html`의 `?v=` 숫자를 올린다.
- 제출한 문의는 Supabase의 `planbit.inquiries` 표에 저장된다. 표와 저장 함수는 `_planbit/supabase/inquiries.sql`. 바깥에서는 저장 함수만 부를 수 있고 조회는 대시보드에서 한다. 고객에게 1년 안에 삭제한다고 안내하므로, 1년이 되기 이틀 전에 매일 새벽 자동으로 지운다(pg_cron). 오래 둘 내용은 따로 옮겨 적는다.
- 새 문의가 저장되면 Supabase가 구글 시트(Apps Script 웹 앱)로 보내고, 시트가 한 줄을 더한 뒤 메일로 알린다. 시트 주소와 비밀값은 저장소에 적지 않고 Supabase의 `planbit.settings` 표에 둔다. 시트의 열은 SQL의 `planbit.notify_inquiry`가 보내는 이름과 순서를 따른다. 선택지를 바꾸면 이 SQL의 항목 목록도 같이 바꾼다.
- 가격, 관광·차량·공항 픽업, 비자 "대행" 표현은 넣지 않는다. 이름과 연락처는 묻지 않는다.

## 매일 저녁 자동 업데이트

자동 업데이트가 `/planbit/` 페이지를 예전 틀로 직접 써 넣으면 그 페이지만 예전 디자인으로 돌아간다. 새 디자인을 유지하려면 자동 업데이트는 위 "새 글 올리기" 1~4번만 하면 된다 (페이지, `llms.txt`, 사이트맵은 빌드가 만든다).

## 도메인을 바꿀 때

1. `content/site.json`의 `base_url`을 새 주소로 바꾼다 (예: `https://planbit.kr/`).
2. 빌드하면 canonical, hreflang, 구조화 데이터, OG, `llms.txt`, `planbit/sitemap.xml`이 모두 새 주소로 바뀐다. 페이지 안의 링크는 상대 경로라 그대로 동작한다.
3. 새 도메인의 맨 위에 `planbit/` 폴더 내용을 올리고, 그 도메인에 `robots.txt`(Sitemap 줄 포함)를 둔다.
4. 예전 주소 페이지는 새 주소를 canonical로 가리키게 남겨 두거나, 새 주소로 넘기는 안내 페이지로 바꾼다.
