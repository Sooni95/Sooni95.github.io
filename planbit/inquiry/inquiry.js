/* 플랜빗 문의 폼 (한국어·일본어 공용). 빌드로 만들지 않는 파일이라 직접 고친다.
   제출한 내용은 Supabase에 저장된다 (_planbit/supabase/inquiries.sql). 바깥에서는 저장만 되고 조회는 안 된다.
   작성 중인 답은 새로 고침과 언어 전환에 대비해 이 탭의 sessionStorage에만 둔다. */
(function () {
  "use strict";

  var KAKAO = "https://open.kakao.com/o/sRnVwW0i";
  var STORE = "planbit-inquiry";
  // 공개해도 되는 주소와 공개용(publishable) 키만 적는다. secret·service_role 키는 절대 넣지 않는다.
  var API_URL = "https://nxrwlylnmegzcfwnhvji.supabase.co";
  var API_KEY = "sb_publishable_l3vPk6oPJyP92fq9Q7nTWA_YwfLAmkU";

  var TEXT = {
    ko: {
      q: {
        date: "예식은 언제인가요?", time: "예식 시작 시간은요?", place: "어디에서 하시나요?",
        guests: "하객은 몇 분 정도인가요?", needs: "어떤 도움이 필요하세요?",
        scenes: "통역이 필요한 순간은요?", note: "더 알려 주실 내용이 있나요?",
        mcLang: "사회는 어떤 언어로 진행할까요?", arrival: "일본 가족은 언제 한국에 오시나요?",
        who: "문의하시는 분은 누구신가요?", contact: "상담은 어떻게 하면 좋을까요?"
      },
      styleLabel: "예식 형태",
      style: { hall: "예식장", hotel: "호텔", outdoor: "야외·하우스", trad: "전통혼례", tbd: "미정" },
      jpKoreanLabel: "일본 측 가족의 한국어",
      jpKorean: { none: "거의 못 함", some: "조금 가능", most: "대부분 가능" },
      mcLang: { ko: "한국어 중심, 일본어는 요약", half: "한국어·일본어 반반", ja: "일본어 중심, 한국어는 요약", tbd: "미정" },
      arrival: { d1: "예식 전날", d3: "2~3일 전", d4: "4일 이상 전", tbd: "미정" },
      roleLabel: "문의하시는 분", sideLabel: "어느 쪽이신가요?",
      role: { groom: "신랑", bride: "신부", family: "가족", planner: "웨딩플래너" },
      side: { kr: "한국 측", jp: "일본 측" },
      consultLabel: "희망 상담 방식", foundLabel: "플랜빗을 알게 된 경로",
      consult: { chat: "채팅", call: "통화", video: "화상 통화" },
      found: { blog: "블로그", search: "검색", friend: "지인 소개", etc: "기타" },
      intro: "항목을 골라 주시면 플랜빗이 확인하고 상담해 드립니다. 1분이면 됩니다.",
      multi: "여러 개 고르실 수 있어요.",
      dateMode: { fixed: "날짜를 정했어요", open: "아직 미정" },
      dateLabel: "예식 날짜",
      periodLabel: "대략 언제쯤인가요?",
      period: { m3: "3개월 안", m6: "3~6개월", later: "6개월 이후", none: "전혀 미정" },
      time: { am: "오전", noon: "12시~2시", pm: "2시~5시", eve: "저녁", tbd: "미정", other: "직접 입력" },
      timeLabel: "시작 시간", timePh: "예: 오후 1시 30분",
      regionLabel: "지역",
      region: { seoul: "서울·수도권", busan: "부산", gimhae: "김해·경남", etc: "그 외 지역", tbd: "미정" },
      hallLabel: "예식장 이름 (선택)", hallPh: "정해졌다면 적어 주세요",
      totalLabel: "전체 하객", japanLabel: "일본 측 하객",
      total: { a: "50명 이하", b: "51~100명", c: "101~200명", d: "201명 이상", tbd: "미정" },
      japan: { a: "10명 이하", b: "11~20명", c: "21~40명", d: "41명 이상", tbd: "미정" },
      needs: {
        mc: "한일 이중언어 사회", family: "예식 당일 가족 통역", meal: "상견례·전날 식사 통역",
        visit: "일본 가족 방문 일정 상담", visa: "혼인신고·결혼 비자 준비 안내", unsure: "아직 잘 모르겠어요"
      },
      scenes: {
        before: "예식 전 대기실·인사", after: "예식 후 사진·식사 자리",
        eve: "전날 양가 식사", meeting: "상견례"
      },
      noteLabel: "자유롭게 적어 주세요 (선택)",
      privacy: "이름, 연락처 같은 개인정보는 적지 않으셔도 됩니다.",
      back: "이전", next: "다음", skip: "건너뛰기", finish: "답변 확인하기",
      needDate: "예식 날짜를 고르거나 ‘아직 미정’을 눌러 주세요.",
      needPeriod: "대략적인 시기를 골라 주세요.",
      pastDate: "지난 날짜는 고를 수 없어요. 오늘 이후 날짜를 골라 주세요.",
      needNeeds: "필요한 도움을 하나 이상 골라 주세요.",
      reviewTitle: "이대로 보낼까요?",
      reviewHelp: "고치고 싶은 답이 있으면 ‘이전’을 눌러 주세요.",
      resultLabel: "정리된 답변",
      consent: "보내 주신 내용은 상담과 견적 안내에만 쓰고, 1년 안에 삭제합니다.",
      send: "문의 보내기", sending: "보내는 중입니다…",
      sendFail: "문의를 보내지 못했어요. 다시 시도하거나, 답변을 복사해 카카오톡 채팅방에 붙여 넣어 주세요.",
      copyAnswers: "답변 복사하기",
      sentTitle: "문의를 받았습니다",
      sentHelp: "카카오톡 채팅방에 아래 문의 번호를 보내 주세요. 번호로 문의 내용을 확인합니다.",
      receiptLabel: "문의 번호", copyReceipt: "문의 번호 복사하기",
      receiptText: function (n) { return "플랜빗 문의를 보냈습니다. 문의 번호: " + n; },
      again: "새로 작성하기",
      quote: "내용을 확인한 뒤 견적을 안내해 드립니다.",
      kakao: "카카오톡 채팅방 열기",
      copied: "복사했습니다. 카카오톡 채팅방으로 돌아가 붙여 넣어 주세요.",
      copyFail: "자동으로 복사되지 않았어요. 위 글을 길게 눌러 직접 복사해 주세요.",
      head: "[플랜빗 문의]",
      out: { date: "예식일", time: "시작 시간", place: "장소", guests: "하객", needs: "필요한 도움", scenes: "통역 상황", note: "기타",
        style: "예식 형태", jpKorean: "일본 측 한국어", mcLang: "사회 언어", arrival: "일본 가족 입국", who: "문의하시는 분", consult: "상담 방식", found: "알게 된 경로" },
      paren: function (x, y) { return x + " (" + y + ")"; },
      tbd: "미정", none: "없음", colon: ": ", comma: ", ",
      noHall: "예식장 미정", noRegion: "지역 미정", all: "전체 ", jp: "일본 측 ",
      periodOut: function (s) { return "미정 (" + s + ")"; },
      day: function (y, m, d, w) { return y + "년 " + m + "월 " + d + "일(" + "일월화수목금토"[w] + ")"; }
    },
    ja: {
      q: {
        date: "挙式はいつですか？", time: "挙式の開始時間は？", place: "会場はどちらですか？",
        guests: "ゲストは何名くらいですか？", needs: "どのようなサポートをご希望ですか？",
        scenes: "通訳が必要な場面は？", note: "その他、お伝えになりたいことはありますか？",
        mcLang: "司会はどの言語で進めますか？", arrival: "日本のご家族はいつ韓国にいらっしゃいますか？",
        who: "お問い合わせの方はどなたですか？", contact: "ご相談の方法をお聞かせください"
      },
      styleLabel: "挙式スタイル",
      style: { hall: "結婚式場", hotel: "ホテル", outdoor: "屋外・ハウス", trad: "伝統婚礼", tbd: "未定" },
      jpKoreanLabel: "日本側ご家族の韓国語",
      jpKorean: { none: "ほとんど話せない", some: "少し話せる", most: "ほぼ話せる" },
      mcLang: { ko: "韓国語中心、日本語は要約", half: "韓国語・日本語を半々", ja: "日本語中心、韓国語は要約", tbd: "未定" },
      arrival: { d1: "挙式の前日", d3: "2~3日前", d4: "4日以上前", tbd: "未定" },
      roleLabel: "お問い合わせの方", sideLabel: "どちら側ですか？",
      role: { groom: "新郎", bride: "新婦", family: "ご家族", planner: "プランナー" },
      side: { kr: "韓国側", jp: "日本側" },
      consultLabel: "ご希望の相談方法", foundLabel: "プランビットを知ったきっかけ",
      consult: { chat: "チャット", call: "音声通話", video: "ビデオ通話" },
      found: { blog: "ブログ", search: "検索", friend: "ご紹介", etc: "その他" },
      intro: "項目を選ぶだけで、プランビットが確認してご相談を承ります。1分ほどで終わります。",
      multi: "複数お選びいただけます。",
      dateMode: { fixed: "日にちが決まっている", open: "まだ未定" },
      dateLabel: "挙式日",
      periodLabel: "だいたいの時期はいつ頃ですか？",
      period: { m3: "3か月以内", m6: "3~6か月", later: "6か月以降", none: "まったく未定" },
      time: { am: "午前", noon: "12時~14時", pm: "14時~17時", eve: "夕方以降", tbd: "未定", other: "直接入力" },
      timeLabel: "開始時間", timePh: "例：13時30分",
      regionLabel: "地域",
      region: { seoul: "ソウル・首都圏", busan: "釜山", gimhae: "金海・慶尚南道", etc: "その他の地域", tbd: "未定" },
      hallLabel: "式場名（任意）", hallPh: "お決まりでしたらご記入ください",
      totalLabel: "ゲスト全体", japanLabel: "日本側のゲスト",
      total: { a: "50名以下", b: "51~100名", c: "101~200名", d: "201名以上", tbd: "未定" },
      japan: { a: "10名以下", b: "11~20名", c: "21~40名", d: "41名以上", tbd: "未定" },
      needs: {
        mc: "日韓バイリンガル司会", family: "挙式当日のご家族の通訳", meal: "顔合わせ・前日のお食事の通訳",
        visit: "日本のご家族の訪問日程のご相談", visa: "婚姻届・結婚ビザの準備のご案内", unsure: "まだ決まっていません"
      },
      scenes: {
        before: "挙式前の控室・ご挨拶", after: "挙式後の写真撮影・お食事",
        eve: "前日の両家のお食事", meeting: "両家の顔合わせ"
      },
      noteLabel: "ご自由にお書きください（任意）",
      privacy: "お名前やご連絡先などの個人情報は、ご記入いただかなくて大丈夫です。",
      back: "戻る", next: "次へ", skip: "スキップ", finish: "回答を確認する",
      needDate: "挙式日を選ぶか、「まだ未定」を押してください。",
      needPeriod: "だいたいの時期をお選びください。",
      pastDate: "過ぎた日にちは選べません。今日以降の日にちをお選びください。",
      needNeeds: "ご希望のサポートを1つ以上お選びください。",
      reviewTitle: "この内容で送信しますか？",
      reviewHelp: "直したい回答があれば「戻る」を押してください。",
      resultLabel: "まとめた回答",
      consent: "お送りいただいた内容は、ご相談とお見積もりのご案内にのみ使用し、1年以内に削除します。",
      send: "送信する", sending: "送信しています…",
      sendFail: "送信できませんでした。もう一度お試しいただくか、回答をコピーしてカカオトークのトークルームに貼り付けてください。",
      copyAnswers: "回答をコピーする",
      sentTitle: "お問い合わせを受け付けました",
      sentHelp: "カカオトークのトークルームに、下の受付番号をお送りください。番号でお問い合わせ内容を確認いたします。",
      receiptLabel: "受付番号", copyReceipt: "受付番号をコピーする",
      receiptText: function (n) { return "プランビットのお問い合わせを送信しました。受付番号：" + n; },
      again: "新しく作成する",
      quote: "内容を確認のうえ、お見積もりをご案内いたします。",
      kakao: "カカオトークのトークルームを開く",
      copied: "コピーしました。カカオトークのトークルームに戻って貼り付けてください。",
      copyFail: "自動でコピーできませんでした。上の文章を長押ししてコピーしてください。",
      head: "[PLANBIT お問い合わせ]",
      out: { date: "挙式日", time: "開始時間", place: "会場", guests: "ゲスト", needs: "ご希望のサポート", scenes: "通訳の場面", note: "その他",
        style: "挙式スタイル", jpKorean: "日本側の韓国語", mcLang: "司会の言語", arrival: "日本のご家族の到着", who: "お問い合わせの方", consult: "相談方法", found: "知ったきっかけ" },
      paren: function (x, y) { return x + "（" + y + "）"; },
      tbd: "未定", none: "なし", colon: "：", comma: "、",
      noHall: "式場未定", noRegion: "地域未定", all: "全体 ", jp: "日本側 ",
      periodOut: function (s) { return "未定（" + s + "）"; },
      day: function (y, m, d, w) { return y + "年" + m + "月" + d + "日(" + "日月火水木金土"[w] + ")"; }
    }
  };

  var T = TEXT[document.documentElement.lang] || TEXT.ko;
  var form = document.getElementById("form");
  var main = document.getElementById("steps");
  var bar = document.getElementById("bar");
  var count = document.getElementById("count");
  var status = document.getElementById("status");
  var backBtn = document.getElementById("back");
  var goBtn = document.getElementById("go");

  /* ---------- 답변 보관 */
  var a = { needs: [], scenes: [] };
  var step = "date";
  var receipt = ""; // 제출이 끝나면 받는 문의 번호
  var submissionId = "";
  var sending = false;
  var depth = 0; // 이 페이지에서 쌓은 방문 기록 수
  try {
    var saved = JSON.parse(sessionStorage.getItem(STORE));
    if (saved && saved.a && Array.isArray(saved.a.needs) && Array.isArray(saved.a.scenes)) {
      a = saved.a; step = saved.step; receipt = saved.receipt || ""; submissionId = saved.id || "";
    }
  } catch (e) { /* 저장소를 못 쓰면 처음부터 */ }
  function save() {
    try { sessionStorage.setItem(STORE, JSON.stringify({ a: a, step: step, receipt: receipt, id: submissionId })); } catch (e) { /* 무시 */ }
  }

  function steps() {
    var list = ["date", "time", "place", "guests", "needs"];
    if (a.needs.indexOf("mc") >= 0) list.push("mcLang");
    if (a.needs.indexOf("family") >= 0) list.push("scenes");
    return list.concat("arrival", "who", "contact", "note", "review");
  }

  /* ---------- 날짜 */
  function today() {
    var d = new Date();
    return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
  }
  function dateText(iso) {
    var p = iso.split("-").map(Number);
    return T.day(p[0], p[1], p[2], new Date(p[0], p[1] - 1, p[2]).getDay());
  }

  /* ---------- 검사: 문제가 있으면 안내 문구를 돌려준다 */
  function problem(key) {
    if (key === "date") {
      if (a.dateMode === "open") return a.period ? "" : T.needPeriod;
      if (a.dateMode !== "fixed" || !a.date) return T.needDate;
      return a.date < today() ? T.pastDate : "";
    }
    if (key === "needs") return a.needs.length ? "" : T.needNeeds;
    return "";
  }
  function answered(key) {
    if (key === "time") return !!a.time;
    if (key === "place") return !!(a.region || a.style || trim(a.hall));
    if (key === "guests") return !!(a.total || a.japan || a.jpKorean);
    if (key === "who") return !!(a.role || a.side);
    if (key === "contact") return !!(a.consult || a.found);
    if (key === "mcLang" || key === "arrival") return !!a[key];
    if (key === "scenes") return a.scenes.length > 0;
    return true;
  }
  function trim(s) { return (s || "").trim(); }

  /* ---------- 결과 문구 */
  function pick(map, keys) {
    return Object.keys(map).filter(function (k) { return keys.indexOf(k) >= 0; }).map(function (k) { return map[k]; });
  }
  function resultValue(key) {
    if (key === "date") {
      if (a.dateMode === "fixed") return dateText(a.date);
      return a.period === "none" ? T.tbd : T.periodOut(T.period[a.period]);
    }
    if (key === "time") return a.time === "other" ? trim(a.timeText) || T.tbd : T.time[a.time] || T.tbd;
    if (key === "place") {
      var known = a.region && a.region !== "tbd", hall = trim(a.hall);
      if (!known && !hall) return T.tbd;
      return (known ? T.region[a.region] : T.noRegion) + " / " + (hall || T.noHall);
    }
    if (key === "guests") {
      var t = T.total[a.total] || T.tbd, j = T.japan[a.japan] || T.tbd;
      return t === T.tbd && j === T.tbd ? T.tbd : T.all + t + T.comma + T.jp + j;
    }
    if (key === "needs") return pick(T.needs, a.needs).join(T.comma);
    if (key === "scenes") return pick(T.scenes, a.scenes).join(T.comma) || T.tbd;
    if (key === "who") {
      var role = T.role[a.role], side = T.side[a.side];
      return role && side ? T.paren(role, side) : role || side || T.tbd;
    }
    if (key === "note") return trim(a.note) || T.none;
    return T[key][a[key]] || T.tbd; // 하나만 고르는 나머지 항목
  }
  function resultText() {
    var has = function (k) { return a.needs.indexOf(k) >= 0; };
    var keys = ["date", "time", "place", "style", "guests", "jpKorean", "needs", has("mc") && "mcLang", has("family") && "scenes",
      "arrival", "who", "consult", "found", "note"].filter(Boolean);
    return [T.head].concat(keys.map(function (key, i) {
      return (i + 1) + ". " + T.out[key] + T.colon + resultValue(key);
    })).join("\n");
  }

  /* ---------- 화면 조각 */
  function el(tag, props, kids) {
    var n = document.createElement(tag);
    Object.keys(props || {}).forEach(function (k) {
      if (k in n) n[k] = props[k]; else n.setAttribute(k, props[k]);
    });
    (kids || []).forEach(function (c) { n.append(c); });
    return n;
  }
  function options(type, name, map, legend, two, onChange) {
    var box = el("div", { className: two ? "opts two" : "opts" });
    Object.keys(map).forEach(function (k) {
      var input = el("input", { type: type, name: name, value: k });
      input.checked = type === "radio" ? a[name] === k : a[name].indexOf(k) >= 0;
      input.addEventListener("change", function () { onChange(k, input.checked, box); edited(); });
      box.append(el("label", { className: "opt" }, [input, el("span", { textContent: map[k] })]));
    });
    var set = el("fieldset", {}, [box]);
    if (legend) set.prepend(el("legend", { textContent: legend }));
    else set.setAttribute("aria-labelledby", "title");
    return set;
  }
  function radios(name, map, legend, two, after) {
    return options("radio", name, map, legend, two, function (k) { a[name] = k; if (after) after(); });
  }
  function field(id, label, props) {
    var input = el(props.tag || "input", Object.assign({ id: id, value: a[id] || "" }, props.attrs));
    input.addEventListener("input", function () { a[id] = input.value; edited(); });
    return el("div", { className: "field" }, [el("label", { className: "label", htmlFor: id, textContent: label }), input]);
  }
  function text(id, label, ph, max) {
    return field(id, label, { attrs: { type: "text", placeholder: ph, maxLength: max, autocomplete: "off", enterKeyHint: "next" } });
  }

  var build = {
    date: function () {
      var date = field("date", T.dateLabel, { attrs: { type: "date", min: today() } });
      var period = radios("period", T.period, T.periodLabel, true);
      function sync() { date.hidden = a.dateMode !== "fixed"; period.hidden = a.dateMode !== "open"; }
      sync();
      return [radios("dateMode", T.dateMode, "", true, sync), date, period];
    },
    time: function () {
      var other = text("timeText", T.timeLabel, T.timePh, 40);
      function sync() { other.hidden = a.time !== "other"; }
      sync();
      return [radios("time", T.time, "", true, sync), other];
    },
    place: function () {
      return [radios("region", T.region, T.regionLabel, true), radios("style", T.style, T.styleLabel, true), text("hall", T.hallLabel, T.hallPh, 60)];
    },
    guests: function () {
      return [radios("total", T.total, T.totalLabel, true), radios("japan", T.japan, T.japanLabel, true), radios("jpKorean", T.jpKorean, T.jpKoreanLabel, false)];
    },
    needs: function () {
      return [options("checkbox", "needs", T.needs, "", false, function (k, on, box) {
        if (on && k === "unsure") a.needs = ["unsure"];
        else {
          a.needs = a.needs.filter(function (x) { return x !== k && x !== "unsure"; });
          if (on) a.needs.push(k);
        }
        box.querySelectorAll("input").forEach(function (i) { i.checked = a.needs.indexOf(i.value) >= 0; });
      })];
    },
    scenes: function () {
      return [options("checkbox", "scenes", T.scenes, "", false, function (k, on) {
        a.scenes = a.scenes.filter(function (x) { return x !== k; });
        if (on) a.scenes.push(k);
      })];
    },
    mcLang: function () { return [radios("mcLang", T.mcLang, "", false)]; },
    arrival: function () { return [radios("arrival", T.arrival, "", true)]; },
    who: function () {
      return [radios("role", T.role, T.roleLabel, true), radios("side", T.side, T.sideLabel, true)];
    },
    contact: function () {
      return [radios("consult", T.consult, T.consultLabel, false), radios("found", T.found, T.foundLabel, true)];
    },
    note: function () {
      var box = field("note", T.noteLabel, { tag: "textarea", attrs: { rows: 6, maxLength: 300 } });
      var left = el("span");
      function sync() { left.textContent = (a.note || "").length + "/300"; }
      box.querySelector("textarea").setAttribute("aria-describedby", "privacy");
      box.addEventListener("input", sync);
      sync();
      box.append(el("div", { className: "under" }, [el("p", { id: "privacy", textContent: T.privacy }), left]));
      return [box];
    },
    review: function () {
      var copyBtn = el("button", { type: "button", id: "fallback", className: "btn plain", hidden: true, textContent: T.copyAnswers });
      copyBtn.addEventListener("click", copy);
      return [
        el("textarea", { id: "result", readOnly: true, value: resultText(), "aria-label": T.resultLabel }),
        copyBtn,
        el("p", { className: "small", textContent: T.consent })
      ];
    },
    sent: function () {
      var again = el("button", { type: "button", className: "again", textContent: T.again });
      again.addEventListener("click", function () {
        a = { needs: [], scenes: [] }; receipt = ""; submissionId = "";
        show("date", true);
        remember(false);
      });
      return [
        el("p", { className: "receipt" }, [el("span", { textContent: T.receiptLabel }), el("strong", { textContent: receipt })]),
        el("textarea", { id: "result", readOnly: true, value: T.receiptText(receipt), "aria-label": T.receiptLabel }),
        el("a", { className: "btn kakao", href: KAKAO, target: "_blank", rel: "noopener", textContent: T.kakao }),
        el("p", { className: "small", textContent: T.quote }),
        again
      ];
    }
  };

  /* ---------- 단계 이동 */
  function say(msg, ok) {
    status.textContent = msg;
    status.className = ok ? "status ok" : "status";
  }
  function fit() {
    var r = document.getElementById("result");
    if (r) { r.style.height = "auto"; r.style.height = r.scrollHeight + 2 + "px"; }
  }
  function labels() {
    document.getElementById("progress").hidden = step === "sent";
    if (step === "sent") { backBtn.hidden = true; goBtn.textContent = T.copyReceipt; return; }
    var list = steps(), i = list.indexOf(step), total = list.length - 1;
    bar.style.width = Math.min(i + 1, total) / total * 100 + "%";
    count.textContent = Math.min(i + 1, total) + " / " + total;
    backBtn.hidden = i === 0;
    goBtn.textContent = step === "review" ? T.send : step === "note" ? T.finish : answered(step) ? T.next : T.skip;
  }
  function edited() { submissionId = ""; changed(); }
  function changed() { say(""); labels(); save(); }

  // 필수 답이 비었거나 없는 단계로는 갈 수 없게 맞춘다 (뒤로·앞으로 가기, 새로 고침)
  function allowed(key) {
    if (receipt) return "sent";
    var list = steps(), i = list.indexOf(key);
    if (i < 0) return key === "scenes" || key === "mcLang" ? "arrival" : "date";
    for (var n = 0; n < i; n++) if (problem(list[n])) return list[n];
    return key;
  }
  function show(key, focus) {
    step = allowed(key);
    var title = el("h1", { id: "title", tabIndex: -1, textContent: { review: T.reviewTitle, sent: T.sentTitle }[step] || T.q[step] });
    var help = { date: T.intro, needs: T.multi, scenes: T.multi, review: T.reviewHelp, sent: T.sentHelp }[step];
    main.replaceChildren(title);
    if (help) main.append(el("p", { className: "help", textContent: help }));
    main.append.apply(main, build[step]());
    changed();
    fit();
    if (focus) { window.scrollTo(0, 0); title.focus({ preventScroll: true }); }
  }
  // 휴대폰의 뒤로 가기도 이전 질문으로 가도록 방문 기록을 쌓는다. 주소에는 아무것도 넣지 않는다.
  function remember(push) {
    try {
      if (push) { history.pushState({ step: step, depth: depth + 1 }, ""); depth += 1; }
      else history.replaceState({ step: step, depth: depth }, "");
    } catch (e) { /* 기록을 못 쓰는 환경 */ }
  }
  window.addEventListener("popstate", function (e) {
    if (!e.state || !e.state.step) return;
    depth = e.state.depth || 0;
    show(e.state.step, true);
  });
  window.addEventListener("resize", fit);

  backBtn.addEventListener("click", function () {
    if (sending) return;
    if (depth > 0) { history.back(); return; }
    var list = steps();
    show(list[Math.max(0, list.indexOf(step) - 1)], true);
    remember(false);
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (step === "sent") { copy(); return; }
    if (step === "review") { send(); return; }
    var msg = problem(step);
    if (msg) { say(msg); return; }
    var list = steps();
    show(list[list.indexOf(step) + 1], true);
    remember(true);
  });

  /* ---------- 제출 */
  function newId() {
    var b = crypto.getRandomValues(new Uint8Array(16));
    b[6] = b[6] & 15 | 64; b[8] = b[8] & 63 | 128;
    return Array.from(b, function (x) { return ("0" + x.toString(16)).slice(-2); }).join("")
      .replace(/(.{8})(.{4})(.{4})(.{4})(.{12})/, "$1-$2-$3-$4-$5");
  }
  function payload() {
    var fixed = a.dateMode === "fixed";
    return {
      id: submissionId, lang: T === TEXT.ja ? "ja" : "ko",
      date: fixed ? a.date : "", period: fixed ? "" : a.period,
      time: a.time || "", timeText: a.timeText || "",
      region: a.region || "", hall: a.hall || "",
      total: a.total || "", japan: a.japan || "",
      style: a.style || "", jpKorean: a.jpKorean || "",
      needs: a.needs, scenes: a.needs.indexOf("family") >= 0 ? a.scenes : [],
      mcLang: a.needs.indexOf("mc") >= 0 ? a.mcLang || "" : "",
      arrival: a.arrival || "", role: a.role || "", side: a.side || "",
      consult: a.consult || "", found: a.found || "",
      note: a.note || ""
    };
  }
  function send() {
    if (sending) return;
    sending = true;
    // 답을 고치지 않고 다시 보내면 같은 번호를 돌려받도록 제출 id를 남겨 둔다
    if (!submissionId) submissionId = newId();
    save();
    say("");
    goBtn.setAttribute("aria-disabled", "true");
    goBtn.textContent = T.sending;
    var stop = new AbortController();
    var timer = setTimeout(function () { stop.abort(); }, 15000);
    fetch(API_URL + "/rest/v1/rpc/submit_planbit_inquiry", {
      method: "POST",
      headers: { "Content-Type": "application/json", apikey: API_KEY },
      body: JSON.stringify({ payload: payload() }),
      signal: stop.signal
    }).then(function (res) {
      if (!res.ok) throw new Error("HTTP " + res.status);
      return res.json();
    }).then(function (number) {
      if (typeof number !== "string" || !number) throw new Error("no receipt");
      receipt = number;
      a = { needs: [], scenes: [] };
      submissionId = "";
    }).catch(function () { /* 아래에서 실패로 안내한다 */ }).then(function () {
      clearTimeout(timer);
      sending = false;
      goBtn.removeAttribute("aria-disabled");
      show(step, !!receipt);
      if (receipt) { remember(false); return; }
      if (step === "review") {
        say(T.sendFail);
        document.getElementById("fallback").hidden = false;
      }
    });
  }

  /* ---------- 복사 */
  function oldCopy() {
    var r = document.getElementById("result");
    r.focus({ preventScroll: true });
    r.setSelectionRange(0, r.value.length);
    try { return document.execCommand("copy"); } catch (e) { return false; }
  }
  function copy() {
    var value = document.getElementById("result").value;
    var modern = navigator.clipboard && navigator.clipboard.writeText
      ? Promise.race([
        navigator.clipboard.writeText(value),
        new Promise(function (_, no) { setTimeout(no, 1000); }) // 응답 없는 앱 내 브라우저 대비
      ])
      : Promise.reject();
    modern.then(function () { return true; }, oldCopy).then(function (ok) {
      say(ok ? T.copied : T.copyFail, ok);
    });
  }

  /* ---------- 시작 */
  try { if (history.state && history.state.step) { step = history.state.step; depth = history.state.depth || 0; } } catch (e) { /* 무시 */ }
  backBtn.textContent = T.back;
  form.hidden = false;
  show(step, false);
  remember(false);
})();
