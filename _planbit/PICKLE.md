# 피클 작업 지시문: 플랜빗 사이트에 새 글 반영하기

(2026년 12월 사이트 개편 이후 방식. 매일 저녁 8시 네이버 블로그 확인 작업에 그대로 붙여 넣어 쓴다.)

```
[플랜빗 사이트 새 글 반영 — 매일 저녁 8시]

저장소: Sooni95/sooni95.github.io (main 브랜치)
플랜빗 사이트 페이지는 _planbit/ 폴더의 원본으로 만든다. planbit/ 아래 HTML, llms.txt, sitemap.xml은 직접 쓰거나 고치지 않는다.

1. 네이버 블로그(planbit_kr)에서 사이트에 아직 없는 새 글을 찾는다.
   이미 있는지는 _planbit/content/posts/ 의 파일들 맨 위 naver: 줄과 비교한다. 새 글이 없으면 아무것도 하지 않고 끝낸다.

2. 새 글마다 원본 파일을 만든다.
   - 한국어: _planbit/content/posts/<slug>.ko.html
   - 일본어판이 있으면: _planbit/content/posts/<slug>.ja.html (한국어판과 같은 slug)
   - slug는 영어 소문자, 숫자, 하이픈(-)만 쓴다. 예: busan-hanbok-rental
   - 파일 맨 위에 아래 주석을 넣고, 그 아래에 본문 HTML만 넣는다 (html, head, body 태그 없이).

<!--
title: 글 제목 (일본어판은 앞에 【日本語】를 붙여도 된다. 사이트에는 빼고 보여 준다)
description: 글 첫머리 요약 1~3문장. 반드시 문장이 끝나는 곳에서 끝낸다.
category: 분류 (기존 글과 같은 이름을 쓴다)
date: 네이버 발행일 YYYY-MM-DD
modified: 처음엔 date와 같게
tags: 태그1, 태그2, 태그3 (쉼표로 구분)
naver: 네이버 원문 주소
related: 관련 글 slug 3개 (쉼표로 구분, 이미 있는 글 중에서)
-->

   본문 작성 규칙:
   - 이미지는 planbit/images/ 에 저장한다. 한국어 글은 src="../images/파일명", 일본어 글은 src="../../images/파일명".
   - 모든 이미지에 내용을 설명하는 alt를 쓰고 loading="lazy"를 붙인다.
   - 카드뉴스 이미지는 본문 맨 앞에 <figure><img ...></figure>로 연달아 넣는다 (2장 이상이면 옆으로 넘기는 묶음이 된다).
   - 첫 문단은 <p class="lead">로 쓴다.
   - 소제목은 <h2>, 그 아래 작은 제목은 <h3>. 목록 항목을 h2로 쓰지 않는다.
   - 순서가 있는 항목은 <ol><li>, 체크 항목은 <ul class="checklist"><li>로 쓴다. "1. ..." 같은 문단으로 쓰지 않는다.
   - 이미지로 된 표는 <div class="table-wrap"><table><thead>...</thead><tbody>...</tbody></table></div> HTML 표로 바꿔 넣는다.
   - 출처는 <p class="cite">(출처: 기관명, <a href="주소" target="_blank" rel="noopener">주소</a>, 확인일)</p>.
   - 상담 안내는 마지막에 <p class="cta-line"><a class="btn primary" href="https://open.kakao.com/o/sRnVwW0i" target="_blank" rel="noopener">{{kakao_label}}</a></p> 한 줄로 넣는다. 카카오톡 주소를 맨 글자로 본문에 쓰지 않는다.
   - "일본어판 글은 여기 있습니다" 같은 언어 전환 링크는 본문에 넣지 않는다 (자동으로 붙는다).

3. _planbit/content/site.json 을 고친다.
   - "updated"를 오늘 날짜(YYYY-MM-DD)로 바꾼다.
   - lang.ko.groups 와 lang.ja.groups 중 맞는 묶음의 "posts" 목록 맨 앞에 새 slug를 넣는다.
     ("실전 기록" = 직접 겪은 사례, "기본 가이드" = 일반 안내. 넣지 않으면 첫 화면 "새 글" 칸에 나온다.)

4. 저장소 맨 위에서 빌드한다.
   python3 _planbit/build.py
   한·일 페이지, planbit/llms.txt, planbit/sitemap.xml, 맨 위 sitemap.xml과 llms.txt의 플랜빗 부분이 함께 만들어진다.
   빌드가 오류로 멈추면 커밋하지 말고 오류 내용을 보고한다.

5. 확인한다.
   - python3 _planbit/build.py --check 결과가 "바뀐 파일 없음"인지
   - 새 글 페이지(planbit/posts/<slug>.html, planbit/ja/posts/<slug>.html)가 만들어졌는지

6. 아래 파일만 함께 커밋해 main에 올린다.
   _planbit/content/ (새 글 파일, site.json), planbit/ (새 이미지와 빌드 결과), sitemap.xml, llms.txt
   커밋 메시지: "플랜빗 사이트: 새 글 <한국어 제목>"

하지 말 것:
- planbit/ 아래 HTML, planbit/styles.css, planbit/assets/site.css를 직접 고치기
- 기존 글의 slug(주소) 바꾸기
- site.json의 base_url 바꾸기
- 플랜빗 밖의 파일(피클 후기 페이지, posts/, assets/, README.md, robots.txt) 건드리기
```

## 참고

- 빌드는 파이썬 3.8 이상만 있으면 되고 따로 설치할 것이 없다.
- 기존 글을 고칠 때도 같은 원본 파일을 고치고, modified: 날짜를 바꾼 뒤 다시 빌드한다.
- 자세한 구조는 `_planbit/README.md`.
