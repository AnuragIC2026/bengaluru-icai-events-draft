// ICAI Bengaluru Branch (SIRC), main website behaviour: menu, slider, tabs and the live events list.
{
  const $ = (s, r = document) => r.querySelector(s)
  const $$ = (s, r = document) => [...r.querySelectorAll(s)]
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c])
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches

  // ---- header menu ----
  const head = $('.head')
  const burger = $('.burger')
  const setHeadH = () => head && document.documentElement.style.setProperty('--head-h', head.getBoundingClientRect().bottom + 'px')
  if (burger) {
    burger.addEventListener('click', () => {
      setHeadH()
      const open = head.classList.toggle('menu-open')
      burger.setAttribute('aria-expanded', String(open))
      burger.innerHTML = open
        ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>'
        : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
      burger.setAttribute('aria-label', open ? 'Close menu' : 'Menu')
      document.body.style.overflow = open ? 'hidden' : ''
    })
  }
  $$('.nav li.has-drop > .nav-top').forEach((btn) => {
    btn.addEventListener('click', () => {
      const li = btn.parentElement
      const open = !li.classList.contains('open')
      $$('.nav li.open').forEach((x) => { x.classList.remove('open'); x.firstElementChild.setAttribute('aria-expanded', 'false') })
      li.classList.toggle('open', open)
      btn.setAttribute('aria-expanded', String(open))
    })
  })
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.nav li')) $$('.nav li.open').forEach((x) => { x.classList.remove('open'); x.firstElementChild.setAttribute('aria-expanded', 'false') })
  })
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return
    $$('.nav li.open').forEach((x) => { x.classList.remove('open'); x.firstElementChild.setAttribute('aria-expanded', 'false') })
    if (head && head.classList.contains('menu-open')) burger.click()
  })

  // ---- generic tabs (help section, events) ----
  function tabs(list, onChange) {
    const btns = $$('[role="tab"]', list)
    const select = (b, focus) => {
      btns.forEach((x) => {
        const on = x === b
        x.setAttribute('aria-selected', String(on))
        x.tabIndex = on ? 0 : -1
        const p = document.getElementById(x.getAttribute('aria-controls'))
        if (p) p.hidden = !on
      })
      if (focus) b.focus()
      onChange && onChange(b)
    }
    btns.forEach((b, i) => {
      b.addEventListener('click', () => select(b))
      b.addEventListener('keydown', (e) => {
        const d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0
        if (!d) return
        e.preventDefault()
        select(btns[(i + d + btns.length) % btns.length], true)
      })
    })
    return select
  }
  $$('[data-tabs]').forEach((t) => tabs(t))

  // ---- slider ----
  const slider = $('.slider')
  if (slider) {
    const slides = $$('.slide', slider)
    const tabBtns = $$('.s-tabs button', slider)
    const pauseBtn = $('.s-ctrl .pause', slider)
    let i = 0, timer = null, paused = reduce, hover = false
    const show = (n) => {
      i = (n + slides.length) % slides.length
      slides.forEach((s, k) => {
        const on = k === i
        s.classList.toggle('on', on)
        s.inert = !on
        s.setAttribute('aria-hidden', String(!on))
      })
      tabBtns.forEach((b, k) => b.setAttribute('aria-selected', String(k === i)))
    }
    const bar = $('.s-progress i', slider)
    const run = () => {
      clearInterval(timer)
      if (bar) { bar.classList.remove('run'); void bar.offsetWidth }
      if (!paused && !hover) {
        timer = setInterval(() => { show(i + 1); if (bar) { bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run') } }, 7000)
        if (bar) bar.classList.add('run')
      }
    }
    const setPaused = (p) => {
      paused = p
      pauseBtn.setAttribute('aria-label', p ? 'Play slides' : 'Pause slides')
      pauseBtn.innerHTML = p ? '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>' : '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>'
      run()
    }
    tabBtns.forEach((b, k) => b.addEventListener('click', () => { show(k); run() }))
    $('.s-ctrl .prev', slider).addEventListener('click', () => { show(i - 1); run() })
    $('.s-ctrl .next', slider).addEventListener('click', () => { show(i + 1); run() })
    pauseBtn.addEventListener('click', () => setPaused(!paused))
    const slideBox = $('.slides', slider)
    slideBox.addEventListener('mouseenter', () => { hover = true; run() })
    slideBox.addEventListener('mouseleave', () => { hover = false; run() })
    slideBox.addEventListener('focusin', () => { hover = true; run() })
    slideBox.addEventListener('focusout', () => { hover = false; run() })
    show(0)
    setPaused(paused)
  }

  // ---- events (same data as the event portal) ----
  const EVENTS = window.SITE_EVENTS || []
  const PORTAL = window.SITE_PORTAL || '../'
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
  const DOW = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
  const ist = (d, t) => new Date(`${d}T${t || '00:00'}:00+05:30`)
  const t12 = (t) => {
    if (!t) return ''
    let [h, m] = t.split(':').map(Number)
    const ap = h >= 12 ? 'pm' : 'am'
    h = h % 12 || 12
    return m ? `${h}:${String(m).padStart(2, '0')} ${ap}` : `${h} ${ap}`
  }
  const timeRange = (e) => (e.endTime ? `${t12(e.startTime)} to ${t12(e.endTime)}` : t12(e.startTime))
  const dparts = (d) => { const x = ist(d, '12:00'); return { day: x.getUTCDate(), mon: MON[x.getUTCMonth()], dow: DOW[x.getUTCDay()] } }
  const cats = (e) => Object.entries(e.categories || {}).filter(([, v]) => v && v.enabled).map(([k]) => k)
  const isStudent = (e) => { const c = cats(e); return c.length > 0 && c.every((k) => k === 'student') }
  const now = new Date()
  const live = EVENTS.map((e) => {
    const start = ist(e.startDate, e.startTime)
    const end = ist(e.endDate || e.startDate, e.endTime || '23:59')
    const closesAt = e.closesAt ? new Date(`${e.closesAt}:00+05:30`) : start
    const closed = e.status === 'closed' || now >= closesAt
    return { ...e, start, end, closed, student: isStudent(e) }
  }).filter((e) => now < e.end).sort((a, b) => a.start - b.start)
  const link = (e) => `${PORTAL}#/event/${encodeURIComponent(e.id)}`
  const row = (e) => {
    const p = dparts(e.startDate)
    const chips = [
      e.student ? '<span class="chip stu">Students</span>' : '<span class="chip">Members</span>',
      e.cpeHours ? `<span class="chip cpe">${esc(e.cpeHours)} CPE hours</span>` : '',
      e.closed ? '<span class="chip closed">Registration closed</span>' : '',
    ].join('')
    return `<li class="ev${e.student ? ' student' : ''}${e.closed ? ' is-closed' : ''}">
      <div class="ev-date" aria-hidden="true"><b>${p.day}</b><span>${p.mon}, ${p.dow}</span></div>
      <div><div class="chips">${chips}</div>
        <h3><a href="${link(e)}">${esc(e.title)}</a></h3>
        <div class="meta"><span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>${esc(timeRange(e))}</span>${e.venue ? `<span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/></svg>${esc(e.venue)}</span>` : ''}</div>
      </div>
      <div class="ev-act">${e.closed ? `<a class="btn btn-ghost btn-sm" href="${link(e)}">Details</a>` : `<a class="btn btn-primary btn-sm" href="${link(e)}" aria-label="Register for ${esc(e.title)}">Register</a>`}</div>
    </li>`
  }
  const fill = (id, list, empty) => {
    const el = document.getElementById(id)
    if (!el) return
    el.innerHTML = list.length ? list.slice(0, 6).map(row).join('') : `<li class="ev-empty">${empty}</li>`
  }
  const members = live.filter((e) => !e.student)
  const students = live.filter((e) => e.student)
  fill('ev-members', members, 'No member events are open right now. New events are added here as soon as they open.')
  fill('ev-students', students, 'No student events are open right now. SICASA events are added here as soon as they open.')
  const setCount = (sel, n) => $$(sel).forEach((el) => (el.textContent = n))
  setCount('[data-count="members"]', members.filter((e) => !e.closed).length)
  setCount('[data-count="students"]', students.filter((e) => !e.closed).length)
  setCount('[data-count="open"]', live.filter((e) => !e.closed).length)

  // "Coming up" list on the welcome slide
  const week = document.getElementById('week-list')
  if (week) {
    const next = live.filter((e) => !e.closed).slice(0, 3)
    week.innerHTML = next.length
      ? next.map((e) => { const p = dparts(e.startDate); return `<li><div class="wk-date"><b>${p.day}</b><span>${p.mon}</span></div><div><a href="${link(e)}">${esc(e.title)}</a><small>${esc(timeRange(e))}${e.student ? ', for students' : ''}</small></div></li>` }).join('')
      : '<li class="empty">New events are added here as soon as registration opens.</li>'
  }

  // ticker: next events first, then the latest notices
  const track = $('.tk-track')
  if (track) {
    const evItems = live.filter((e) => !e.closed).slice(0, 5).map((e) => { const p = dparts(e.startDate); return `<a href="${link(e)}">${p.day} ${p.mon}: ${esc(e.title)}${e.student ? ', for students' : ''}</a>` })
    const base = evItems.join('') + track.innerHTML
    track.innerHTML = base + base.replace(/<a /g, '<a tabindex="-1" aria-hidden="true" ')
  }

  // ---- newsletter signup (switched on when the site goes live) ----
  const nl = $('.nl-form')
  if (nl) {
    nl.addEventListener('submit', (e) => {
      e.preventDefault()
      const v = nl.email.value.trim()
      const msg = $('.nl-msg')
      msg.textContent = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? 'Thanks. Sign ups will start when the new website goes live.' : 'Please enter a valid email address.'
    })
  }

  // ---- scroll reveal ----
  const revealSel = '.sec-head, .task, .ev, .card, .person, .centre, .stat, .notices li, .newsl, .courses, .facts li, .prose, .chair-card, .chair-av'
  const items = $$(revealSel).filter((el) => !el.closest('.slider') && !el.closest('[role="tabpanel"][hidden]'))
  if ('IntersectionObserver' in window && !reduce) {
    const groups = new Map()
    items.forEach((el) => {
      const key = el.parentElement
      const n = (groups.get(key) || 0)
      groups.set(key, n + 1)
      el.style.setProperty('--d', `${Math.min(n, 6) * 0.07}s`)
      el.classList.add('reveal')
    })
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return
        en.target.classList.add('in')
        io.unobserve(en.target)
      })
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 })
    items.forEach((el) => io.observe(el))
  }

  // ---- count up the branch numbers when they come into view ----
  const nums = $$('[data-to]')
  if (nums.length && 'IntersectionObserver' in window && !reduce) {
    const fmt = (n, el) => (el.hasAttribute('data-plain') ? String(n) : n.toLocaleString('en-IN')) + (el.dataset.suffix || '')
    const io2 = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return
        const el = en.target
        io2.unobserve(el)
        const to = Number(el.dataset.to)
        const from = el.hasAttribute('data-plain') ? Math.max(0, to - 60) : 0
        const t0 = performance.now(), dur = 1400
        const step = (t) => {
          const k = Math.min(1, (t - t0) / dur)
          const eased = 1 - Math.pow(1 - k, 3)
          el.textContent = fmt(Math.round(from + (to - from) * eased), el)
          if (k < 1) requestAnimationFrame(step)
        }
        requestAnimationFrame(step)
      })
    }, { threshold: 0.6 })
    nums.forEach((el) => io2.observe(el))
  }
}
