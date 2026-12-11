(function () {
  var cfg = window.PICKLE_SITE_CONFIG || {};
  var inviteUrl = (cfg.INVITE_URL || "").trim();

  function setUpInvite() {
    var buttons = document.querySelectorAll('[data-invite]');

    for (var i = 0; i < buttons.length; i++) {
      var el = buttons[i];

      if (!inviteUrl) {
        el.classList.add('is-pending');
        el.setAttribute('href', '#invite-soon');
        el.setAttribute('aria-disabled', 'true');
        el.setAttribute('data-pending', 'true');
        el.setAttribute('title', '초대 링크는 곧 이 페이지에 열립니다');
        var pendingLabel = el.getAttribute('data-label-pending');
        if (pendingLabel) {
          el.textContent = pendingLabel;
        }
        continue;
      }

      el.classList.remove('is-pending');
      el.classList.add('is-ready');
      el.removeAttribute('aria-disabled');
      el.removeAttribute('data-pending');
      el.setAttribute('href', inviteUrl);
      el.setAttribute('target', '_blank');
      el.setAttribute('rel', 'noopener');
      el.addEventListener('click', function (event) {
        if (event.currentTarget.dataset.pending === 'true') {
          event.preventDefault();
        }
      });
    }

    var copyButtons = document.querySelectorAll('[data-copy-invite]');
    for (var j = 0; j < copyButtons.length; j++) {
      (function (btn) {
        if (!inviteUrl) {
          btn.hidden = true;
          return;
        }
        btn.hidden = false;
        btn.addEventListener('click', function () {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(inviteUrl).then(function () {
              btn.textContent = '복사됨 ✓';
              window.setTimeout(function () { btn.textContent = '초대 링크 복사'; }, 2000);
            });
          }
        });
      })(copyButtons[j]);
    }

    var codes = document.querySelectorAll('[data-invite-text]');
    for (var k = 0; k < codes.length; k++) {
      codes[k].textContent = inviteUrl ? inviteUrl : '초대 링크 준비 중';
    }
  }

  function markCurrentYear() {
    var nodes = document.querySelectorAll('[data-year]');
    var year = String(new Date().getFullYear());
    for (var i = 0; i < nodes.length; i++) {
      nodes[i].textContent = year;
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      setUpInvite();
      markCurrentYear();
    });
  } else {
    setUpInvite();
    markCurrentYear();
  }
})();
