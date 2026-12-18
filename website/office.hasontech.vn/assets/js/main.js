(() => {
  'use strict';

  const menuButton = document.querySelector('.menu-toggle');
  const navigation = document.querySelector('#main-nav');
  if (menuButton && navigation) {
    const closeMenu = () => {
      menuButton.setAttribute('aria-expanded', 'false');
      navigation.classList.remove('is-open');
    };
    menuButton.hidden = false;
    document.documentElement.classList.add('nav-enhanced');
    menuButton.addEventListener('click', () => {
      const open = menuButton.getAttribute('aria-expanded') !== 'true';
      menuButton.setAttribute('aria-expanded', String(open));
      navigation.classList.toggle('is-open', open);
    });
    navigation.addEventListener('click', (event) => {
      if (event.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && menuButton.getAttribute('aria-expanded') === 'true') {
        closeMenu();
        menuButton.focus();
      }
    });
    document.addEventListener('click', (event) => {
      if (!event.target.closest('.header-inner')) closeMenu();
    });
    window.matchMedia('(min-width: 761px)').addEventListener('change', closeMenu);
  }

  // Keep all content visible if IntersectionObserver or motion is unavailable.
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  if ('IntersectionObserver' in window && !reducedMotion.matches) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-revealed');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    document.querySelectorAll('[data-reveal]').forEach((element) => observer.observe(element));
  }

  document.querySelectorAll('[data-copy]').forEach((button) => {
    button.hidden = false;
    button.addEventListener('click', async () => {
      const code = document.getElementById(button.dataset.copy);
      const status = document.getElementById('copy-status');
      if (!code || !status) return;
      try {
        await navigator.clipboard.writeText(code.textContent.trim());
        status.textContent = 'Đã sao chép lệnh.';
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        status.textContent = 'Đã chọn lệnh. Nhấn Ctrl+C (hoặc Command+C trên Mac) để sao chép.';
      }
    });
  });

  // Các mục đã chuyển khỏi trang chủ: giữ liên kết cũ /#cai-dat-linux và /#cai-dat-windows-bi-chan.
  const movedHomeSections = () => {
    if (window.location.hash === '#cai-dat-linux') window.location.replace('/cai-dat/#linux');
    if (window.location.hash === '#cai-dat-windows-bi-chan') window.location.replace('/cai-dat/go-loi/#loi-1603');
  };
  movedHomeSections();
  window.addEventListener('hashchange', movedHomeSections);

  // Menu thả xuống "Hướng dẫn": CSS mở khi rê chuột/focus; bấm nút để mở hoặc đóng trên màn hình cảm ứng.
  document.querySelectorAll('.nav-group').forEach((group) => {
    const toggle = group.querySelector('.nav-group-toggle');
    const setOpen = (open) => {
      group.classList.toggle('is-open', open);
      group.classList.toggle('is-closed', !open);
      toggle.setAttribute('aria-expanded', String(open));
    };
    const reset = () => {
      group.classList.remove('is-open', 'is-closed');
      toggle.setAttribute('aria-expanded', 'false');
    };
    toggle.addEventListener('click', () => setOpen(!group.classList.contains('is-open')));
    group.addEventListener('mouseleave', () => group.classList.remove('is-closed'));
    group.addEventListener('focusout', (event) => { if (!group.contains(event.relatedTarget)) reset(); });
    group.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && group.classList.contains('is-open')) { setOpen(false); toggle.focus(); }
    });
    document.addEventListener('click', (event) => { if (!group.contains(event.target)) reset(); });
  });

  // Điểm mới: bản cũ thu gọn trong <details>; link tới #v<phiên bản> thì tự mở bản đó.
  const openVersion = () => {
    const target = window.location.hash && document.getElementById(decodeURIComponent(window.location.hash.slice(1)));
    const details = target && (target.querySelector('details.release-details') || target.closest('details'));
    if (details && !details.open) details.open = true;
  };
  openVersion();
  window.addEventListener('hashchange', openVersion);

  // Gỡ lỗi khi cài đặt: ô tìm nhanh lọc các mục lỗi theo từ khóa (không phân biệt dấu, hoa thường).
  const finder = document.querySelector('[data-error-finder]');
  if (finder) {
    const fold = (text) => text.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
    const input = finder.querySelector('input');
    const status = finder.querySelector('.error-finder-status');
    const empty = finder.querySelector('.error-empty');
    const items = [...document.querySelectorAll('.err-item')].map((item) => ({
      item, text: fold(`${item.textContent} ${item.dataset.keywords || ''}`)
    }));
    const groups = [...document.querySelectorAll('.err-group')];
    const filter = () => {
      const terms = fold(input.value).split(/\s+/).filter(Boolean);
      let shown = 0;
      items.forEach(({ item, text }) => {
        const match = terms.every((term) => text.includes(term));
        item.hidden = !match;
        const entry = document.querySelector(`.error-index li[data-target="${item.id}"]`);
        if (entry) entry.hidden = !match;
        if (match) shown += 1;
      });
      groups.forEach((group) => { group.hidden = !group.querySelector('.err-item:not([hidden])'); });
      document.querySelectorAll('.error-index-group').forEach((group) => {
        group.hidden = !group.querySelector('li:not([hidden])');
      });
      empty.hidden = shown > 0;
      status.textContent = terms.length ? (shown ? `Có ${shown} lỗi phù hợp.` : '') : '';
    };
    finder.hidden = false;
    input.addEventListener('input', filter);
  }

  // All-time download totals; the server rewrites /thong-ke.json every 15 minutes.
  // Numbers stay hidden (space reserved, no layout shift) until valid data arrives.
  const statsBox = document.querySelector('[data-office-stats]');
  if (statsBox && typeof window.fetch === 'function') {
    fetch('/thong-ke.json').then((response) => (response.ok ? response.json() : Promise.reject()))
      .then((data) => {
        const os = data.theo_he_dieu_hanh || {};
        const values = Object.assign({}, os, data.chi_tiet || {}, {
          luot_tai: data.luot_tai,
          mobile: (os.android || 0) + (os.ios || 0),
          macos: (os['macos-arm'] || 0) + (os['macos-intel'] || 0) + (os['macos-store'] || 0),
          'macos-dmg': (os['macos-arm'] || 0) + (os['macos-intel'] || 0)
        });
        const number = new Intl.NumberFormat('vi-VN');
        document.querySelectorAll('[data-stat]').forEach((element) => {
          const value = values[element.dataset.stat];
          if (Number.isFinite(value)) element.textContent = number.format(value);
        });
        const time = statsBox.querySelector('[data-stat-time]');
        const updated = new Date(data.cap_nhat);
        if (time && !Number.isNaN(updated.getTime())) {
          time.dateTime = data.cap_nhat;
          time.textContent = updated.toLocaleString('vi-VN', {
            hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit', year: 'numeric',
            timeZone: 'Asia/Ho_Chi_Minh'
          });
        }
        document.querySelectorAll('.stats-pending').forEach((element) => element.classList.remove('stats-pending'));
      })
      .catch(() => { /* Keep the reserved space empty rather than show wrong numbers. */ });
  }

  // GA4 does not recognise /tai/* as file downloads (no file extension), so report them explicitly.
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href^="/tai/"]');
    if (!link || typeof window.gtag !== 'function') return;
    const platform = link.getAttribute('href').replace(/^\/tai\//, '').replace(/\/$/, '');
    window.gtag('event', 'file_download', {
      file_name: platform,
      link_url: new URL(link.getAttribute('href'), window.location.origin).href,
      page_path: window.location.pathname,
      transport_type: 'beacon'
    });
  });

  // Missing/invalid configuration leaves the current static HTML intact.
  const config = window.HST_OFFICE_CONFIG;
  if (!config || !config.platforms) return;
  const usable = (entry) => Boolean(entry && entry.available === true &&
    typeof entry.path === 'string' && /^\/tai\/[a-z0-9-]+$/.test(entry.path));

  document.querySelectorAll('[data-release-label]').forEach((element) => {
    if (typeof config.releaseLabel === 'string') element.textContent = config.releaseLabel;
  });
  document.querySelectorAll('[data-release-tag]').forEach((element) => {
    if (typeof config.tag === 'string') element.textContent = config.tag;
  });
  const schema = document.querySelector('script[type="application/ld+json"]');
  if (schema && typeof config.tag === 'string') {
    try {
      const data = JSON.parse(schema.textContent);
      // Structured data may be a single node or an @graph; only the SoftwareApplication carries the version.
      const nodes = Array.isArray(data['@graph']) ? data['@graph'] : [data];
      const app = nodes.find((node) => node['@type'] === 'SoftwareApplication');
      if (app) {
        app.softwareVersion = config.tag.replace(/^v/, '');
        schema.textContent = JSON.stringify(data);
      }
    } catch { /* The static structured data remains available. */ }
  }

  const setAvailability = (link, entry) => {
    const available = usable(entry);
    link.classList.toggle('is-unavailable', !available);
    if (available) {
      link.href = entry.path;
      link.removeAttribute('aria-disabled');
      link.removeAttribute('tabindex');
      link.removeAttribute('role');
    } else {
      link.removeAttribute('href');
      link.setAttribute('role', 'link');
      link.setAttribute('aria-disabled', 'true');
      link.setAttribute('tabindex', '-1');
    }
    return available;
  };
  document.querySelectorAll('[data-download]').forEach((link) => {
    const available = setAvailability(link, config.platforms[link.dataset.download]);
    link.querySelector('[data-button-label]').textContent = available
      ? link.dataset.availableLabel : link.dataset.unavailableLabel;
  });
  // Store product pages: only https URLs of the two stores are accepted; an empty or
  // invalid value hides the button (the Mac App Store listing is not live yet).
  const storeHosts = { microsoftStore: /^https:\/\/apps\.microsoft\.com\//, macAppStore: /^https:\/\/apps\.apple\.com\//, appStore: /^https:\/\/apps\.apple\.com\//, googlePlay: /^https:\/\/play\.google\.com\/store\/apps\/details\?id=vn\.hasontech\.office$/ };
  const storeUrl = (key) => {
    const url = config.stores && config.stores[key];
    return typeof url === 'string' && storeHosts[key] && storeHosts[key].test(url) ? url : null;
  };
  document.querySelectorAll('[data-store-link]').forEach((link) => {
    const url = storeUrl(link.dataset.storeLink);
    link.hidden = !url;
    // Mac App Store clicks go through /tai/macos-store so the download counter sees them.
    if (url) link.href = link.dataset.storeLink === 'macAppStore' ? '/tai/macos-store' : url; else link.removeAttribute('href');
  });
  const macStore = storeUrl('macAppStore');
  document.querySelectorAll('[data-store-soon]').forEach((note) => { note.hidden = !!storeUrl(note.dataset.storeSoon); });
  // With the Mac App Store live, the .dmg buttons become the secondary choice.
  if (macStore) document.querySelectorAll('.mac-downloads .button').forEach((link) => link.classList.add('button-alt'));
  document.querySelectorAll('[data-checksum]').forEach((link) => {
    if (!setAvailability(link, config.checksum)) link.textContent = 'SHA256SUMS · Sắp có';
  });
  document.querySelectorAll('[data-platform-card]').forEach((card) => {
    const key = card.dataset.platformCard;
    const available = key === 'macos'
      ? !!macStore || usable(config.platforms['macos-arm']) || usable(config.platforms['macos-intel'])
      : usable(config.platforms[key]);
    const status = card.querySelector('.platform-status');
    status.textContent = available ? 'Sẵn sàng tải' : 'Đang chuẩn bị';
    status.classList.toggle('status-soon', !available);
  });
  const command = document.getElementById('linux-command');
  if (command && typeof config.linuxArchive === 'string' && /^[A-Za-z0-9_.-]+\.tar\.gz$/.test(config.linuxArchive)) {
    command.textContent = `tar xzf ${config.linuxArchive}`;
  }

  const hero = document.getElementById('hero-download');
  if (!hero) return;
  const showRecommendation = (key, family) => {
    const entry = config.platforms[key];
    hero.href = usable(entry) ? entry.path : '#tai-ve';
    hero.querySelector('span').textContent = usable(entry)
      ? `Tải miễn phí cho ${entry.label}`
      : family ? `${family} sắp có · Xem các bản tải` : 'Chọn phiên bản tải miễn phí';
    document.querySelectorAll('[data-platform-card]').forEach((card) => {
      card.classList.toggle('is-recommended', card.dataset.platformCard === (family === 'macOS' ? 'macos' : /^windows/.test(key || '') ? 'windows' : key));
    });
  };

  const clientHints = navigator.userAgentData;
  const userAgent = navigator.userAgent || '';
  const platform = clientHints?.platform || navigator.platform || '';
  const mobile = clientHints?.mobile || /Android|iPhone|iPad|iPod/i.test(userAgent) ||
    (/Mac/i.test(platform) && navigator.maxTouchPoints > 1);
  if (mobile) {
    showRecommendation(null, null);
  } else if (/Win/i.test(platform)) {
    // Windows 7 reports "Windows NT 6.1"; the Microsoft Store needs Windows 10 or later.
    if (/Windows NT 6\.1/.test(userAgent)) showRecommendation('windows-7', 'Windows 7');
    else showRecommendation('windows', 'Windows');
  } else if (/Mac/i.test(platform) && macStore) {
    showRecommendation(null, 'macOS');
    hero.href = '/tai/macos-store';
    hero.querySelector('span').textContent = 'Tải miễn phí từ Mac App Store';
  } else if (/Mac/i.test(platform)) {
    const defaultMac = usable(config.platforms['macos-arm']) ? 'macos-arm' : 'macos-intel';
    showRecommendation(defaultMac, 'macOS');
    // Client Hints can identify Apple Silicon; Safari often provides no architecture.
    if (typeof clientHints?.getHighEntropyValues === 'function') {
      clientHints.getHighEntropyValues(['architecture']).then(({ architecture }) => {
        if (/arm/i.test(architecture)) showRecommendation('macos-arm', 'macOS');
        else if (/x86|x64/i.test(architecture)) showRecommendation('macos-intel', 'macOS');
      }).catch(() => { /* Keep the available Mac choice or the coming-soon link. */ });
    }
  } else if (/Linux/i.test(platform)) {
    showRecommendation('linux', 'Linux');
  } else {
    showRecommendation(null, null);
  }
})();
