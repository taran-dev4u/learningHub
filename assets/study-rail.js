/* ============================================================================
   Study rail — row-level action buttons for every roadmap in the learning hub.

   Mirrors the Amazon SDE Preparation Hub: each row gets a right-aligned group
   of small buttons — the row's own source link, "Watch" and "Read" (which open
   the existing side panel, assets/video-panel.js) and a Google / YouTube
   discovery button. No markup is added to any page: rows are decorated at
   runtime, lazily, as they scroll into view.
   ============================================================================ */
(function () {
  "use strict";
  if (window.__hubStudyRail) return;
  window.__hubStudyRail = true;

  var MAX = 14;

  function clean(s) { return String(s == null ? "" : s).replace(/\s+/g, " ").trim(); }
  function googleUrl(q) { return "https://www.google.com/search?q=" + encodeURIComponent(q || ""); }
  function ytSearchUrl(q) { return "https://www.youtube.com/results?search_query=" + encodeURIComponent(q || ""); }

  function ytId(href) {
    if (!href) return null;
    if (window.VideoPanel && window.VideoPanel.ytId) return window.VideoPanel.ytId(href);
    try {
      var u = new URL(href, location.href), h = u.hostname.replace(/^www\.|^m\./, "");
      if (h === "youtu.be") return u.pathname.slice(1).split("/")[0] || null;
      if (h === "youtube.com" || h === "youtube-nocookie.com") {
        if (u.pathname === "/watch") return u.searchParams.get("v");
        var m = u.pathname.match(/^\/(?:embed|shorts|live)\/([^/?#]+)/);
        if (m) return m[1];
      }
    } catch (e) {}
    return null;
  }
  function readable(href) {
    return !!(href && window.VideoPanel && window.VideoPanel.readable && window.VideoPanel.readable(href));
  }
  /* Reads that the side panel can open inline come first; the ones that have to
     open in a new tab come after. Stable, so the curated order survives inside
     each group. Without this a link harvested from the row, or one of the
     fallbacks below, lands above a doc the panel could have rendered. */
  function panelFirst(docs) {
    var inline = [], external = [], i;
    for (i = 0; i < docs.length; i++) (readable(docs[i][1]) ? inline : external).push(docs[i]);
    return inline.concat(external);
  }
  function isSearch(href) { return /google\.[a-z.]+\/search|youtube\.com\/results|bing\.com\/search/.test(href || ""); }
  function isLocal(a) {
    try { return new URL(a.href, location.href).hostname === location.hostname; } catch (e) { return true; }
  }

  /* ---------- harvest links out of a DOM scope ---------- */
  function ytTime(href) {
    if (!href) return 0;
    try {
      var u = new URL(href, location.href);
      var t = u.searchParams.get("t") || u.searchParams.get("start");
      if (!t) return 0;
      if (/^\d+s?$/.test(t)) return parseInt(t, 10);
      var m = t.match(/(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?/);
      if (m && (m[1] || m[2] || m[3])) {
        return (parseInt(m[1] || 0, 10) * 3600) + (parseInt(m[2] || 0, 10) * 60) + parseInt(m[3] || 0, 10);
      }
      if (t.indexOf(":") >= 0) {
        var parts = t.split(":").map(function (x) { return parseInt(x, 10) || 0; });
        if (parts.length === 2) return parts[0] * 60 + parts[1];
        if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2];
      }
    } catch (e) {}
    return 0;
  }

  function harvest(scope, out) {
    out = out || { videos: [], docs: [] };
    if (!scope) return out;
    var anchors = scope.querySelectorAll ? scope.querySelectorAll("a[href]") : [];
    for (var i = 0; i < anchors.length; i++) {
      var a = anchors[i], href = a.getAttribute("href");
      if (!href || href.charAt(0) === "#" || isSearch(a.href)) continue;
      if (a.closest(".hub-actions")) continue;
      var id = ytId(href);
      if (id) {
        var start = ytTime(href) || parseInt(a.getAttribute("data-start") || a.getAttribute("data-t") || "0", 10) || 0;
        var dur = clean(a.getAttribute("data-vdur") || "");
        if (out.videos.length < MAX && !out.videos.some(function (v) { return v[0] === id && (v[4] || 0) === start; })) {
          out.videos.push([id, clean(a.getAttribute("data-vtitle") || a.textContent) || "Video", clean(a.getAttribute("data-vchannel")), dur, start]);
        }
        continue;
      }
      if (isLocal(a) && !a.closest(".res-links")) continue;
      if (out.docs.length < MAX && !out.docs.some(function (d) { return d[1] === a.href; })) {
        out.docs.push([clean(a.textContent).replace(/^[📝🎥🔗📄↗\s]+/, "") || "Link", a.href]);
      }
    }
    return out;
  }

  /* ---------- DSA: curated walkthroughs and labelled topic support ----------
     Resources are mapped to the problem or foundational topic. Loaded lazily,
     only on pages that actually list problems. */
  var dsaPending = false;
  function ensureDsaData(onReady) {
    if (window.dsaResources) { onReady && onReady(); return true; }
    if (dsaPending) return false;
    dsaPending = true;
    var s = document.createElement("script");
    s.src = root() + "assets/dsa-resources.js?v=3";
    s.onload = function () { onReady && onReady(); };
    s.onerror = function () { window.dsaResources = {}; onReady && onReady(); };
    document.head.appendChild(s);
    return false;
  }
  function root() {
    var scripts = document.getElementsByTagName("script");
    for (var i = 0; i < scripts.length; i++) {
      var m = (scripts[i].getAttribute("src") || "").match(/^(.*?)assets\/study-rail\.js/);
      if (m) return m[1];
    }
    return "";
  }
  function lcSlug(href) {
    if (!href) return "";
    var m = String(href).match(/leetcode\.com\/problems\/([a-z0-9-]+)/i);
    return m ? m[1].toLowerCase() : "";
  }
  function dsaExtras(href, found, li) {
    var slug = lcSlug(href);
    var lcNum = li ? (li.getAttribute("data-lc") || "") : "";
    var isStriver = lcNum.charAt(0) === "s";
    var digits = isStriver ? "" : lcNum.replace(/^[^0-9]+/, "");
    var res = window.dsaResources || {};
    var bySlug = window.dsaResourceSlugs || {};
    var slugKey = slug && bySlug[slug];
    var hit = res[lcNum] || (slugKey ? res[slugKey] : null) || (digits ? res[digits] : null);
    var curated = false;

    if (hit) {
      if (hit.videos && Array.isArray(hit.videos) && hit.videos.length) {
        hit.videos.forEach(function (v) {
          if (v && v[0] && !found.videos.some(function (x) { return x[0] === v[0]; })) {
            var note = /^Topic support:/.test(v[4] || "") ? v[4] : "";
            found.videos.push([v[0], v[1] || "Video", v[2] || "YouTube", v[3] || "", 0, { note: note }]);
          }
        });
      } else if (hit.v) {
        var label = (hit.t || "") + " — Walkthrough";
        if (!found.videos.some(function (v) { return v[0] === hit.v; })) {
          found.videos.push([hit.v, label, "NeetCode", ""]);
        }
      }

      if (hit.reads && Array.isArray(hit.reads) && hit.reads.length) {
        curated = true;
        hit.reads.forEach(function (r) {
          var name = r[0] || "Read";
          var url = r[1] || "";
          if (url && !found.docs.some(function (d) { return d[1] === url; })) {
            found.docs.push([name, url, { embed: r[3], approach: r[2], complexity: r[4], languages: r[5] }]);
          }
        });
      }
    }

    if (!curated && !isStriver && digits && !isNaN(digits)) {
      var padded = digits.padStart(4, "0");
      var walkccc = "https://walkccc.me/LeetCode/problems/" + padded + "/";
      if (!found.docs.some(function (d) { return d[1] === walkccc; })) {
        found.docs.push(["Reference solutions — C++, Java, Python", walkccc]);
      }
    }
    /* assets/dsa-resources.js already lists these, in the right order. Only add
       them when the row is not in the registry at all, or they get appended
       after the external links and the order the registry chose is lost. */
    if (!curated && slug) {
      var sol = "https://leetcode.com/problems/" + slug + "/solutions/";
      if (!found.docs.some(function (d) { return d[1] === sol; })) {
        found.docs.push(["Community solutions ↗", sol]);
      }
    }
    found.docs = panelFirst(found.docs);
    return found;
  }

  /* ---------- the rail ---------- */
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function count(n) {
    var s = el("span", "sr-count", String(n));
    return s;
  }
  function link(cls, label, href, title) {
    var a = el("a", "study-link " + cls, label);
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    if (title) a.title = title;
    return a;
  }

  function buildRail(d) {
    var wrap = el("div", "hub-actions");
    wrap.setAttribute("data-no-panel", "");
    /* Every curated article is worth a button: the panel renders the ones that
       allow embedding and opens the rest in a new tab. */
    d.docs = panelFirst(d.docs || []);
    var readableDocs = d.docs;

    if (d.primary && d.primary[1]) {
      wrap.appendChild(link("custom primary-link", d.primary[0], d.primary[1], "Open " + d.primary[0] + " in a new tab"));
    }
    if (d.videos.length) {
      var w = el("button", "study-link youtube", "Watch");
      w.type = "button";
      w.setAttribute("data-sr", "watch");
      w.title = "Watch " + d.videos.length + " video" + (d.videos.length > 1 ? "s" : "") + " for this topic in the side panel";
      w.appendChild(count(d.videos.length));
      wrap.appendChild(w);
    } else {
      /* No curated video for this one. Say so with a magnifier rather than a
         play triangle, which would imply a video is waiting. */
      wrap.appendChild(link("youtube icon-only yt-search", "", ytSearchUrl(d.query), "No saved video for this problem — search YouTube for: " + d.query));
    }
    if (readableDocs.length) {
      var r = el("button", "study-link read", "Read");
      r.type = "button";
      r.setAttribute("data-sr", "read");
      r.title = "Read " + readableDocs.length + " article" + (readableDocs.length > 1 ? "s" : "") + " in the side panel";
      r.appendChild(count(readableDocs.length));
      wrap.appendChild(r);
    }
    wrap.appendChild(link("google icon-only", "", googleUrl(d.query), "Search Google: " + d.query));
    wrap.__sr = d;
    return wrap;
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-sr]") : null;
    if (!b) return;
    var host = b.closest(".hub-actions");
    var d = host && host.__sr;
    if (!d) return;
    e.preventDefault();
    e.stopPropagation();
    var row = b.closest("li, tr, .am-row, [data-cid], .subsection") || b;
    if (!window.VideoPanel) { window.open(b.getAttribute("data-sr") === "watch" ? ytSearchUrl(d.query) : googleUrl(d.query), "_blank", "noopener"); return; }
    window.VideoPanel.open({
      title: d.title,
      query: d.query,
      videos: d.videos,
      anim: [],
      docs: d.docs,
      tab: b.getAttribute("data-sr") === "read" ? "read" : "videos",
      originEl: row
    });
  }, true);

  /* ---------- surfaces ---------- */
  /* Long roadmap names ("Rate Limiter (distributed) — token bucket in Redis,
     per-user limits") make terrible search queries. Use the part before the
     dash, plus the roadmap's subject, so Google and YouTube find the topic. */
  function shortTitle(value) {
    var s = clean(value);
    s = s.replace(/^\[[^\]]+\]\s*/, "");
    var m = s.match(/^(.*?)\s+[—–]\s+/) || s.match(/^([^:]{3,60}):\s+/);
    var out = m ? clean(m[1]) : s;
    return out && out.length <= 72 ? out : s;
  }
  function subject() {
    var p = location.pathname;
    if (/System_Design_Tutorial/i.test(p)) return "system design";
    if (/LLD_Tutorial/i.test(p)) return "low level design";
    if (/DSA_Tutorial|DSA_Ultimate_Index/i.test(p)) return "";
    return "";
  }

  function topicQuery(title, extra) {
    var s = clean(title);
    s = s.replace(/^\[[^\]]+\]\s*/, "")
         .replace(/\?+$/, "")
         .replace(/^(how (do you|does|to|can)|what are the|what is the)\s+/i, "");
    return clean(s + " " + (extra || ""));
  }

  var SURFACES = [
    {
      /* DSA Ultimate Index — one row per problem */
      name: "dsa-index",
      rows: function () { return document.querySelectorAll("ol.problems > li[data-lc]"); },
      read: function (li) {
        var name = li.querySelector(".pname, .problem-name");
        var title = clean(name ? name.textContent : li.getAttribute("data-name"));
        var found = harvest(li.querySelector(".solutions") || li);
        var href = name && name.getAttribute("href");
        found = dsaExtras(href, found, li);
        /* the problem name itself already links to LeetCode, so no source button */
        /* "Two Sum leetcode 1 solution explained" finds the problem; the bare
           title does not — that is what made the fallback searches useless.
           The Striver basics rows are not LeetCode problems at all, so sending
           "leetcode" with them returns nothing useful. */
        var id = li.getAttribute("data-lc") || "";
        var isLc = !!(href && /leetcode\.com\/problems\//.test(href));
        var tail;
        if (isLc && id && id.charAt(0) !== "s") tail = "leetcode " + id + " solution explained";
        else if (isLc) tail = "leetcode solution explained";
        else tail = "dsa tutorial explained";
        return { title: title, query: topicQuery(title, tail), videos: found.videos, docs: found.docs, primary: null };
      },
      mount: function (li, rail) {
        var sol = li.querySelector(".solutions");
        if (sol) {
          sol.querySelectorAll(".sol-link").forEach(function (x) { x.style.display = "none"; });
          sol.appendChild(rail);
        } else {
          li.appendChild(rail);
        }
      }
    },
    {
      /* DSA Tutorial — pattern pages list their problems */
      name: "dsa-pattern",
      rows: function () { return document.querySelectorAll("ul.plist > li"); },
      read: function (li) {
        var a = li.querySelector("a[href]");
        var num = li.querySelector(".num");
        var title = clean(a ? a.textContent : "");
        var url = li.getAttribute("data-lc-url");
        var found = dsaExtras(url, { videos: [], docs: [] }, li);
        return {
          title: title,
          query: topicQuery(title, "leetcode " + clean(num ? num.textContent : "")),
          videos: found.videos, docs: found.docs,
          primary: url ? ["LeetCode", url] : null
        };
      },
      mount: function (li, rail) { li.appendChild(rail); }
    },
    {
      /* DSA Tutorial — a single problem page */
      name: "dsa-problem",
      rows: function () {
        var h = document.querySelector(".container h1");
        return h && document.querySelector("a.lc-icon, a.chip") ? [h] : [];
      },
      read: function (h) {
        var title = clean(h.textContent);
        var found = harvest(h.parentElement || document.querySelector(".container"));
        var lc = document.querySelector("a.lc-icon");
        found = dsaExtras(lc && lc.getAttribute("href"), found);
        return {
          title: title,
          query: topicQuery(title, "leetcode solution explained"),
          videos: found.videos, docs: found.docs,
          primary: lc ? ["LeetCode", lc.href] : null
        };
      },
      mount: function (h, rail) {
        var box = el("div", "sr-page-actions");
        box.appendChild(rail);
        h.parentNode.insertBefore(box, h.nextSibling);
      }
    },
    {
      /* Concept pages: system design, CS, behavioral, AI, cloud, interview prep */
      name: "concepts",
      rows: function () { return document.querySelectorAll("li[data-cid]"); },
      read: function (li) {
        var qTitle = li.querySelector(".qa-qtitle");
        var name = qTitle || li.querySelector(".cname");
        var raw = name ? name.textContent : li.getAttribute("data-name");
        var title = clean(raw).replace(/^\[[^\]]+\]\s*/, "");
        var sub = li.closest(".subsection");
        var section = li.closest("section.section, section, .pattern") || sub;
        var found = harvest(li);
        if (!found.videos.length && !found.docs.length && sub) {
          found = harvest(sub.querySelector(".sub-resources, .res-grid, .resources-body"));
        }
        if (!found.videos.length && !found.docs.length && section) {
          found = harvest(section.querySelector(".resources-section .res-grid, .res-grid, .sub-resources"));
        }
        var heading = (sub && sub.querySelector("h3")) || (section && section.querySelector("h2"));
        return {
          title: shortTitle(title),
          query: topicQuery(shortTitle(title), ""),
          videos: found.videos, docs: found.docs, primary: null
        };
      },
      mount: function (li, rail) {
        /* the row already carried two bare search links; the rail replaces them */
        var legacy = li.querySelector(".res-links");
        if (legacy) legacy.parentNode.removeChild(legacy);
        li.appendChild(rail);
      }
    },
    {
      /* System Design / LLD tutorials — the roadmap rows */
      name: "am-roadmap",
      rows: function () { return document.querySelectorAll(".am-rows a.am-row, .am-topic-guide-rail a.am-row"); },
      read: function (row) {
        var full = clean(row.getAttribute("data-full-title") || (row.querySelector(".am-title") || row).textContent);
        var title = clean(row.getAttribute("data-short-title")) || shortTitle(full);
        var href = row.getAttribute("href") || "";
        var found = lessonLinks(href);
        var picked = curated(href);
        return {
          title: title,
          query: topicQuery(title, subject()),
          /* hand-picked resources first, then anything the lesson text links to */
          videos: merge(picked.videos, found.videos),
          docs: merge(picked.docs, found.docs),
          primary: null
        };
      },
      mount: function (row, rail) {
        var wrap = el("div", "am-row-wrap");
        row.parentNode.insertBefore(wrap, row);
        wrap.appendChild(row);
        wrap.appendChild(rail);
      }
    }
  ];


  /* Hand-picked resources for this roadmap, keyed by concept then by lesson file.
     See System_Design_Tutorial/resources.js — every video there was verified
     against YouTube's oEmbed API. */
  function curated(hash) {
    var out = { videos: [], docs: [] };
    var store = window.sdResources || window.aiResources || window.cloudDevOpsResources || window.roadmapResources;
    if (!store) return out;
    var key = String(hash).replace(/^#/, "");
    var hit = store.concepts && store.concepts[key];
    var sub = key.split("/")[0], file = null;
    (window.topicsData || []).forEach(function (sec) {
      (sec.subsections || []).forEach(function (s) { if (s.id === sub) file = s.file; });
    });
    var parent = file && store.lessons && store.lessons[file];
    var vids = (hit && hit.videos && hit.videos.length) ? hit.videos : (parent && parent.videos ? parent.videos : []);
    var docs = (hit && hit.docs && hit.docs.length) ? hit.docs : (parent && parent.docs ? parent.docs : []);
    return { videos: vids.slice(), docs: docs.slice() };
  }
  function merge(a, b) {
    var out = a.slice();
    (b || []).forEach(function (x) {
      var dup = out.some(function (y) { return y[0] === x[0] || y[1] === x[1]; });
      if (!dup && out.length < MAX) out.push(x);
    });
    return out;
  }

  /* Pull the links out of the markdown lesson that backs a roadmap row. */
  function slugOf(headingLine) {
    return headingLine.replace(/^#+\s+/, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
  }
  function lessonLinks(hash) {
    var out = { videos: [], docs: [] };
    var parts = String(hash).replace(/^#/, "").split("/");
    if (parts.length < 2 || !window.topicsData || !window.contentBundle) return out;
    var file = null;
    window.topicsData.forEach(function (sec) {
      (sec.subsections || []).forEach(function (sub) { if (sub.id === parts[0]) file = sub.file; });
    });
    var md = file && window.contentBundle[file];
    if (!md) return out;
    var heads = [], re = /^##\s+.*$/gm, m;
    while ((m = re.exec(md))) heads.push({ i: m.index, t: m[0] });
    var start = -1, end = md.length;
    for (var j = 0; j < heads.length; j++) {
      if (slugOf(heads[j].t) === parts[1]) { start = heads[j].i; end = heads[j + 1] ? heads[j + 1].i : md.length; break; }
    }
    var body = start < 0 ? "" : md.slice(start, end);
    var link = /\[([^\]]*)\]\((https?:\/\/[^\s)]+)\)|(?:^|\s)(https?:\/\/[^\s)<]+)/g, l;
    while ((l = link.exec(body))) {
      var href = l[2] || l[3], label = clean(l[1]) || "Link";
      if (!href || isSearch(href)) continue;
      var id = ytId(href);
      if (id) {
        if (out.videos.length < MAX && !out.videos.some(function (v) { return v[0] === id; })) out.videos.push([id, label, "", ""]);
      } else if (out.docs.length < MAX && !out.docs.some(function (d) { return d[1] === href; })) {
        out.docs.push([label, href]);
      }
    }
    return out;
  }

  /* ---------- lazy decoration ---------- */
  var io = null;
  function decorate(node, surface) {
    if (node.__srDone) return;
    node.__srDone = true;
    var d;
    try { d = surface.read(node); } catch (e) { return; }
    if (!d || !d.title) return;
    try { surface.mount(node, buildRail(d)); } catch (e) {}
  }
  function observe(nodes, surface) {
    if (!nodes || !nodes.length) return;
    if (!("IntersectionObserver" in window)) {
      Array.prototype.forEach.call(nodes, function (n) { decorate(n, surface); });
      return;
    }
    if (!io) {
      io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          io.unobserve(entry.target);
          decorate(entry.target, entry.target.__srSurface);
        });
      }, { rootMargin: "500px 0px" });
    }
    Array.prototype.forEach.call(nodes, function (n) {
      if (n.__srDone || n.__srSurface) return;
      n.__srSurface = surface;
      io.observe(n);
    });
  }
  function scan() {
    if (document.querySelector("ol.problems > li[data-lc], ul.plist > li, a.lc-icon") && !window.dsaResources) {
      if (!ensureDsaData(function () { scan(); })) return;
    }
    SURFACES.forEach(function (s) {
      var nodes;
      try { nodes = s.rows(); } catch (e) { return; }
      observe(nodes, s);
    });
  }

  function start() {
    scan();
    var amRoot = document.getElementById("am-root");
    if (amRoot && "MutationObserver" in window) {
      var t = null;
      new MutationObserver(function () {
        clearTimeout(t);
        t = setTimeout(scan, 120);
      }).observe(amRoot, { childList: true, subtree: true });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();

  window.HubStudyRail = { scan: scan };
})();
