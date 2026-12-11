# 피클(Pickle) 실사용 후기 · 초대 페이지

GitHub Pages로 운영하는 정적 사이트입니다.

- 주소: https://sooni95.github.io/
- 구성: `index.html`(허브), `posts/work-review.html`(실무·행정), `posts/dev-review.html`(개발), `sitemap.xml`, `robots.txt`, `404.html`

## 초대 링크 바꾸기

`assets/config.js`의 `INVITE_URL` 한 곳만 수정하면 사이트의 모든 초대 버튼에 반영됩니다.
값이 비어 있으면 버튼이 "초대 링크 준비 중" 상태로 표시됩니다.

```js
window.PICKLE_SITE_CONFIG = {
  INVITE_URL: "https://...",  // 피클 초대 링크
};
```

## 고칠 때

빌드 도구 없이 정적 파일만 있습니다. 수정 후 그대로 커밋·푸시하면 1~2분 안에 반영됩니다.
